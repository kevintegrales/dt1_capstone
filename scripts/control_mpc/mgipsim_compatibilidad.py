"""Figura de docs/compatibilidad_mpc_mgipsim.md: por qué el gemelo de Deichmann no imita a una persona de mGIPsim.

Para la persona «mgipsim 1» (Patient_1 de py-mgipsim):

(a) cambio de glucosa tras 1 U en ayunas y (b) tras una comida de 50 g sin bolo, en la persona, en su gemelo
ajustado con 28 días de historial y en el modelo de Deichmann con los parámetros de la población;
(c) tiempo en rango y bajo 70 en la persona según el ICR de la calculadora (CF de la habitual, 6 días sin
ejercicio, semillas 990 000+), con el ICR titulado y el calibrado en el gemelo.

La preparación de la persona (titulación, historial y ajuste, ~1 min) queda en datos_locales/mgipsim_gemelo/.
Uso: python scripts/control_mpc/mgipsim_compatibilidad.py   → docs/figuras/mgipsim_compatibilidad.png
"""

import os

for _var in ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import sys  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import _style as st  # noqa: E402
from mpc.bench import MGIPsimBenchWorld  # noqa: E402
from mpc.mgipsim import MGIPsimPatient  # noqa: E402
from mpc.practice import FIT_START, PracticeSettings, practice_day, run_practice_day  # noqa: E402
from mpc.strategies import CalculatorStrategy  # noqa: E402
from t1dsim.inputs import ub_from_daily_basal  # noqa: E402
from t1dsim.metrics import glycemic_metrics  # noqa: E402
from t1dsim.params import update  # noqa: E402
from t1dsim.simulator import Simulator  # noqa: E402

N, T0 = 600, 30          # 10 h por minuto; el evento a los 30 min
ICRS = (3.2, 5, 7.5, 10, 12.5, 15, 17.5, 20, 25, 30)


def person_curve(p, basal_h, meal_g=0.0, bolus_u=0.0):
    pt = MGIPsimPatient(p, basal_h)
    G = [pt.blood_glucose]
    for k in range(N):
        pt.step(0.0, meal_g / 40 if T0 <= k < T0 + 40 else 0.0, None, bolus_u if k == T0 else 0.0)
        G.append(pt.blood_glucose)
    return np.array(G) - G[0]


def twin_curve(params, f, tau, basal_day, meal_g=0.0, bolus_u=0.0):
    sim = Simulator(params, horizon=N + 1, tod0=480.0)
    sim.reset(ub=ub_from_daily_basal(basal_day))
    if meal_g:
        sim.add_meal(T0, meal_g, f=f, tau_m=tau)
    if bolus_u:
        sim.add_bolus(T0, bolus_u)
    sim.advance_to(N)
    G = sim.G_hist[0, :N + 1]
    return G - G[0]


def sweep(prep, n_days=6):
    settings, person, out = PracticeSettings(), prep.person, []
    for icr in ICRS:
        G = []
        for d in range(n_days):
            plan = practice_day(person, "none", 990_000 + 1000 * person.index + d, settings)
            calc = replace(prep.habitual, icr=icr)
            G.append(run_practice_day(person, CalculatorStrategy(person.patient(calc)), plan, settings).G)
        m = glycemic_metrics(np.concatenate(G))
        out.append((m["tir_pct"], m["tbr70_pct"]))
    return np.array(out)


def main():
    prep = MGIPsimBenchWorld(n=1).prep("mgipsim#0000")
    person, twin = prep.person, prep.twin
    p, bh = person.ext["params"], person.ext["basal_u_per_h"]
    pop = update(person.base.params, **FIT_START)
    st.setup()
    fig, axes = st.plt.subplots(1, 3, figsize=(10.5, 3.0))
    t = (np.arange(N + 1) - T0) / 60.0
    for ax, kw, title in ((axes[0], {"bolus_u": 1.0}, "(a) 1 U en ayunas"),
                          (axes[1], {"meal_g": 50.0}, "(b) Comida de 50 g sin bolo")):
        ax.plot(t, person_curve(p, bh, **kw), color=st.BLUE, label="persona mGIPsim")
        ax.plot(t, twin_curve(twin.params, twin.meal_f, twin.meal_tau, twin.basal_u_per_day, **kw), color=st.ORANGE,
                label="gemelo ajustado")
        ax.plot(t, twin_curve(pop, 0.9, 40.0, twin.basal_u_per_day, **kw), color=st.REF, ls="--",
                label="Deichmann (población)")
        ax.set_xlim(-0.5, 9.5)
        ax.set_xlabel("horas desde el evento")
        ax.set_title(title, loc="left")
    axes[0].set_ylabel("cambio de glucosa [mg/dL]")
    handles, labels = axes[0].get_legend_handles_labels()
    res = sweep(prep)
    ax = axes[2]
    ax.plot(ICRS, res[:, 0], color=st.BLUE, marker="o", ms=3, label="tiempo en rango")
    ax.plot(ICRS, res[:, 1], color=st.ORANGE, marker="o", ms=3, label="bajo 70")
    for icr, text, y in ((twin.calc.icr, "gemelo", 85), (prep.habitual.icr, "titulada", 40)):
        ax.axvline(icr, color=st.REF_DARK, lw=0.8)
        ax.text(icr, y, f" {text}\n {icr:.1f}", color=st.INK2, fontsize=7)
    ax.set_xlabel("ICR de la calculadora [g/U]")
    ax.set_ylabel("% del tiempo")
    ax.set_title("(c) La calculadora en la persona", loc="left")
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.62))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.05, 0.0), ncol=3)
    st.save(fig, "mgipsim_compatibilidad.png")


if __name__ == "__main__":
    main()
