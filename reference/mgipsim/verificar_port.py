"""Verifica la copia del Hovorka extendido (mpc/mgipsim.py) contra el código original de py-mgipsim.

py-mgipsim no se instala como dependencia (GPL-3.0, dependencias pesadas): se clona aparte y se pasa su carpeta.

    git clone https://github.com/illinoistech-itm/py-mgipsim.git /ruta/py-mgipsim
    python reference/mgipsim/verificar_port.py /ruta/py-mgipsim

Simula 24 h de tres pacientes con una comida, un bolo, una sesión de ejercicio (FC 160 lpm), un bolo de más
(hipoglicemia) y un rescate, integrando con ``Model.model`` y ``rk4_single_step`` del original y con
``MGIPsimPatient.step``. Imprime la mayor diferencia en los 16 estados y los valores de referencia que usa
``tests/test_mgipsim.py`` (glucosa intersticial de Patient_1 en mg/dL). Verificado en el commit ``b985f8c``:
diferencia ≤ 5e-16.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def scenario(p, basal_mU_min, n=1440):
    """Entradas del original (1 × 5 × n): rápidos, lentos [mmol/min], FC, insulina [mU/min], gasto energético."""
    from mpc.mgipsim import MMOL_PER_G
    u = np.zeros((1, 5, n))
    u[0, 3, :] = basal_mU_min
    u[0, 1, 60:100] += 80 * MMOL_PER_G / 40      # 80 g de carbohidratos lentos en 40 min
    u[0, 3, 60] += 5000.0                        # bolo de 5 U
    u[0, 2, :] = p["HRrest"]
    u[0, 2, 300:345] = 160.0                     # 45 min de ejercicio
    u[0, 3, 500] += 4000.0                       # bolo de más: hipoglicemia
    u[0, 0, 700] += 15 * MMOL_PER_G              # rescate de 15 g (rápidos, un minuto)
    return u


def main(clone):
    sys.path.insert(0, str(Path(clone).resolve()))
    sys.path.insert(0, str(ROOT))
    from pymgipsim.ODESolvers.ode_solvers import rk4_single_step
    from pymgipsim.VirtualPatient.Models.T1DM.ExtHovorka.Model import Model

    from mpc import mgipsim as M
    for name in ("Patient_1", "Patient_7", "Patient_16"):
        p, basal = M.load_params(name), M.basal_u_per_h(name)
        bm = basal * 1000.0 / 60.0
        u = scenario(p, bm)
        prm = M.param_array(p)[None, :]
        x = M.initial_state(p, bm)[None, :]
        pat = M.MGIPsimPatient(p, basal)
        diff, ig = 0.0, {}
        for k in range(1, u.shape[2]):
            x = rk4_single_step(Model.model, 1.0, x.copy(), float(k), prm, u[:, :, k - 1])
            uu = u[0, :, k - 1]
            pat.step(uu[0] / M.MMOL_PER_G, uu[1] / M.MMOL_PER_G, uu[2], (uu[3] - bm) / 1000.0)
            diff = max(diff, float(np.abs(pat.x - x[0]).max()))
            if k in (120, 330, 600, 760, 1439):
                ig[k] = round(float(x[0, M.IIG] * M.MGDL_PER_MMOL), 6)
        print(f"{name}: mayor diferencia en los estados = {diff:.2e}; glucosa intersticial [mg/dL] = {ig}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
