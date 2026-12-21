"""Mide cuánto tarda el simulador en las cargas típicas del proyecto (prueba R6 del plan).

Uso:  python scripts/gemelo/timing.py
"""

import time

import numpy as np

from t1dsim import datasets as ds
from t1dsim.simulator import Simulator


def timed(label, func, repeat=3):
    func()  # la primera llamada compila (numba) y no se cuenta
    best = min(_once(func) for _ in range(repeat))
    print(f"{label:62s} {best:8.3f} s")
    return best


def _once(func):
    t0 = time.perf_counter()
    func()
    return time.perf_counter() - t0


def mpc_decision(n_actions=198, n_scenarios=20, horizon=360):
    """Una decisión del MPC: copiar el estado, aplicar cada acción en cada escenario y simular."""
    sim = Simulator(ds.fig4_params(), horizon=horizon)
    sim.add_meal(0, 60)
    many = sim.replicate(n_actions * n_scenarios)
    doses = np.repeat(np.arange(11) % 11, n_actions * n_scenarios // 11 + 1)[:many.N]
    many.add_bolus(0, doses)
    many.advance(horizon)
    return many


def main():
    print("Carga                                                          Tiempo")
    timed("1 paciente, 1 día (personalización: una evaluación)", lambda: Simulator(ds.fig4_params()).advance(1440))
    timed("MPC: 198 acciones × 20 escenarios × 6 h", lambda: mpc_decision())
    timed("MPC: certificar 5 acciones × 200 escenarios × 6 h", lambda: mpc_decision(5, 200))
    timed("MPC hora de dormir: 66 acciones × 20 escenarios × 10 h", lambda: mpc_decision(66, 20, 600))
    timed("RL: 1000 pacientes × 1 día", lambda: Simulator(ds.fig4_params(), horizon=1440).replicate(1000).advance(1440))


if __name__ == "__main__":
    main()
