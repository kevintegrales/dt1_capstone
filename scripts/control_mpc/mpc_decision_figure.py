"""Figura de una decisión del MPC: qué ve el paciente al anunciar una comida.

Un paciente virtual (HUPA-0027) anuncia 45 g a las 13:00 con la glucosa estable. Se grafican
la trayectoria prevista de la acción elegida (escenario nominal y banda del 80 % de los
escenarios) y de otras dos opciones: no inyectar y la dosis de la calculadora.

Uso:  python scripts/control_mpc/mpc_decision_figure.py   → docs/figuras/mpc_decision.png
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

from mpc.actions import Action  # noqa: E402
from mpc.calibration import calibrate_calculator  # noqa: E402
from mpc.events import Event  # noqa: E402
from mpc.rollout import rollout  # noqa: E402
from mpc.scenarios import sample_scenarios  # noqa: E402
from mpc.strategies import MPCStrategy  # noqa: E402
from mpc.virtual_patients import hupa_0027  # noqa: E402
from t1dsim.inputs import ub_from_daily_basal  # noqa: E402
from t1dsim.sensor import SensorModel  # noqa: E402
from t1dsim.simulator import Simulator  # noqa: E402


def main():
    import matplotlib.pyplot as plt
    from _style import BLUE, ORANGE, REF, save, setup

    p = hupa_0027()
    calc, _ = calibrate_calculator(p)
    p = p.with_calc(calc)
    mpc = MPCStrategy(p)
    tod0 = 12 * 60.0
    mpc.start(tod0, G0=140.0)
    world = Simulator(p.params, horizon=900, tod0=tod0, sensor=SensorModel(noise="none"))
    world.reset(ub=ub_from_daily_basal(p.basal_u_per_day), G0=140.0)
    for t in range(0, 61, 5):
        world.advance_to(t)
        mpc.observe(t, float(world.Gcgm_hist[0, t]))
    grams = 45.0
    mpc.announce_meal(60, grams)
    event = Event("meal", 60, meal_grams=grams)
    dec = mpc.decide(event)
    calc_action, _ = mpc.calc_policy.decide(event, mpc.record, mpc.record.cgm_now(60))
    print(dec.text)

    problem = mpc.problem(event)
    scen = sample_scenarios(problem, 200, np.random.default_rng(7), mpc.cfg.scenarios)
    options = [("sin insulina", Action(), REF), (f"calculadora: {calc_action.dose:g} U", calc_action, ORANGE),
               (f"MPC: {dec.action.describe()}", dec.action, BLUE)]
    res = rollout([a for _, a, _ in options], scen, problem, mpc.calc, mpc.cfg)

    setup()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    hours = 13 + np.arange(res.G.shape[2]) / 60
    ax.axhspan(70, 180, color="#eef5ee", zorder=0, lw=0)
    for i, (label, _, color) in enumerate(options):
        G = res.G[i]
        ax.fill_between(hours, np.percentile(G, 10, axis=0), np.percentile(G, 90, axis=0), color=color, alpha=0.18,
                        lw=0)
        ax.plot(hours, G[0], color=color, lw=2, label=label)
    ax.set_xlabel("hora del día")
    ax.set_ylabel("glucosa en sangre prevista [mg/dL]")
    ax.set_title(f"Comida de {grams:g} g a las 13:00: escenario nominal (línea) y 80 % de los escenarios (banda)")
    ax.legend(loc="upper right")
    fig.tight_layout()
    save(fig, "mpc_decision.png")


if __name__ == "__main__":
    main()
