"""Entrena la política RL (Propuesta secc. 5): MaskablePPO-Lagrangiano sobre el entorno por eventos.

* **Máscara**: el escudo de seguridad del MPC (``rl/agent.py``).
* **Lagrangiano**: al final de cada rollout, cada multiplicador sube si su meta no se cumple en los días
  recientes y baja si sobra margen: λ ← max(λ_min, λ + η·(medida − meta)). Metas: tiempo bajo 70 ≤ 3 %
  (margen bajo el 4 % del consenso, que también debe cumplir el peor paciente), bajo 54 ≤ 0,5 % y ≤ 1,5 rescates
  al día (como el mejor MPC).
* **Currículo**: el ancho de la incertidumbre de los parámetros del paciente crece de ``--ancho-ini`` a
  ``--ancho-fin`` durante la primera mitad del entrenamiento.

Uso:  python scripts/rl_train.py --pasos 2000000 --nombre v1
Guarda ``modelos_rl/<nombre>/`` (modelo, VecNormalize y checkpoints) y ``docs/experimentos_rl/<nombre>_progreso.csv``.
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import deque  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import torch  # noqa: E402
from sb3_contrib import MaskablePPO  # noqa: E402
from stable_baselines3.common.callbacks import BaseCallback  # noqa: E402
from stable_baselines3.common.vec_env import SubprocVecEnv, VecNormalize  # noqa: E402

from rl.env import GlucoseEventEnv  # noqa: E402

MODELS = ROOT / "modelos_rl"
LOGS = ROOT / "docs" / "experimentos_rl"


class LagrangeCurriculum(BaseCallback):
    def __init__(self, args, total):
        super().__init__()
        self.args, self.total = args, total
        self.lam = list(args.lambdas)
        self.targets = (args.meta_tbr70, args.meta_tbr54, args.meta_rescates)
        self.etas = tuple(args.etas)
        self.mins = (1.0, 2.0, 0.0)
        self.maxs = (40.0, 100.0, 10.0)
        self.per = {}   # multiplicadores por paciente (--por-paciente)
        self.window = deque(maxlen=args.ventana)
        self.t0 = time.time()
        LOGS.mkdir(parents=True, exist_ok=True)
        self.log_path = LOGS / f"{args.nombre}_progreso.csv"
        self.fh = open(self.log_path, "w", newline="")
        self.w = csv.writer(self.fh)
        self.w.writerow(["pasos", "minutos", "dias", "ancho", "tir", "tbr70", "tbr54", "tar180", "rescates", "colaciones",
                         "inyecciones", "lambda70", "lambda54", "lambda_rescate"])
        self.next_ckpt = args.checkpoint

    def width(self):
        frac = min(1.0, self.num_timesteps / (0.5 * self.total))
        return self.args.ancho_ini + frac * (self.args.ancho_fin - self.args.ancho_ini)

    def _on_step(self):
        for info in self.locals["infos"]:
            if "day" in info:
                self.window.append(info["day"])
        if self.num_timesteps >= self.next_ckpt:
            self.next_ckpt += self.args.checkpoint
            d = MODELS / self.args.nombre
            self.model.save(d / f"ckpt_{self.num_timesteps}")
            self.training_env.save(str(d / f"ckpt_{self.num_timesteps}_vecnorm.pkl"))
            (d / f"ckpt_{self.num_timesteps}_lambdas.json").write_text(json.dumps({"medio": self.lam, **self.per}))
        return True

    def _on_rollout_end(self):
        if len(self.window) < 10:
            return
        days = list(self.window)
        m = {k: float(np.mean([d[k] for d in days])) for k in ("tir", "tbr70", "tbr54", "tar180", "rescues", "snacks",
                                                               "injections")}
        if self.args.por_paciente:   # una meta por paciente: también la cumple el peor (criterio del MPC)
            groups = {}
            for d in days:
                groups.setdefault(d["patient"], []).append(d)
            for name, ds in groups.items():
                lam = self.per.setdefault(name, list(self.lam))
                meas = [float(np.mean([d[k] for d in ds])) for k in ("tbr70", "tbr54", "rescues")]
                for i in range(3):
                    lam[i] = float(np.clip(lam[i] + self.etas[i] * len(ds) / len(days) * len(groups)
                                           * (meas[i] - self.targets[i]), self.mins[i], self.maxs[i]))
            self.lam = [float(np.mean([v[i] for v in self.per.values()])) for i in range(3)]
            self.training_env.env_method("set_lambdas", {k: tuple(v) for k, v in self.per.items()})
        else:
            measures = (m["tbr70"], m["tbr54"], m["rescues"])
            for i in range(3):
                self.lam[i] = float(np.clip(self.lam[i] + self.etas[i] * (measures[i] - self.targets[i]),
                                            self.mins[i], self.maxs[i]))
            self.training_env.env_method("set_lambdas", self.lam)
        w = self.width()
        self.training_env.env_method("set_width", w)
        mins = (time.time() - self.t0) / 60
        self.w.writerow([self.num_timesteps, round(mins, 2), len(days), round(w, 3), *[round(m[k], 3) for k in
                         ("tir", "tbr70", "tbr54", "tar180", "rescues", "snacks", "injections")],
                         *[round(x, 3) for x in self.lam]])
        self.fh.flush()
        print(f"[{mins:5.1f} min] {self.num_timesteps:>8} pasos  TIR {m['tir']:5.1f}  <70 {m['tbr70']:4.2f}  "
              f"<54 {m['tbr54']:4.2f}  >180 {m['tar180']:5.1f}  rescates {m['rescues']:4.2f}  colaciones "
              f"{m['snacks']:4.2f}  λ = {self.lam[0]:.2f}, {self.lam[1]:.2f}, {self.lam[2]:.2f}  ancho {w:.2f}",
              flush=True)


def imitate(model, venv, n_steps, gamma, epochs=8):
    """Arranque por imitación: la política copia a la calculadora (Δ = 0) y el valor aprende su retorno.

    Así PPO parte de la línea base en vez de acciones al azar (con dosis al azar el paciente pasa el día en
    hipoglicemia y los multiplicadores se disparan)."""
    t0 = time.time()
    obs = venv.reset()
    n_envs = venv.num_envs
    O, M, A, R, D = [], [], [], [], []
    for _ in range(n_steps // n_envs):
        masks = np.stack(venv.env_method("action_masks"))
        acts = np.array(venv.env_method("calc_action"))
        O.append(obs.copy()); M.append(masks); A.append(acts)
        obs, r, done, _ = venv.step(acts)
        R.append(r); D.append(done)
    R, D = np.array(R), np.array(D)
    ret = np.zeros_like(R)
    run = np.zeros(n_envs)
    for k in range(len(R) - 1, -1, -1):   # retorno descontado (cortado al final del lote)
        run = R[k] + gamma * run * (1.0 - D[k])
        ret[k] = run
    O = torch.as_tensor(np.concatenate(O), dtype=torch.float32)
    M = torch.as_tensor(np.concatenate(M))
    A = torch.as_tensor(np.concatenate(A))
    G = torch.as_tensor(ret.reshape(-1), dtype=torch.float32)
    pol = model.policy
    opt = torch.optim.Adam(pol.parameters(), lr=1e-3)
    n = len(A)
    for ep in range(epochs):
        perm = torch.randperm(n)
        tot = acc = 0.0
        for i in range(0, n, 512):
            idx = perm[i:i + 512]
            values, logp, _ = pol.evaluate_actions(O[idx], A[idx], action_masks=M[idx])
            loss = -logp.mean() + 0.5 * ((values.flatten() - G[idx]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
            tot += float(loss) * len(idx)
        with torch.no_grad():
            dist = pol.get_distribution(O[:4096], action_masks=M[:4096].numpy())
            acc = float((dist.distribution.probs.argmax(-1) == A[:4096]).float().mean())
        print(f"  imitación época {ep + 1}: pérdida {tot / n:.3f}, acierto {100 * acc:.1f} %", flush=True)
    print(f"imitación: {n} decisiones en {(time.time() - t0) / 60:.1f} min", flush=True)


def make_env(rank, args):
    def _init():
        patients = None
        if args.poblacion:   # la cohorte del MPC + pacientes de entrenamiento de la población (rl/population.py)
            from mpc.virtual_patients import cohort
            from rl.env import cohort_calcs
            from rl.population import population
            patients = [p.with_calc(c) for p, c in zip(cohort(), cohort_calcs())]
            from rl.env import SMART3
            patients += population("train", args.poblacion, calc_over=SMART3)
        if args.preset is not None:   # solo los pacientes de un tipo (rl/presets.py)
            from rl.presets import training_patients
            patients = training_patients(args.preset, args.poblacion or 100)
        return GlucoseEventEnv(seed=args.semilla * 100 + rank, width=args.ancho_ini, lambdas=args.lambdas,
                               shaping=args.shaping, gamma=args.gamma, patients=patients,
                               reward=args.recompensa, kov_scale=args.escala_kov)
    return _init


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nombre", default="v1")
    ap.add_argument("--pasos", type=int, default=2_000_000)
    ap.add_argument("--envs", type=int, default=4)
    ap.add_argument("--semilla", type=int, default=0)
    ap.add_argument("--lambdas", type=float, nargs=3, default=(4.0, 10.0, 0.5))
    ap.add_argument("--etas", type=float, nargs=3, default=(0.03, 0.15, 0.02))
    ap.add_argument("--meta-tbr70", type=float, default=3.0)
    ap.add_argument("--meta-tbr54", type=float, default=0.5)
    ap.add_argument("--meta-rescates", type=float, default=1.5)
    ap.add_argument("--poblacion", type=int, default=0, help="agregar N pacientes de entrenamiento de la población")
    ap.add_argument("--recompensa", choices=("binaria", "kovatchev"), default="binaria",
                    help="binaria (horas fuera de rango + λ) o kovatchev (riesgo integrado; ablación)")
    ap.add_argument("--escala-kov", type=float, default=0.1)
    ap.add_argument("--preset", type=int, default=None, help="entrenar solo con los pacientes del tipo 0–4 (rl/presets.py)")
    ap.add_argument("--por-paciente", action="store_true", help="multiplicadores de Lagrange por paciente")
    ap.add_argument("--ventana", type=int, default=200, help="días recientes para medir las metas")
    ap.add_argument("--shaping", type=float, default=0.02)
    ap.add_argument("--gamma", type=float, default=0.99)
    ap.add_argument("--ancho-ini", type=float, default=0.5)
    ap.add_argument("--ancho-fin", type=float, default=1.5)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--ent", type=float, default=0.01)
    ap.add_argument("--n-steps", type=int, default=512)
    ap.add_argument("--red", type=int, nargs="+", default=(256, 256))
    ap.add_argument("--checkpoint", type=int, default=250_000)
    ap.add_argument("--imitacion", type=int, default=60_000, help="decisiones de la calculadora para imitar al inicio")
    ap.add_argument("--desde", default=None, help="continuar desde un modelo guardado (ruta sin .zip)")
    args = ap.parse_args()
    torch.set_num_threads(2)

    out = MODELS / args.nombre
    out.mkdir(parents=True, exist_ok=True)
    (out / "args.json").write_text(json.dumps(vars(args), indent=1))
    venv = SubprocVecEnv([make_env(i, args) for i in range(args.envs)])
    stats = Path(str(args.desde) + "_vecnorm.pkl") if args.desde else None
    if stats is not None and stats.exists():   # seguir con la misma escala de la recompensa (si no, el valor se desajusta)
        venv = VecNormalize.load(str(stats), venv)
        venv.training, venv.norm_reward, venv.norm_obs = True, True, False
    else:
        venv = VecNormalize(venv, norm_obs=False, norm_reward=True, gamma=args.gamma)
    if args.desde:
        model = MaskablePPO.load(args.desde, env=venv, device="cpu")
    else:
        model = MaskablePPO("MlpPolicy", venv, learning_rate=args.lr, n_steps=args.n_steps, batch_size=256, n_epochs=5,
                            gamma=args.gamma, gae_lambda=0.95, clip_range=0.2, ent_coef=args.ent, vf_coef=0.5,
                            policy_kwargs={"net_arch": list(args.red)}, seed=args.semilla, device="cpu", verbose=0)
        if args.imitacion > 0:
            imitate(model, venv, args.imitacion, args.gamma)
    cb = LagrangeCurriculum(args, args.pasos)
    t0 = time.time()
    model.learn(total_timesteps=args.pasos, callback=cb, reset_num_timesteps=not args.desde)
    model.save(out / "final")
    venv.save(str(out / "final_vecnorm.pkl"))
    (out / "final_lambdas.json").write_text(json.dumps({"medio": cb.lam, **cb.per}, ensure_ascii=False, indent=1))
    if cb.per:
        print("λ por paciente:", json.dumps(cb.per, ensure_ascii=False))
    print(f"listo en {(time.time() - t0) / 60:.1f} min: {out}")


if __name__ == "__main__":
    main()
