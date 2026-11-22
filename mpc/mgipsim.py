"""Persona «real» de **un tercer modelo**: el Hovorka extendido de *py-mgipsim* (mGIPsim, Illinois Tech).

Igual que :mod:`mpc.uva_padova`, sirve para evaluar el MPC con una persona que **no** es del modelo del gemelo
(Deichmann): el planificador no conoce las ecuaciones que lo evalúan. A diferencia de UVA/Padova (2008), este
modelo **sí tiene ejercicio**, medido por la frecuencia cardíaca, así que se pueden evaluar los cinco tipos de día.

* Las ecuaciones son una copia de ``pymgipsim/VirtualPatient/Models/T1DM/ExtHovorka/Model.py`` (Hovorka et al.,
  2004, extendido con ejercicio por FC, sensibilidad no lineal a la insulina, captación del sistema nervioso y
  aclaramiento renal). Los 20 pacientes virtuales (``Patient_1`` a ``Patient_20``) son los JSON del repositorio
  original, copiados en ``mpc/data/mgipsim/`` junto con su licencia (GPL-3.0). No se importa el paquete: trae
  dependencias que este proyecto no usa (streamlit, bokeh, py_agata…) y versiones fijas de numba y scipy.
* Se integra como allí: RK4 con un paso de 1 minuto, entradas constantes dentro del paso y Q1 acotado a
  [VG, 32·VG] (1 a 32 mmol/L) antes de cada evaluación (copia del recorte «in place» del original).
* Unidades del modelo: glucosa en mmol/L, insulina en mU/min y carbohidratos en mmol/min de glucosa
  (1 g = 1000/180,156 mmol). Hacia afuera todo es mg/dL, U y g (1 mmol/L = 18 mg/dL, como el original).
* **Comidas**: carbohidratos lentos (``tmaxG``) repartidos en 30 a 60 min (``meal_duration`` del escenario por
  defecto de mGIPsim). **Colaciones, rescates y colaciones no anunciadas**: carbohidratos rápidos
  (``tmaxGFast``), como los *snacks* y los rescates de 15 g del controlador SAPT del original.
* **Basal**: la de la ficha del paciente (``demographic_info.basal``, U/h), que es la del equilibrio a
  6 mmol/L; el estado inicial es ese equilibrio (``Model.preprocessing``). El bolo entra en un minuto.
* **Ejercicio**: la sesión real del día (counts/min del reloj) se convierte en FC con la relación de Swain y
  Leutholtz (:mod:`t1dsim.exercise_hr`) usando la FC de reposo y máxima del paciente; fuera de las sesiones la
  FC es la de reposo.
* **Sensibilidad que cambia de un día a otro**: ``kb1``, ``kb2`` y ``kb3`` (acción de la insulina sobre el
  transporte, la utilización y la producción de glucosa) × e^{N(0, sd²)}, como ``Vmx`` y ``kp3`` en UVA/Padova.
* El CGM es el sensor del mundo de prueba (:data:`t1dsim.test_world.TEST_SENSOR`) aplicado a la glucosa
  intersticial del modelo (estado ``IG``).

Referencia: Hovorka R. et al. (2004), *Physiol. Meas.* 25:905; py-mgipsim, https://github.com/illinoistech-itm/py-mgipsim
(commit ``b985f8c``, febrero de 2026).
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit

from t1dsim.exercise_hr import VO2_REST, DEFAULT_VO2MAX, ac_to_vo2pct
from t1dsim.sensor import SensorNoise
from t1dsim.simulator import EventLog
from t1dsim.test_world import TEST_SENSOR

DATA = Path(__file__).resolve().parent / "data" / "mgipsim"
PATIENTS = tuple(f"Patient_{i}" for i in range(1, 21))

# Orden de los parámetros del original (Parameters.as_array): el integrador los recibe en este orden.
PARAM_NAMES = ("kb1", "kb2", "kb3", "EGP0", "ke", "F01", "AG", "tmaxI", "tmaxG", "p3", "p4", "p5", "beta", "a", "BW",
               "HRrest", "HRmax", "VG", "VI", "VT_HRR", "k12", "ka1", "ka2", "ka3", "aSI", "b", "c", "dSI", "tsub",
               "p1", "p2", "p6", "p7", "p8", "tmaxGFast")
STATE_NAMES = ("S1", "S2", "I", "x1", "x2", "x3", "Q1", "Q2", "IG", "D1Slow", "D2Slow", "D1Fast", "D2Fast",
               "EEfast", "EEhighintensity", "EElongeffect")
IQ1, IIG = STATE_NAMES.index("Q1"), STATE_NAMES.index("IG")

MMOL_PER_G = 1000.0 / 180.156     # g de glucosa → mmol (UnitConversion.glucose.g_glucose_to_mmol)
MGDL_PER_MMOL = 18.0              # como concentration_mmolL_to_mgdL del original
F01_THRESHOLD = 4.5               # mmol/L (NOMINAL_F01_threshold)
FR_THRESHOLD = 9.0                # mmol/L (NOMINAL_FR_threshold)
G0_MMOL = 6.0                     # glucosa del estado inicial (Model.preprocessing)

MEAL_DURATION = (30.0, 60.0)      # min: comidas (escenario por defecto de mGIPsim)
SNACK_DURATION = 5                # min: colaciones (el original sortea 5 a 15)
RESCUE_DURATION = 1               # min: rescate de una vez, como el controlador SAPT
DAILY_CARBS_PER_KG = 3.0          # g/kg/día de la persona (supuesto del equipo; ≈ 200–260 g en estos adultos)


# ---------------------------------------------------------------------------- pacientes
@lru_cache(maxsize=None)
def _load(name):
    with open(DATA / f"{name}.json", encoding="utf-8") as fh:
        return json.load(fh)


def load_params(name):
    """Parámetros del modelo del paciente ``name`` (p. ej. ``"Patient_1"``) como diccionario."""
    return {k: float(v) for k, v in _load(name)["model_parameters"].items()}


def load_demographics(name):
    """Ficha del paciente: peso, basal [U/h], CR [g/U], factor de corrección [mg/dL/U], FC de reposo, HbA1c…"""
    return dict(_load(name)["demographic_info"])


def param_array(p):
    return np.array([float(p[k]) for k in PARAM_NAMES], dtype=float)


def basal_u_per_h(name):
    return float(load_demographics(name)["basal"])


# ---------------------------------------------------------------------------- ecuaciones
@njit(cache=True)
def _clip_q1(x, VG):
    if x[6] < VG:
        x[6] = VG
    elif x[6] > 32.0 * VG:
        x[6] = 32.0 * VG


@njit(cache=True)
def rhs(x, prm, u):
    """dx/dt del Hovorka extendido (copia de ``ExtHovorka.Model.model`` para un paciente).

    ``u`` = (carbohidratos rápidos [mmol/min], lentos [mmol/min], FC [lpm], insulina [mU/min]).
    Acota Q1 en ``x`` igual que el original (lo modifica).
    """
    kb1, kb2, kb3, EGP0, ke, F01, AG, tmaxI, tmaxG = prm[0], prm[1], prm[2], prm[3], prm[4], prm[5], prm[6], prm[7], prm[8]
    p3, p4, p5, BW, HRrest, HRmax, VG, VI, VT_HRR = prm[9], prm[10], prm[11], prm[14], prm[15], prm[16], prm[17], prm[18], prm[19]
    k12, ka1, ka2, ka3, aSI, b, c, dSI, tsub = prm[20], prm[21], prm[22], prm[23], prm[24], prm[25], prm[26], prm[27], prm[28]
    p1, p2, p6, p7, p8, tmaxGFast = prm[29], prm[30], prm[31], prm[32], prm[33], prm[34]
    _clip_q1(x, VG)
    S1, S2, I, x1, x2, x3, Q1, Q2, IG = x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8]
    D1S, D2S, D1F, D2F, EEf, EEh, EEl = x[9], x[10], x[11], x[12], x[13], x[14], x[15]
    uFast, uSlow, uHR, uIns = u[0], u[1], u[2], u[3]

    G = Q1 / VG
    hypo = (aSI * np.tanh(G / b + dSI) + c) / (aSI * np.tanh(5.0 / b + dSI) + c)
    hyper = 1.0 - 0.018 * (G - 5.55)
    kb1n, kb2n, kb3n = kb1 * hypo * hyper, kb2 * hypo * hyper, kb3 * hypo * hyper

    hrr = min(max((uHR - HRrest) / (HRmax - HRrest), 0.0), 1.0)
    hrr_high = min(max((hrr - VT_HRR) / (1.0 - VT_HRR), 0.0), 1.0)

    d = np.empty(16)
    d[0] = uIns - S1 / tmaxI
    d[1] = (S1 - S2) / tmaxI
    d[2] = S2 / (VI * tmaxI) - ke * I
    d[3] = I * kb1n - x1 * ka1
    d[4] = I * kb2n - x2 * ka2
    d[5] = I * kb3n - x3 * ka3
    f01 = BW * F01
    if G < F01_THRESHOLD:
        f01 = f01 * G / F01_THRESHOLD
    fr = 0.003 * (G - FR_THRESHOLD) * VG if G >= FR_THRESHOLD else 0.0
    uge = D2S / tmaxG + D2F / tmaxGFast
    egp = max(EGP0 * (1.0 - x3) * (1.0 + p1 * EEf + p2 * EEh), 0.0)
    d[6] = -Q1 * x1 + k12 * Q2 - f01 - fr + uge + egp - p3 * EEf
    d[7] = Q1 * x1 - k12 * Q2 - x2 * Q2 + p3 * EEf - p4 * EEf - p5 * x2 * EEl
    d[8] = (G - IG) / tsub
    d[9] = AG * uSlow - D1S / tmaxG
    d[10] = (D1S - D2S) / tmaxG
    d[11] = AG * uFast - D1F / tmaxGFast
    d[12] = (D1F - D2F) / tmaxGFast
    d[13] = p6 * hrr - p6 * EEf
    d[14] = p8 * hrr_high - p8 * EEh
    d[15] = p6 * EEf - p7 * EEl
    return d


@njit(cache=True)
def rk4_step(x, prm, u, h):
    """Un paso de RK4 como ``rk4_single_step`` del original (el recorte de Q1 alcanza al estado de partida)."""
    x = x.copy()
    k1 = rhs(x, prm, u)                       # acota Q1 en x: el paso parte del estado acotado
    k2 = rhs(x + 0.5 * h * k1, prm, u)
    k3 = rhs(x + 0.5 * h * k2, prm, u)
    k4 = rhs(x + h * k3, prm, u)
    return x + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def _nonlinear_si(p, G):
    hypo = (p["aSI"] * np.tanh(G / p["b"] + p["dSI"]) + p["c"]) / (p["aSI"] * np.tanh(5.0 / p["b"] + p["dSI"]) + p["c"])
    return hypo * (1.0 - 0.018 * (G - 5.55))


def initial_state(p, basal_mU_min, G0=G0_MMOL):
    """Estado inicial de ``Model.preprocessing``: insulina en equilibrio con la basal y glucosa ``G0`` [mmol/L]."""
    S1 = basal_mU_min * p["tmaxI"]
    I0 = S1 / p["tmaxI"] / p["ke"] / p["VI"]
    r = _nonlinear_si(p, G0)
    x1, x2, x3 = p["kb1"] * r * I0 / p["ka1"], p["kb2"] * r * I0 / p["ka2"], p["kb3"] * r * I0 / p["ka3"]
    Q1 = G0 * p["VG"]
    Q2 = x1 * Q1 / (p["k12"] + x2)
    return np.array([S1, S1, I0, x1, x2, x3, Q1, Q2, G0, 0, 0, 0, 0, 0, 0, 0], dtype=float)


def basal_equilibrium(p, G=G0_MMOL):
    """Basal [mU/min] que deja la glucosa en ``G`` [mmol/L] (``Model.get_basal_equilibrium``)."""
    kb1, kb2, kb3 = (p[k] * _nonlinear_si(p, G) for k in ("kb1", "kb2", "kb3"))
    VI, ke, EGP0, VG, k12 = p["VI"], p["ke"], p["EGP0"], p["VG"], p["k12"]
    ka1, ka2, ka3, F = p["ka1"], p["ka2"], p["ka3"], p["BW"] * p["F01"]
    root = np.sqrt(ka1 * EGP0 ** 2 * k12 ** 2 * ka2 ** 2 * kb3 ** 2 + 2 * ka1 * EGP0 ** 2 * k12 * ka2 * ka3 * kb2 * kb3
                   + ka1 * EGP0 ** 2 * ka3 ** 2 * kb2 ** 2 - 2 * ka1 * EGP0 * F * k12 * ka2 * ka3 * kb2 * kb3
                   - 2 * ka1 * EGP0 * F * ka3 ** 2 * kb2 ** 2 + 4 * G * VG * kb1 * EGP0 * k12 * ka2 * ka3 ** 2 * kb2
                   + ka1 * F ** 2 * ka3 ** 2 * kb2 ** 2 - 4 * G * VG * kb1 * F * k12 * ka2 * ka3 ** 2 * kb2)
    num = (VI * np.sqrt(ka1) * ke * root + EGP0 * VI * ka1 * ka3 * kb2 * ke - F * VI * ka1 * ka3 * kb2 * ke
           - EGP0 * VI * k12 * ka1 * ka2 * kb3 * ke)
    return float(num / (2 * (EGP0 * ka1 * kb2 * kb3 + G * VG * ka3 * kb1 * kb2)))


# ---------------------------------------------------------------------------- un paciente que avanza minuto a minuto
class MGIPsimPatient:
    """Un paciente del Hovorka extendido que avanza de a un minuto con entradas constantes en el minuto."""

    def __init__(self, params, basal_u_per_h, x0=None):
        self.p = dict(params)
        self.prm = param_array(self.p)
        self.basal_mU_min = basal_u_per_h * 1000.0 / 60.0
        self.x = initial_state(self.p, self.basal_mU_min) if x0 is None else np.asarray(x0, float).copy()

    @property
    def blood_glucose(self):
        """Glucosa en plasma [mg/dL] (Q1/VG)."""
        return float(self.x[IQ1] / self.p["VG"] * MGDL_PER_MMOL)

    @property
    def interstitial_glucose(self):
        """Glucosa intersticial [mg/dL] (la salida del original, estado IG)."""
        return float(self.x[IIG] * MGDL_PER_MMOL)

    def step(self, fast_g_min=0.0, slow_g_min=0.0, hr=None, insulin_u_min=0.0):
        """Un minuto: carbohidratos [g/min], FC [lpm] (reposo si ``None``) e insulina **además** de la basal [U/min]."""
        u = np.array([fast_g_min * MMOL_PER_G, slow_g_min * MMOL_PER_G, self.p["HRrest"] if hr is None else hr,
                      self.basal_mU_min + 1000.0 * insulin_u_min])
        self.x = rk4_step(self.x, self.prm, u, 1.0)


def ac_to_hr(ac, hr_rest, hr_max, vo2max=DEFAULT_VO2MAX):
    """Counts/min del reloj → FC [lpm]: %VO2máx (ec. 12) y la relación de Swain y Leutholtz invertida."""
    frac = np.clip(ac_to_vo2pct(ac) / 100.0, 0.0, 1.0)
    r = VO2_REST / vo2max
    hrr = np.clip((frac - r) / (1.0 - r), 0.0, 1.0)
    return hr_rest + hrr * (hr_max - hr_rest)


# ---------------------------------------------------------------------------- el mundo «real» del lazo cerrado
class MGIPsimWorld:
    """Paciente «real» de mGIPsim con la interfaz de :class:`mpc.closed_loop.SimWorld`."""

    def __init__(self, params, basal_u_per_h, plan, rng, sensitivity_sd=0.0, sensor=TEST_SENSOR):
        factor = float(np.exp(rng.normal(0.0, sensitivity_sd))) if sensitivity_sd else 1.0
        p = dict(params, kb1=params["kb1"] * factor, kb2=params["kb2"] * factor, kb3=params["kb3"] * factor)
        self.patient = MGIPsimPatient(p, basal_u_per_h)
        self.noise = SensorNoise(sensor, np.random.default_rng(plan.seed))
        n = plan.n_minutes + 60
        self.n = n
        self.G = np.full(n + 1, np.nan)
        self.Gsub = np.full(n + 1, np.nan)
        self.G[0], self.Gsub[0] = self.patient.blood_glucose, self.patient.interstitial_glucose
        self.slow = np.zeros(n + 1)           # g/min por minuto
        self.fast = np.zeros(n + 1)
        self.bolus = np.zeros(n + 1)          # U en el minuto
        self.watch = np.zeros(n + 1)          # counts/min de la sesión real (lo que mide el reloj)
        self.hr = np.full(n + 1, p["HRrest"])
        self.t = 0
        self.log = EventLog()
        durations = np.random.default_rng([plan.seed, 5])   # duración de cada comida (sorteo aparte)
        for m in plan.meals:
            self._carbs(m.t, m.grams_true, int(round(durations.uniform(*MEAL_DURATION))), "meal", slow=True)
        for m in getattr(plan, "unlogged", ()):
            self._carbs(m.t, m.grams_true, int(round(durations.uniform(*MEAL_DURATION))), "unlogged", slow=True)
            if m.own_bolus > 0:
                self.add_bolus(m.t, m.own_bolus)
        for t_snack, grams in plan.hidden_snacks:
            self._carbs(t_snack, grams, SNACK_DURATION, "hidden_snack", slow=False)
        for s in plan.actual:
            prof = s.profile()
            t0, t1 = int(s.t_start), min(int(s.t_start) + len(prof), n + 1)
            self.watch[t0:t1] = prof[:t1 - t0]
            self.hr[t0:t1] = ac_to_hr(prof[:t1 - t0], p["HRrest"], p["HRmax"])
            self.log.sessions.append((t0, t1, s.kind))

    def _carbs(self, t, grams, duration, kind, slow):
        t, duration = int(t), max(1, int(duration))
        target = self.slow if slow else self.fast
        stop = min(t + duration, self.n + 1)
        target[t:stop] += grams / duration
        self.log.meals.append((t, float(grams), 1.0, float(duration), kind))

    def _advance(self, t):
        while self.t < t:
            k = self.t
            self.patient.step(self.fast[k], self.slow[k], self.hr[k], self.bolus[k])
            self.t += 1
            self.G[self.t] = self.patient.blood_glucose
            self.Gsub[self.t] = self.patient.interstitial_glucose

    def read(self, t):
        self._advance(t)
        return float(self.noise.read(self.Gsub, [t])[0])

    def ac(self, t0, t1):
        return self.watch[t0:t1].copy()

    def add_bolus(self, t, units):
        self.bolus[int(t)] += units
        self.log.boluses.append((int(t), float(units)))

    def add_carbs(self, t, grams, tau, kind):
        self._carbs(t, grams, RESCUE_DURATION if kind == "rescue" else SNACK_DURATION, kind, slow=False)

    def blood(self, t):
        """Glucosa en sangre en el minuto ``t`` (ya simulado) [mg/dL]."""
        return float(self.G[int(t)])

    def finish(self, n):
        self._advance(n)
        return self.G[:n + 1].copy(), self.log, self.watch[:n].copy()
