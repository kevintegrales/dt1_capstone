"""Replay con datos reales en **UVA/Padova** y **mGIPsim** (pruebas finales, fase R1).

Para comparar qué modelo se parece más a personas reales, se ajustan a cada persona **pocos parámetros** de los
dos modelos externos, partiendo de la persona virtual más parecida, con el mismo optimizador que el gemelo
(``scipy.optimize.least_squares``, método ``trf``, como :mod:`t1dsim.fit`):

* ``s_ins``: escala de la sensibilidad a la insulina (UVA/Padova: ``Vmx`` y ``kp3``; mGIPsim: ``kb1``, ``kb2`` y
  ``kb3``, como la variación de un día a otro de los mundos de prueba). En UVA/Padova la insulina de referencia
  ``Ib`` es la de la basal real de la persona, como en simglucose (cada persona virtual tiene la de su basal): así
  la basal sola no cambia la utilización de glucosa y siempre hay equilibrio;
* ``Gb``: glucosa de reposo [mg/dL]. La producción de glucosa (UVA/Padova: ``kp1``; mGIPsim: ``EGP0``) se fija
  para que, con la basal real de la persona y sin comidas, la glucosa quede en ``Gb``. Sin esto la basal real (que
  no es la de la persona virtual) haría subir o bajar la glucosa todo el día;
* ``s_vel``: velocidad de absorción de las comidas (UVA/Padova: ``kmax``, ``kmin`` y ``kabs``; mGIPsim:
  ``1/tmaxG``);
* ``s_cho``: cantidad efectiva de las comidas (escala los gramos registrados, como ``f`` en Deichmann).

Así cada modelo ajusta 4 parámetros comunes a la ventana de días, frente a 5 del gemelo de Deichmann (``p1``,
``p3``, ``Gb``, ``f`` y ``tau``). Cada día parte del equilibrio con la basal y la primera lectura (como
:func:`t1dsim.validation.predict_day`), y el pronóstico corrige el nivel con el CGM en cada origen (como
:func:`t1dsim.validation.horizon_forecast` sin tendencia).

Las ecuaciones son las de :mod:`mpc.uva_padova` y :mod:`mpc.mgipsim`. La de UVA/Padova se integra aquí con RK4 de
paso fijo (``UVA_SUBSTEPS`` por minuto) compilado con numba, en vez del ``dopri5`` minuto a minuto del mundo de
prueba, porque el ajuste simula miles de días; :func:`uva_simulate` se compara con el original en las pruebas.
UVA/Padova no tiene ejercicio: solo se usa en días sin sesión (ni los dos siguientes a una sesión).
"""

from dataclasses import dataclass, field

import numpy as np
from numba import njit
from scipy.optimize import brentq, least_squares

from . import mgipsim as mg
from . import uva_padova as uva

UVA_SUBSTEPS = 2                 # pasos de RK4 por minuto
MG_MEAL_MIN = 30                 # min: una comida registrada se come en 30 min (mínimo del escenario de mGIPsim)
UVA_EAT_RATE = uva.EAT_RATE      # g/min, como simglucose
MICRO = 1e6                      # μU por U

# Orden de los parámetros de UVA/Padova en el arreglo que recibe numba
UVA_NAMES = ("kmax", "kmin", "kabs", "b", "d", "f", "BW", "kp1", "kp2", "kp3", "Fsnc", "ke1", "ke2", "k1", "k2",
             "Vm0", "Vmx", "Km0", "m1", "m2", "m4", "m30", "Vi", "p2u", "Ib", "ki", "ka1", "ka2", "kd", "ksc", "Vg")

# Cotas de los parámetros ajustados (en el espacio del optimizador: log para las escalas)
BOUNDS = {"s_ins": (0.03, 5.0), "Gb": (60.0, 250.0), "s_vel": (0.1, 5.0), "s_cho": (0.1, 3.0)}
NAMES = ("s_ins", "Gb", "s_vel", "s_cho")


# ============================================================================ UVA/Padova
@njit(cache=True)
def _uva_rhs(x, prm, cho, ins, last_qsto, last_food):
    kmax, kmin, kabs, b, d_, f, BW = prm[0], prm[1], prm[2], prm[3], prm[4], prm[5], prm[6]
    kp1, kp2, kp3, Fsnc, ke1, ke2, k1, k2 = prm[7], prm[8], prm[9], prm[10], prm[11], prm[12], prm[13], prm[14]
    Vm0, Vmx, Km0, m1, m2, m4, m30, Vi = prm[15], prm[16], prm[17], prm[18], prm[19], prm[20], prm[21], prm[22]
    p2u, Ib, ki, ka1, ka2, kd, ksc = prm[23], prm[24], prm[25], prm[26], prm[27], prm[28], prm[29]
    dx = np.zeros(13)
    dd = cho * 1000.0
    insr = ins * 6000.0 / BW
    qsto = x[0] + x[1]
    dbar = last_qsto + last_food * 1000.0
    dx[0] = -kmax * x[0] + dd
    if dbar > 0:
        aa = 5.0 / (2.0 * dbar * (1.0 - b))
        cc = 5.0 / (2.0 * dbar * d_)
        kgut = kmin + (kmax - kmin) / 2.0 * (np.tanh(aa * (qsto - b * dbar)) - np.tanh(cc * (qsto - d_ * dbar)) + 2.0)
    else:
        kgut = kmax
    dx[1] = kmax * x[0] - x[1] * kgut
    dx[2] = kgut * x[1] - kabs * x[2]
    rat = f * kabs * x[2] / BW
    egp = kp1 - kp2 * x[3] - kp3 * x[8]
    et = ke1 * (x[3] - ke2) if x[3] > ke2 else 0.0
    dx[3] = max(egp, 0.0) + rat - Fsnc - et - k1 * x[3] + k2 * x[4]
    if x[3] < 0:
        dx[3] = 0.0
    vmt = Vm0 + Vmx * x[6]
    uid = vmt * x[4] / (Km0 + x[4])
    dx[4] = -uid + k1 * x[3] - k2 * x[4]
    if x[4] < 0:
        dx[4] = 0.0
    dx[5] = -(m2 + m4) * x[5] + m1 * x[9] + ka1 * x[10] + ka2 * x[11]
    it = x[5] / Vi
    if x[5] < 0:
        dx[5] = 0.0
    dx[6] = -p2u * x[6] + p2u * (it - Ib)
    dx[7] = -ki * (x[7] - it)
    dx[8] = -ki * (x[8] - x[7])
    dx[9] = -(m1 + m30) * x[9] + m2 * x[5]
    if x[9] < 0:
        dx[9] = 0.0
    dx[10] = insr - (ka1 + kd) * x[10]
    if x[10] < 0:
        dx[10] = 0.0
    dx[11] = kd * x[10] - ka2 * x[11]
    if x[11] < 0:
        dx[11] = 0.0
    dx[12] = -ksc * x[12] + ksc * x[3]
    if x[12] < 0:
        dx[12] = 0.0
    return dx


@njit(cache=True)
def uva_simulate(x0, prm, cho, ins, memory, substeps):
    """Simula minuto a minuto. ``cho`` [g/min] e ``ins`` [U/min] por minuto.

    ``memory`` = (last_qsto, last_foodtaken, last_cho, eating) al inicio (la memoria de la comida en curso de
    simglucose). Devuelve los estados al inicio de cada minuto y al final (n + 1 filas) y la memoria por minuto.
    """
    n = cho.shape[0]
    X = np.empty((n + 1, 13))
    M = np.empty((n + 1, 4))
    x = x0.copy()
    last_qsto, last_food, last_cho, eating = memory[0], memory[1], memory[2], memory[3]
    X[0] = x
    M[0, 0], M[0, 1], M[0, 2], M[0, 3] = last_qsto, last_food, last_cho, eating
    h = 1.0 / substeps
    for k in range(n):
        c = cho[k]
        if c > 0 and last_cho <= 0:
            last_qsto = x[0] + x[1]
            last_food = 0.0
            eating = 1.0
        if eating > 0:
            last_food += c
        if c <= 0 and last_cho > 0:
            eating = 0.0
        last_cho = c
        for _ in range(substeps):
            k1 = _uva_rhs(x, prm, c, ins[k], last_qsto, last_food)
            k2 = _uva_rhs(x + 0.5 * h * k1, prm, c, ins[k], last_qsto, last_food)
            k3 = _uva_rhs(x + 0.5 * h * k2, prm, c, ins[k], last_qsto, last_food)
            k4 = _uva_rhs(x + h * k3, prm, c, ins[k], last_qsto, last_food)
            x = x + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        X[k + 1] = x
        M[k + 1, 0], M[k + 1, 1], M[k + 1, 2], M[k + 1, 3] = last_qsto, last_food, last_cho, eating
    return X, M


def uva_param_array(p):
    return np.array([float(p[k]) for k in UVA_NAMES], dtype=float)


def uva_cho_series(meals, n, scale=1.0):
    """Gramos registrados → g/min comidos a 5 g/min, en orden (como ``UVAPadovaPatient.step``)."""
    cho = np.zeros(n)
    pending = 0.0
    planned = np.zeros(n)
    for t, g in meals:
        if 0 <= int(t) < n:
            planned[int(t)] += g * scale
    for k in range(n):
        pending += planned[k]
        c = min(UVA_EAT_RATE, pending) if pending > 0 else 0.0
        pending = max(0.0, pending - c)
        cho[k] = c
    return cho


def uva_basal_plasma_insulin(p, basal_u_min):
    """Insulina plasmática [pmol/L] en equilibrio con la basal ``basal_u_min`` [U/min]."""
    ins = basal_u_min * 6000.0 / p["BW"]
    x10 = ins / (p["ka1"] + p["kd"])
    x11 = p["kd"] * x10 / p["ka2"]
    x5 = (p["ka1"] * x10 + p["ka2"] * x11) / (p["m2"] + p["m4"] - p["m1"] * p["m2"] / (p["m1"] + p["m30"]))
    return x5 / p["Vi"]


def uva_equilibrium(p, basal_u_min, G):
    """(kp1, estado) para que con la basal ``basal_u_min`` [U/min] y sin comidas la glucosa quede en ``G`` [mg/dL].

    Devuelve ``None`` si no hay equilibrio (p. ej. producción de glucosa negativa).
    """
    ins = basal_u_min * 6000.0 / p["BW"]
    x10 = ins / (p["ka1"] + p["kd"])
    x11 = p["kd"] * x10 / p["ka2"]
    x5 = (p["ka1"] * x10 + p["ka2"] * x11) / (p["m2"] + p["m4"] - p["m1"] * p["m2"] / (p["m1"] + p["m30"]))
    x9 = p["m2"] * x5 / (p["m1"] + p["m30"])
    it = x5 / p["Vi"]
    X = it - p["Ib"]
    Gp = G * p["Vg"]
    vm = p["Vm0"] + p["Vmx"] * X
    k1gp = p["k1"] * Gp

    def gt_eq(gt):
        return p["k2"] * gt + vm * gt / (p["Km0"] + gt) - k1gp

    hi = k1gp / p["k2"]
    if vm < 0 or gt_eq(0.0) > 0 or gt_eq(hi) < 0:
        return None
    Gt = brentq(gt_eq, 0.0, hi) if hi > 0 else 0.0
    et = p["ke1"] * (Gp - p["ke2"]) if Gp > p["ke2"] else 0.0
    egp = p["Fsnc"] + et + k1gp - p["k2"] * Gt
    if egp <= 0:
        return None
    kp1 = egp + p["kp2"] * Gp + p["kp3"] * it
    x = np.array([0.0, 0.0, 0.0, Gp, Gt, x5, X, it, it, x9, x10, x11, Gp], dtype=float)
    return kp1, x


UVA_GLUCOSE = (3, 4, 12)   # estados que se escalan para mover la glucosa (Gp, Gt, Gs)


# ============================================================================ mGIPsim
@njit(cache=True)
def mg_simulate(x0, prm, fast, slow, hr, ins_mU):
    """Simula minuto a minuto con RK4 (como :class:`mpc.mgipsim.MGIPsimPatient`). Entradas en mmol/min, lpm y
    mU/min (basal incluida). Devuelve los estados al inicio de cada minuto y al final (n + 1 filas)."""
    n = fast.shape[0]
    X = np.empty((n + 1, x0.shape[0]))
    x = x0.copy()
    X[0] = x
    u = np.empty(4)
    for k in range(n):
        u[0], u[1], u[2], u[3] = fast[k], slow[k], hr[k], ins_mU[k]
        x = mg.rk4_step(x, prm, u, 1.0)
        X[k + 1] = x
    return X


def mg_egp_for(p, basal_mU_min, G_mgdl):
    """EGP0 [mmol/min] que deja la glucosa en ``G_mgdl`` con la basal dada y sin comidas, o ``None``.

    Equilibrio de Q1 con la insulina y Q2 de :func:`mpc.mgipsim.initial_state`, incluido el consumo cerebral bajo
    4,5 mmol/L y la pérdida renal sobre 9 mmol/L (que ``basal_equilibrium`` del original no considera):
    ``EGP0 (1 − x3) = Q1 x1 − k12 Q2 + F01c + FR``.
    """
    G = G_mgdl / mg.MGDL_PER_MMOL
    x = mg.initial_state(p, basal_mU_min, G)
    x1, x3, Q1, Q2 = x[3], x[5], x[6], x[7]
    if x3 >= 1.0:
        return None
    f01 = p["BW"] * p["F01"] * (G / mg.F01_THRESHOLD if G < mg.F01_THRESHOLD else 1.0)
    fr = 0.003 * (G - mg.FR_THRESHOLD) * p["VG"] if G >= mg.FR_THRESHOLD else 0.0
    egp = (Q1 * x1 - p["k12"] * Q2 + f01 + fr) / (1.0 - x3)
    return float(egp) if egp > 0 else None


MG_GLUCOSE = (mg.STATE_NAMES.index("Q1"), mg.STATE_NAMES.index("Q2"), mg.STATE_NAMES.index("IG"))


# ============================================================================ elección de la persona virtual
def uva_basal_u_day(name):
    p = uva.load_params(name)
    return uva.basal_u_per_min(p) * 1440.0


def nearest_virtual(model, basal_u_day):
    """Persona virtual (adultos) con la basal diaria más parecida (en escala log). El peso no está en la plataforma."""
    if model == "uva":
        names = uva.ADULTS
        basal = {n: uva_basal_u_day(n) for n in names}
    else:
        names = mg.PATIENTS
        basal = {n: mg.basal_u_per_h(n) * 24.0 for n in names}
    return min(names, key=lambda n: abs(np.log(basal[n] / basal_u_day)))


# ============================================================================ modelo ajustable
@dataclass
class DayInputs:
    """Lo que el modelo necesita de un día (desde un :class:`t1dsim.data.schema.DayData`)."""

    n: int
    cgm_t: np.ndarray
    cgm: np.ndarray
    meals: list
    ins_u_min: np.ndarray        # insulina total [U/min] por minuto: basal + bolos
    basal_u_min: float           # basal promedio del día [U/min] (para el equilibrio)
    ac: np.ndarray
    name: str = ""

    @classmethod
    def from_day(cls, day):
        ins = np.asarray(day.ub_series, dtype=float) / MICRO
        basal = float(np.mean(ins))
        ins = ins.copy()
        for t, u in day.boluses:
            if 0 <= int(t) < day.n_minutes:
                ins[int(t)] += u
        return cls(n=day.n_minutes, cgm_t=np.asarray(day.cgm_t, int), cgm=np.asarray(day.cgm, float),
                   meals=list(day.meals), ins_u_min=ins, basal_u_min=basal, ac=np.asarray(day.ac, float), name=day.name)


@dataclass
class ExternalModel:
    """UVA/Padova o mGIPsim con los 4 parámetros de la persona: simula días reales."""

    kind: str                     # "uva" o "mgipsim"
    virtual: str
    values: dict = field(default_factory=lambda: {"s_ins": 1.0, "Gb": 120.0, "s_vel": 1.0, "s_cho": 1.0})

    def __post_init__(self):
        if self.kind == "uva":
            self.base = uva.load_params(self.virtual)
        else:
            self.base = mg.load_params(self.virtual)

    # ------------------------------------------------------------------ parámetros
    def params(self, basal_u_min):
        """Parámetros del modelo con los valores ajustados y la basal del día; ``None`` si no hay equilibrio."""
        v = self.values
        if self.kind == "uva":
            p = dict(self.base)
            p.update(Vmx=p["Vmx"] * v["s_ins"], kp3=p["kp3"] * v["s_ins"], kmax=p["kmax"] * v["s_vel"],
                     kmin=p["kmin"] * v["s_vel"], kabs=p["kabs"] * v["s_vel"])
            p["Ib"] = uva_basal_plasma_insulin(p, basal_u_min)   # como en simglucose: Ib es la de su propia basal
            eq = uva_equilibrium(p, basal_u_min, v["Gb"])
            if eq is None:
                return None
            p["kp1"] = eq[0]
            return p
        p = dict(self.base)
        p.update(kb1=p["kb1"] * v["s_ins"], kb2=p["kb2"] * v["s_ins"], kb3=p["kb3"] * v["s_ins"],
                 tmaxG=p["tmaxG"] / v["s_vel"])
        egp = mg_egp_for(p, basal_u_min * 1000.0, v["Gb"])
        if egp is None:
            return None
        p["EGP0"] = egp
        return p

    def start_state(self, p, basal_u_min, G0):
        """Equilibrio con la basal y la glucosa en la primera lectura ``G0``."""
        if self.kind == "uva":
            _, x = uva_equilibrium(p, basal_u_min, self.values["Gb"])
            x = x.copy()
            x[list(UVA_GLUCOSE)] *= G0 / self.values["Gb"]
            return x
        return mg.initial_state(p, basal_u_min * 1000.0, G0 / mg.MGDL_PER_MMOL)

    # ------------------------------------------------------------------ simulación
    def _drivers(self, d, p):
        if self.kind == "uva":
            return uva_cho_series(d.meals, d.n, self.values["s_cho"]), d.ins_u_min
        slow = np.zeros(d.n)
        for t, g in d.meals:
            t = int(t)
            stop = min(d.n, t + MG_MEAL_MIN)
            if 0 <= t < d.n:
                slow[t:stop] += g * self.values["s_cho"] / MG_MEAL_MIN
        hr = mg.ac_to_hr(d.ac, p["HRrest"], p["HRmax"])
        return (np.zeros(d.n), slow * mg.MMOL_PER_G, hr, d.ins_u_min * 1000.0)

    def simulate_day(self, d, x0=None):
        """(estados por minuto, memoria de comidas o None, parámetros) del día, o ``None`` si no hay equilibrio."""
        p = self.params(d.basal_u_min)
        if p is None:
            return None
        x0 = self.start_state(p, d.basal_u_min, float(d.cgm[0])) if x0 is None else x0
        if self.kind == "uva":
            cho, ins = self._drivers(d, p)
            X, M = uva_simulate(x0, uva_param_array(p), cho, ins, np.zeros(4), UVA_SUBSTEPS)
            return X, M, p
        fast, slow, hr, ins = self._drivers(d, p)
        return mg_simulate(x0, mg.param_array(p), fast, slow, hr, ins), None, p

    def cgm_trace(self, X, p):
        """Glucosa que ve el sensor [mg/dL]: subcutánea (UVA/Padova) o intersticial (mGIPsim)."""
        if self.kind == "uva":
            return X[:, 12] / p["Vg"]
        return X[:, MG_GLUCOSE[2]] * mg.MGDL_PER_MMOL

    def replay(self, d, with_max=False):
        """Glucosa del modelo en los minutos con lectura (día completo, sin corregir) o ``None``.

        Con ``with_max`` devuelve también el máximo de la glucosa del modelo en el día (para detectar divergencias).
        """
        out = self.simulate_day(d)
        if out is None:
            return (None, float("nan")) if with_max else None
        X, _, p = out
        tr = self.cgm_trace(X, p)
        return (tr[d.cgm_t], float(np.nanmax(tr))) if with_max else tr[d.cgm_t]

    def forecast(self, d, origins, horizons):
        """Pronóstico desde cada origen corrigiendo el nivel con la lectura: {h: (t_objetivo, predicho, observado)}."""
        out = self.simulate_day(d)
        res = {h: ([], [], []) for h in horizons}
        if out is None:
            return res
        X, M, p = out
        trace = self.cgm_trace(X, p)
        cgm_at = dict(zip(d.cgm_t.tolist(), d.cgm.tolist()))
        h_max = max(horizons)
        if self.kind == "uva":
            cho, ins = self._drivers(d, p)
            prm = uva_param_array(p)
        else:
            fast, slow, hr, ins = self._drivers(d, p)
            prm = mg.param_array(p)
        idx = list(UVA_GLUCOSE if self.kind == "uva" else MG_GLUCOSE)
        for t0 in origins:
            span = min(h_max, d.n - t0)
            if span <= 0 or trace[t0] <= 0:
                continue
            x = X[t0].copy()
            x[idx] *= cgm_at[t0] / trace[t0]
            if self.kind == "uva":
                Xf, _ = uva_simulate(x, prm, cho[t0:t0 + span], ins[t0:t0 + span], M[t0].copy(), UVA_SUBSTEPS)
            else:
                Xf = mg_simulate(x, prm, fast[t0:t0 + span], slow[t0:t0 + span], hr[t0:t0 + span], ins[t0:t0 + span])
            tr = self.cgm_trace(Xf, p)
            for h in horizons:
                if h <= span and (t0 + h) in cgm_at:
                    res[h][0].append(t0 + h)
                    res[h][1].append(float(tr[h]))
                    res[h][2].append(cgm_at[t0 + h])
        return res


# ============================================================================ ajuste
def _theta(values):
    return np.array([np.log(values["s_ins"]), values["Gb"] / 100.0, np.log(values["s_vel"]), np.log(values["s_cho"])])


def _values(theta):
    return {"s_ins": float(np.exp(theta[0])), "Gb": float(theta[1] * 100.0), "s_vel": float(np.exp(theta[2])),
            "s_cho": float(np.exp(theta[3]))}


_LO = _theta({k: BOUNDS[k][0] for k in NAMES})
_HI = _theta({k: BOUNDS[k][1] for k in NAMES})
BAD_RESIDUAL = 400.0    # mg/dL: residuo de un día sin equilibrio (empuja al optimizador fuera de esa zona)


@dataclass
class ExternalFit:
    model: ExternalModel
    rmsd: float
    n_days: int
    nfev: int


def fit_external(kind, virtual, days, n_starts=3, seed=0, max_nfev=200):
    """Ajusta (s_ins, Gb, s_vel, s_cho) comunes a ``days`` (lista de :class:`DayInputs`)."""
    model = ExternalModel(kind, virtual)

    def residuals(theta):
        model.values = _values(theta)
        parts = []
        for d in days:
            r = model.replay(d)
            parts.append(np.full(len(d.cgm), BAD_RESIDUAL) if r is None or not np.all(np.isfinite(r)) else r - d.cgm)
        return np.concatenate(parts)

    rng = np.random.default_rng(seed)
    mean_g = float(np.clip(np.mean(np.concatenate([d.cgm for d in days])), *BOUNDS["Gb"]))
    starts = [_theta({"s_ins": 1.0, "Gb": mean_g, "s_vel": 1.0, "s_cho": 1.0})]
    for _ in range(max(0, n_starts - 1)):
        starts.append(rng.uniform(_LO, _HI))
    best, nfev = None, 0
    for th0 in starts:
        sol = least_squares(residuals, np.clip(th0, _LO + 1e-9, _HI - 1e-9), bounds=(_LO, _HI), method="trf",
                            max_nfev=max_nfev, diff_step=1e-3)
        nfev += sol.nfev
        if best is None or sol.cost < best.cost:
            best = sol
    model.values = _values(best.x)
    n = sum(len(d.cgm) for d in days)
    return ExternalFit(model=model, rmsd=float(np.sqrt(2 * best.cost / n)), n_days=len(days), nfev=nfev)
