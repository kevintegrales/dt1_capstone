"""Informe del RL frente al MPC y las calculadoras (mismos días, mismos criterios que ``scripts/control_mpc/mpc_resumen_final.py``).

Lee lo ya simulado (no simula nada):

* RL: ``resultados/rl/runs.csv`` (Deichmann); ``uva_runs.csv`` (UVA/Padova) no está en el repositorio, así que esa
  tabla sale sin filas del RL. Progreso del entrenamiento en
  ``resultados/rl/<nombre>_progreso.csv``.
* MPC y calculadoras: ``resultados/diseno_mpc/runs.csv`` y ``resultados/diseno_mpc/uva_gemelo/runs.csv``.

Uso:  python scripts/control_rl/rl_reporte.py [--rl "RL v1;RL v2"] [--entrenamientos v1,v2]
Escribe ``resultados/rl/tablas.md`` y ``resultados/rl/figuras/rl_*.png``.
"""

import argparse
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

import mpc_resumen_final as mf  # noqa: E402

RL_RUNS = ROOT / "resultados" / "rl" / "runs.csv"
RL_UVA = ROOT / "resultados" / "rl" / "uva_runs.csv"
FIG = ROOT / "resultados" / "rl" / "figuras"
TABLES = ROOT / "resultados" / "rl" / "tablas.md"
BEST_MPC = "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"
SHOW = ["Reglas 500/1800", "Calculadora inteligente", "Habitual (titulada)", "MPC R1 (M30)", BEST_MPC]


def rl_rows():
    D, U = {}, {}
    for r in mf.read(RL_RUNS):
        D.setdefault(r["variante"], {})[(r["paciente"], int(r["seed"]))] = r
    for r in mf.read(RL_UVA):
        U.setdefault(r["estrategia"], {})[(r["persona"], int(r["seed"]))] = r
    return D, U


def world_tables(rl_names):
    D_mpc, U_mpc = mf.world_rows()
    D_rl, U_rl = rl_rows()
    D = {n: D_mpc[n] for n in SHOW if n in D_mpc}
    U = {n: U_mpc[n] for n in SHOW if n in U_mpc}
    for n in rl_names:
        if n in D_rl:
            D[n] = D_rl[n]
        if n in U_rl:
            U[n] = U_rl[n]
    base = "Base del RL (calculadora, Δ = 0)"
    if base in D_rl:
        D[base] = D_rl[base]
    if base in U_rl:
        U[base] = U_rl[base]
    return mf.shared(D), mf.shared(U)


def table(world, title, n, unit, ref):
    lines = [f"### {title}", "", f"{n} {unit}, los mismos para todas las estrategias. Δ TIR: diferencia pareada por día "
             f"con IC 95 % (bootstrap por paciente).", "",
             "| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | "
             f"Δ TIR vs mejor MPC | Metas | Carga realista |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, rows in world.items():
        s = mf.stats(rows)
        d = mf.paired(rows, world[ref]) if name != ref and ref in world else None
        bold = "**" if name.startswith("RL") else ""
        lines.append(f"| {bold}{name}{bold} | {s['tir']:.1f} % | {s['tbr70']:.1f} % ({s['worst']:.1f}) | "
                     f"{s['tbr54']:.2f} % | {s['tar180']:.1f} % | {s['rescates']:.1f} | {s['snacks']:.1f} | "
                     f"{s['inyecciones']:.1f} | {mf.fmt_d(d)} | {'sí' if s['metas'] else 'no'} | "
                     f"{'sí' if s['carga'] else 'no'} |")
    return lines


def by_session(world, names):
    lines = ["| Tipo de día | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    seeds = {}
    for (p, seed) in next(iter(world.values())):
        seeds.setdefault((seed // 100) % 100, []).append((p, seed))
    labels = ["sin ejercicio", "aeróbico < 80 %", "aeróbico ≥ 80 %", "intervalos", "fuerza"]
    for j, lab in enumerate(labels):
        keys = seeds.get(j, [])
        cells = []
        for n in names:
            rs = [world[n][k] for k in keys]
            cells.append(f"{np.mean([r['tir'] for r in rs]):.1f} / {np.mean([r['tbr70'] for r in rs]):.1f}")
        lines.append(f"| {lab} | " + " | ".join(cells) + " |")
    return lines


def progress_figure(trainings):
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
    for name in trainings:
        path = ROOT / "resultados" / "rl" / f"{name}_progreso.csv"
        if not path.exists():
            continue
        rows = list(csv.DictReader(open(path)))
        x = np.array([float(r["pasos"]) for r in rows]) / 1e6

        def col(k):
            v = np.array([float(r[k]) for r in rows])
            w = min(10, len(v))
            return np.convolve(v, np.ones(w) / w, mode="valid"), x[w - 1:]
        for ax, k, lab in zip(axes, ("tir", "tbr70", "rescates"), ("TIR [%]", "Bajo 70 [%]", "Rescates/día")):
            y, xx = col(k)
            ax.plot(xx, y, label=name)
            ax.set_xlabel("millones de decisiones")
            ax.set_title(lab + " (entrenamiento)")
    axes[1].axhline(4, color="k", ls=":", lw=1)
    axes[2].axhline(1.5, color="k", ls=":", lw=1)
    axes[0].legend()
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "rl_entrenamiento.png", dpi=130)
    plt.close(fig)


def comparison_figure(D):
    """Izquierda: cohorte del MPC (300 días). Derecha: población de prueba en el mundo modificado (60 pacientes)."""
    import rl_poblacion_reporte as rpr
    P = rpr.load(rpr.POB, "mundo", "paciente", []).get("modificado", {})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
    panels = ((axes[0], D, mf.stats, "Cohorte del MPC: 6 pacientes, 300 días"),
              (axes[1], P, rpr.stats, "Población de prueba: 60 pacientes nuevos, 300 días"))
    for ax, world, st, title in panels:
        for name, rows in world.items():
            s = st(rows)
            if name.startswith("RL"):
                kw = {"marker": "*", "s": 260, "color": "tab:red", "zorder": 3}
            elif name.startswith("MPC"):
                kw = {"marker": "o", "s": 90, "color": "tab:blue"}
            else:
                kw = {"marker": "s", "s": 70, "color": "tab:gray"}
            ax.scatter(s["tbr70"], s["tir"], **kw)
            label = name.replace(BEST_MPC, "Mejor MPC (realista)").replace(" (calculadora, Δ = 0)", "")
            ax.annotate(label, (s["tbr70"], s["tir"]), fontsize=7.5, xytext=(5, 4), textcoords="offset points")
        ax.axvline(4, color="k", ls=":", lw=1)
        ax.set_xlabel("Tiempo bajo 70 [%] (meta ≤ 4)")
        ax.set_ylabel("TIR 70–180 [%]")
        ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "rl_vs_mpc.png", dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rl", default="RL v1")
    ap.add_argument("--entrenamientos", default="v1")
    args = ap.parse_args()
    names = [n for n in args.rl.split(";") if n]
    (D, nD), (U, nU) = world_tables(names)
    lines = []
    if D:
        lines += table(D, "Mundo de Deichmann", nD, "días (6 pacientes × 5 tipos de día × 10)", BEST_MPC) + [""]
        cols = [n for n in (BEST_MPC, "MPC R1 (M30)", "Calculadora inteligente", *names) if n in D]
        lines += ["TIR / bajo 70 [%] por tipo de día:", ""] + by_session(D, cols) + [""]
    if U:
        lines += table(U, "UVA/Padova", nU, "días (15 personas × 10, sin ejercicio)", BEST_MPC) + [""]
    TABLES.parent.mkdir(parents=True, exist_ok=True)
    TABLES.write_text("\n".join(lines) + "\n")
    progress_figure(args.entrenamientos.split(","))
    comparison_figure(D)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
