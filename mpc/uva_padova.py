"""Persona «real» de **otro modelo**: el simulador UVA/Padova de la versión abierta *simglucose*.

Si el gemelo (Deichmann) y la persona simulada son el mismo modelo, la evaluación es
optimista: el planificador conoce la forma de las ecuaciones que lo evalúan («crimen
inverso»). Aquí la persona es uno de los 10 adultos del simulador UVA/Padova (Dalla Man et al.,
2007; Kovatchev et al., 2009) tal como lo publica *simglucose* (Xie, 2018; licencia MIT, copia
en ``mpc/data/uva_padova/LICENSE``). El gemelo del MPC sigue siendo Deichmann, ajustado con el
historial de la persona (:mod:`mpc.practice`).

* Las ecuaciones son una copia de ``simglucose.patient.t1dpatient.T1DPatient.model`` (no se
  importa el paquete: depende de ``gym``, que no funciona con Python 3.13). Se integran igual
  que allí: un paso por minuto con ``dopri5``; las comidas se comen a 5 g/min.
* Sin ejercicio: el modelo de 2008 no lo tiene. Solo se evalúan días sin sesión.
* La basal es la del equilibrio de cada adulto (``u2ss``); el bolo entra en un minuto.
* Sensibilidad que cambia de un día a otro: ``Vmx`` y ``kp3`` (acción de la insulina sobre la
  utilización y sobre la producción de glucosa) × e^{N(0, sd²)}.
* El CGM es el sensor del mundo de prueba (:data:`t1dsim.test_world.TEST_SENSOR`) aplicado a la
  glucosa subcutánea del modelo.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import ode

from t1dsim.sensor import SensorNoise
from t1dsim.simulator import EventLog
from t1dsim.test_world import TEST_SENSOR

DATA = Path(__file__).resolve().parent / "data" / "uva_padova"
EAT_RATE = 5.0   # g/min, como simglucose
ADULTS = tuple(f"adult#{i:03d}" for i in range(1, 11))
ADOLESCENTS = tuple(f"adolescent#{i:03d}" for i in range(1, 11))
CHILDREN = tuple(f"child#{i:03d}" for i in range(1, 11))


def load_params(name):
    """Parámetros de un paciente virtual de simglucose (p. ej. ``"adult#001"``) como diccionario."""
    table = pd.read_csv(DATA / "vpatient_params.csv")
    row = table.loc[table.Name == name].squeeze()
    return {k: (row[k] if k == "Name" else float(row[k])) for k in table.columns}


def load_quest(name):
    """Ajustes clínicos de referencia del paciente (CR [g/U], CF [mg/dL/U], edad, TDI [U/día])."""
    table = pd.read_csv(DATA / "Quest.csv")
    row = table.loc[table.Name == name].squeeze()
    return {"CR": float(row.CR), "CF": float(row.CF), "edad": float(row.Age), "TDI": float(row.TDI)}


def initial_state(p):
    return np.array([p[f"x0_{i:2d}"] for i in range(1, 14)], dtype=float)


def basal_u_per_min(p):
    return p["u2ss"] * p["BW"] / 6000.0


def model(t, x, cho, insulin, p, last_qsto, last_foodtaken):
    """dx/dt del modelo UVA/Padova (copia de simglucose; ``cho`` en g/min e ``insulin`` en U/min)."""
    dxdt = np.zeros(13)
    d = cho * 1000.0
    ins = insulin * 6000.0 / p["BW"]
    qsto = x[0] + x[1]
    dbar = last_qsto + last_foodtaken * 1000.0
    dxdt[0] = -p["kmax"] * x[0] + d
    if dbar > 0:
        aa = 5.0 / (2.0 * dbar * (1.0 - p["b"]))
        cc = 5.0 / (2.0 * dbar * p["d"])
        kgut = p["kmin"] + (p["kmax"] - p["kmin"]) / 2.0 * (
            np.tanh(aa * (qsto - p["b"] * dbar)) - np.tanh(cc * (qsto - p["d"] * dbar)) + 2.0)
    else:
        kgut = p["kmax"]
    dxdt[1] = p["kmax"] * x[0] - x[1] * kgut
    dxdt[2] = kgut * x[1] - p["kabs"] * x[2]
    rat = p["f"] * p["kabs"] * x[2] / p["BW"]
    egp = p["kp1"] - p["kp2"] * x[3] - p["kp3"] * x[8]
    uii = p["Fsnc"]
    et = p["ke1"] * (x[3] - p["ke2"]) if x[3] > p["ke2"] else 0.0
    dxdt[3] = max(egp, 0.0) + rat - uii - et - p["k1"] * x[3] + p["k2"] * x[4]
    dxdt[3] = (x[3] >= 0) * dxdt[3]
    vmt = p["Vm0"] + p["Vmx"] * x[6]
    uid = vmt * x[4] / (p["Km0"] + x[4])
    dxdt[4] = -uid + p["k1"] * x[3] - p["k2"] * x[4]
    dxdt[4] = (x[4] >= 0) * dxdt[4]
    dxdt[5] = -(p["m2"] + p["m4"]) * x[5] + p["m1"] * x[9] + p["ka1"] * x[10] + p["ka2"] * x[11]
    it = x[5] / p["Vi"]
    dxdt[5] = (x[5] >= 0) * dxdt[5]
    dxdt[6] = -p["p2u"] * x[6] + p["p2u"] * (it - p["Ib"])
    dxdt[7] = -p["ki"] * (x[7] - it)
    dxdt[8] = -p["ki"] * (x[8] - x[7])
    dxdt[9] = -(p["m1"] + p["m30"]) * x[9] + p["m2"] * x[5]
    dxdt[9] = (x[9] >= 0) * dxdt[9]
    dxdt[10] = ins - (p["ka1"] + p["kd"]) * x[10]
    dxdt[10] = (x[10] >= 0) * dxdt[10]
    dxdt[11] = p["kd"] * x[10] - p["ka2"] * x[11]
    dxdt[11] = (x[11] >= 0) * dxdt[11]
    dxdt[12] = -p["ksc"] * x[12] + p["ksc"] * x[3]
    dxdt[12] = (x[12] >= 0) * dxdt[12]
    return dxdt


class UVAPadovaPatient:
    """Un paciente UVA/Padova que avanza minuto a minuto (como ``T1DPatient.step``)."""

    def __init__(self, params, x0=None):
        self.p = dict(params)
        self.solver = ode(self._rhs).set_integrator("dopri5")
        self.solver.set_initial_value(initial_state(self.p) if x0 is None else np.asarray(x0, float), 0.0)
        self.last_qsto = self.solver.y[0] + self.solver.y[1]
        self.last_foodtaken = 0.0
        self.eating = False
        self.last_cho = 0.0
        self.planned = 0.0
        self._args = (0.0, 0.0)

    def _rhs(self, t, x):
        return model(t, x, self._args[0], self._args[1], self.p, self.last_qsto, self.last_foodtaken)

    @property
    def state(self):
        return self.solver.y

    @property
    def blood_glucose(self):
        return float(self.solver.y[3] / self.p["Vg"])

    @property
    def subcutaneous_glucose(self):
        return float(self.solver.y[12] / self.p["Vg"])

    def step(self, grams_announced, insulin_u_per_min):
        """Un minuto: ``grams_announced`` se suma a lo que falta comer (a 5 g/min)."""
        self.planned += grams_announced
        cho = min(EAT_RATE, self.planned) if self.planned > 0 else 0.0
        self.planned = max(0.0, self.planned - cho)
        if cho > 0 and self.last_cho <= 0:
            self.last_qsto = self.solver.y[0] + self.solver.y[1]
            self.last_foodtaken = 0.0
            self.eating = True
        if self.eating:
            self.last_foodtaken += cho
        if cho <= 0 and self.last_cho > 0:
            self.eating = False
        self.last_cho = cho
        self._args = (cho, insulin_u_per_min)
        self.solver.integrate(self.solver.t + 1.0)
        if not self.solver.successful():
            raise RuntimeError("UVA/Padova: falló el integrador")


class UVAPadovaWorld:
    """Paciente «real» UVA/Padova con la interfaz de :class:`mpc.closed_loop.SimWorld`."""

    def __init__(self, params, plan, rng, sensitivity_sd=0.0, sensor=TEST_SENSOR):
        factor = float(np.exp(rng.normal(0.0, sensitivity_sd))) if sensitivity_sd else 1.0
        p = dict(params, Vmx=params["Vmx"] * factor, kp3=params["kp3"] * factor)
        self.patient = UVAPadovaPatient(p)
        self.basal = basal_u_per_min(p)
        self.noise = SensorNoise(sensor, np.random.default_rng(plan.seed))
        n = plan.n_minutes + 60
        self.G = np.full(n + 1, np.nan)
        self.Gsub = np.full(n + 1, np.nan)
        self.G[0], self.Gsub[0] = self.patient.blood_glucose, self.patient.subcutaneous_glucose
        self.meals = np.zeros(n + 1)
        self.bolus = np.zeros(n + 1)
        self.t = 0
        self.log = EventLog()
        for m in plan.meals:
            self._meal(m.t, m.grams_true, "meal")
        for t_snack, grams in plan.hidden_snacks:
            self._meal(t_snack, grams, "hidden_snack")
        if plan.actual:
            raise ValueError("el modelo UVA/Padova de simglucose no tiene ejercicio: use días sin sesión")

    def _meal(self, t, grams, kind):
        self.meals[int(t)] += grams
        self.log.meals.append((int(t), float(grams), 1.0, float("nan"), kind))

    def _advance(self, t):
        while self.t < t:
            k = self.t
            self.patient.step(self.meals[k], self.basal + self.bolus[k])
            self.t += 1
            self.G[self.t] = self.patient.blood_glucose
            self.Gsub[self.t] = self.patient.subcutaneous_glucose

    def read(self, t):
        self._advance(t)
        return float(self.noise.read(self.Gsub, [t])[0])

    def ac(self, t0, t1):
        return np.zeros(max(0, t1 - t0))

    def add_bolus(self, t, units):
        self.bolus[int(t)] += units
        self.log.boluses.append((int(t), float(units)))

    def add_carbs(self, t, grams, tau, kind):
        self._meal(t, grams, kind)

    def blood(self, t):
        """Glucosa en sangre en el minuto ``t`` (ya simulado) [mg/dL]."""
        return float(self.G[int(t)])

    def finish(self, n):
        self._advance(n)
        return self.G[:n + 1].copy(), self.log, np.zeros(n)
