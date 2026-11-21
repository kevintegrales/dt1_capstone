"""Estimación del estado oculto: reconstrucción por simulación + filtro de Kalman unscented.

El CGM solo mide glucosa; el MPC necesita los 14 estados para simular (Propuesta secc. 7).

1. **Reconstrucción por simulación.** El gemelo simula con lo registrado (dosis, comidas,
   ejercicio, basal). Los estados de insulina y de ejercicio dependen solo de esas entradas,
   así que se conocen sin filtro (lazo abierto).
2. **UKF solo sobre lo observable** (decisión de la Propuesta): ``z = (X, Q1, Q2, Gcgm, d, s)``,
   donde ``d`` [mg/kg/min] es una perturbación aditiva en dQ1/dt que absorbe comidas no
   registradas, errores de dosis y desajustes del modelo, y ``s`` es la sensibilidad a la
   insulina relativa a la del ajuste (multiplica a p3; decisión M22, como el MPC de ETH Zúrich).
   Ambas son caminatas aleatorias. Los puntos sigma son filas de un mismo lote de
   :func:`t1dsim.integrate.simulate`, cada una con su ``d`` en el canal de entrada y su p3.
   La medición (CGM = Gcgm + ruido) es lineal.
3. **Test NIS.** Si la innovación normalizada ν²/S sale de su banda (χ² de 1 grado de libertad
   al 99.9 %) en varias lecturas seguidas, el filtro se reinicia con la reconstrucción.
   Las lecturas en el tope del sensor (40 o 400 mg/dL) son censuradas: solo dicen «al menos
   400» (o «a lo más 40»), así que no corrigen si el gemelo ya está más allá.
4. **Observabilidad.** :func:`observability` calcula el rango de la matriz de observabilidad
   linealizada (por diferencias finitas) en el estado actual.

Modos (``EstimatorSettings.mode``): ``"ukf"`` (por defecto), ``"level"`` (ablación: solo
reconstrucción y el nivel de glucosa ajustado a cada lectura, como el pronóstico de la Fase 6)
y ``"open_loop"`` (solo reconstrucción).
"""

import numpy as np

from t1dsim.config import VANILLA
from t1dsim.integrate import simulate
from t1dsim.layout import S, U
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, P
from t1dsim.simulator import Simulator
from t1dsim.steady_state import initial_states

FILTER_STATES = (S["X"], S["Q1"], S["Q2"], S["Gcgm"])
FILTER_NAMES = ("X", "Q1", "Q2", "Gcgm", "d", "s")
N_Z = len(FILTER_NAMES)
_G = 3  # posición de Gcgm en z


def sigma_points(mean, cov, alpha=1.0, beta=2.0, kappa=0.0):
    """Puntos sigma escalados de van der Merwe y sus pesos."""
    n = len(mean)
    lam = alpha ** 2 * (n + kappa) - n
    cov = 0.5 * (cov + cov.T)
    try:
        L = np.linalg.cholesky((n + lam) * cov)
    except np.linalg.LinAlgError:
        w, V = np.linalg.eigh(cov)
        L = V @ np.diag(np.sqrt(np.clip(w, 1e-12, None) * (n + lam)))
    pts = np.vstack([mean, mean + L.T, mean - L.T])
    wm = np.full(2 * n + 1, 1.0 / (2 * (n + lam)))
    wc = wm.copy()
    wm[0] = lam / (n + lam)
    wc[0] = lam / (n + lam) + (1 - alpha ** 2 + beta)
    return pts, wm, wc


class StateEstimator:
    """Gemelo que sigue al paciente: guarda lo registrado y estima el estado actual."""

    def __init__(self, params, ub, settings, tod0=0.0, G0=None, meal_f=DEFAULT_MEAL_F, meal_tau=DEFAULT_MEAL_TAU,
                 horizon=2880, config=VANILLA):
        self.settings = settings
        self.config = config
        self.meal_f = float(meal_f)
        self.meal_tau = float(meal_tau)
        self.sim = Simulator(params, config=config, horizon=horizon, tod0=tod0)
        self.sim.reset(ub=ub, G0=G0)
        self.params = self.sim.params(0)
        self.Xb = self.params["p3"] / self.params["p2"] * self.params["Ib"]
        self.p3 = self.params["p3"]
        self.d = 0.0
        self.s = 1.0
        self.P = self._P0()
        self.cgm = []           # (t, lectura)
        self.meals = []         # (t, gramos, f, τm) registradas en el gemelo
        self.strikes = 0
        self.resets = []        # minutos en que se reinició el filtro
        self.nis = []           # (t, ν²/S)
        self.d_hist = []        # (t, d estimada)

    # ------------------------------------------------------------- matrices
    def _P0(self):
        st, vg = self.settings, self.params["Vg"]
        p0_s = st.p0_s if st.estimate_sensitivity else 1e-6
        return np.diag([(st.p0_X_rel * self.Xb) ** 2, (st.p0_G * vg) ** 2, (st.p0_G * vg) ** 2, st.p0_G ** 2,
                        st.p0_d ** 2, p0_s ** 2])

    def _Q(self, dt):
        st = self.settings
        q_s = st.q_s if st.estimate_sensitivity else 0.0
        return np.diag([(st.q_X_rel * self.Xb) ** 2, st.q_Q1 ** 2, st.q_Q2 ** 2, st.q_Gcgm ** 2, st.q_d ** 2,
                        q_s ** 2]) * dt

    @property
    def t(self):
        return self.sim.t

    @property
    def x(self):
        return self.sim.x[0]

    def z(self):
        return np.r_[self.sim.x[0, list(FILTER_STATES)], self.d, self.s]

    # ------------------------------------------------------------- registrar (lo que sabe el gemelo)
    def add_bolus(self, t, units):
        self.sim.add_bolus(t, units)

    def add_meal(self, t, grams, tau=None, f=None, kind="meal"):
        f = self.meal_f if f is None else f
        tau = self.meal_tau if tau is None else tau
        self.sim.add_meal(t, grams, f=f, tau_m=tau, kind=kind)
        self.meals.append((int(t), float(grams), float(f), float(tau)))

    def add_session(self, session):
        """Sesión planificada: su intensidad prevista entra en la línea de tiempo del gemelo."""
        self.sim.add_exercise(session.t_start, session.t_end, session.profile(), kind=session.kind)

    def set_ac(self, t_from, t_to, ac):
        """Intensidad medida (FC del reloj) que reemplaza a la planificada en esos minutos."""
        a, b = int(t_from), int(t_to)
        self.sim._ensure(b)
        self.sim.timeline[0, a:b, U["AC"]] = ac

    # ------------------------------------------------------------- filtrar
    def update(self, t, y):
        """Avanza el gemelo hasta ``t`` y asimila la lectura ``y`` (NaN = solo predecir)."""
        t = int(t)
        if t > self.sim.t:
            self._predict(t)
        if y is not None and np.isfinite(y):
            self.cgm.append((t, float(y)))
            mode = self.settings.mode
            if mode == "ukf":
                self._correct(t, float(y))
            elif mode == "level":
                self._level(float(y))
        self.d_hist.append((t, self.d))

    def _predict(self, t_to):
        sim = self.sim
        t0 = sim.t
        dt = t_to - t0
        sim._ensure(t_to)
        inputs = sim.timeline[:, t0:t_to].copy()
        if self.settings.mode != "ukf":
            inputs[:, :, U["d"]] = 0.0
            res = simulate(sim.x, sim.P, inputs, self.config, save_every=dt)
            self._store(t0, t_to, res, 0)
            sim.x = res.final[:1].copy()
            sim.t = t_to
            return
        pts, wm, wc = sigma_points(self.z(), self.P, self.settings.alpha, self.settings.beta, self.settings.kappa)
        n = len(pts)
        x = np.repeat(sim.x, n, axis=0)
        x[:, list(FILTER_STATES)] = pts[:, :4]
        rows = np.repeat(inputs, n, axis=0)
        rows[:, :, U["d"]] = pts[:, 4:5]
        Pm = np.repeat(sim.P, n, axis=0)
        Pm[:, P["p3"]] = self.p3 * np.clip(pts[:, 5], *self.settings.s_bounds)
        res = simulate(x, Pm, rows, self.config, save_every=dt)
        z_new = np.c_[res.final[:, list(FILTER_STATES)], pts[:, 4], pts[:, 5]]
        mean = wm @ z_new
        diff = z_new - mean
        self.P = (wc[:, None] * diff).T @ diff + self._Q(dt)
        sim.timeline[0, t0:t_to, U["d"]] = self.d
        self._store(t0, t_to, res, 0)
        sim.x = res.final[:1].copy()
        sim.x[0, list(FILTER_STATES)] = mean[:4]
        self.d = float(mean[4])
        self._set_s(mean[5])
        sim.t = t_to

    def _store(self, t0, t1, res, row):
        self.sim.G_hist[0, t0 + 1:t1 + 1] = res.G[row, 1:]
        self.sim.Gcgm_hist[0, t0 + 1:t1 + 1] = res.Gcgm[row, 1:]

    def _correct(self, t, y):
        z = self.z()
        lo, hi = self.settings.cgm_range
        if (y >= hi and z[_G] >= y) or (y <= lo and z[_G] <= y):
            return  # lectura censurada en el tope del sensor y el gemelo ya está más allá: no informa
        S_ = self.P[_G, _G] + self.settings.R
        nu = y - z[_G]
        nis = nu ** 2 / S_
        self.nis.append((t, nis))
        if nis > self.settings.nis_threshold:
            self.strikes += 1
        else:
            self.strikes = 0
        if self.strikes >= self.settings.nis_strikes:
            self.reconstruct(t)
            self.strikes = 0
            return
        K = self.P[:, _G] / S_
        z = z + K * nu
        self.P = self.P - np.outer(K, K) * S_
        self.P = 0.5 * (self.P + self.P.T)
        self._set_z(z)

    def _set_z(self, z):
        lo, hi = self.settings.d_bounds
        z = z.copy()
        z[0] = max(z[0], 0.0)
        z[1] = max(z[1], 1.0)
        z[2] = max(z[2], 1.0)
        z[3] = max(z[3], 20.0)
        self.sim.x[0, list(FILTER_STATES)] = z[:4]
        self.d = float(np.clip(z[4], lo, hi))
        self._set_s(z[5])

    def _set_s(self, s):
        self.s = float(np.clip(s, *self.settings.s_bounds))
        self.sim.P[0, P["p3"]] = self.p3 * self.s

    def _level(self, y):
        """Ablación: escalar Q1, Q2 y Gcgm para que la glucosa del sensor coincida con la lectura."""
        x = self.sim.x[0]
        lo, hi = self.settings.cgm_range
        if (y >= hi and x[S["Gcgm"]] >= y) or (y <= lo and x[S["Gcgm"]] <= y):
            return
        factor = y / max(x[S["Gcgm"]], 1.0)
        for i in (S["Q1"], S["Q2"], S["Gcgm"]):
            x[i] *= factor

    def reconstruct(self, t):
        """Reinicio: reconstrucción por simulación de las últimas horas con lo registrado (d = 0).

        La acción de la insulina X sale de la reconstrucción; el nivel de glucosa (Q1, Q2, Gcgm)
        se ancla a la última lectura de CGM, para no reemplazar lo medido por lo simulado.
        """
        sim = self.sim
        start = max(0, int(t) - self.settings.reconstruction_window)
        first = [v for tc, v in self.cgm if tc >= start]
        G0 = first[0] if first else None
        x0 = initial_states(sim.P, ub=sim.timeline[0, start, U["ub"]], G0=G0)
        if start > 0:  # los estados de insulina y ejercicio no dependen de la glucosa: se conservan
            keep = [i for i in range(x0.shape[1]) if i not in FILTER_STATES]
            x0[0, keep] = self._open_loop_at(start)[keep]
        inputs = sim.timeline[:, start:int(t)].copy()
        inputs[:, :, U["d"]] = 0.0
        if inputs.shape[1] > 0:
            res = simulate(x0, sim.P, inputs, self.config, save_every=max(1, inputs.shape[1]))
            x_new = res.final[0]
        else:
            x_new = x0[0]
        sim.x[0, list(FILTER_STATES)] = x_new[list(FILTER_STATES)]
        recent = [v for tc, v in self.cgm if tc <= t and t - tc <= 20]
        if recent:  # la glucosa de la reconstrucción se ancla a la última lectura (la insulina, no)
            self._level(recent[-1])
        self.d = 0.0
        self.P = self._P0()
        self.resets.append(int(t))

    def resync(self):
        """Tras registrar tarde una comida o un bolo: los estados que no dependen de la glucosa (insulina, ejercicio)
        se recalculan con lo registrado, y la perturbación vuelve a 0 (lo que explicaba ya está en el registro)."""
        sim = self.sim
        if sim.t > 0:
            keep = [i for i in range(sim.x.shape[1]) if i not in FILTER_STATES]
            sim.x[0, keep] = self._open_loop_at(sim.t)[keep]
        self.d = 0.0

    def _open_loop_at(self, t):
        """Estados de insulina y ejercicio en el minuto ``t`` (simulación desde el inicio; d = 0)."""
        sim = self.sim
        x0 = initial_states(sim.P, ub=sim.timeline[0, 0, U["ub"]])
        inputs = sim.timeline[:, :int(t)].copy()
        inputs[:, :, U["d"]] = 0.0
        return simulate(x0, sim.P, inputs, self.config, save_every=max(1, int(t))).final[0]

    # ------------------------------------------------------------- usar
    def covariance(self):
        return None if self.settings.mode != "ukf" else self.P.copy()

    def forecast(self, minutes, tau_d=60.0):
        """Pronóstico nominal sin acciones nuevas: glucosa en sangre (+ residuo) los próximos ``minutes``."""
        sim = self.sim
        t0 = sim.t
        sim._ensure(t0 + minutes)
        inputs = sim.timeline[:, t0:t0 + minutes].copy()
        decay = np.exp(-np.arange(minutes) / tau_d) if tau_d > 0 else np.ones(minutes)
        inputs[0, :, U["d"]] = self.d * decay
        res = simulate(sim.x, sim.P, inputs, self.config, save_every=minutes)
        return res.G[0] + np.r_[inputs[0, 0, U["ran"]], inputs[0, :, U["ran"]]], res.Gcgm[0]


def observability(estimator, dt=5, steps=None, eps=None):
    """Rango y condición de la matriz de observabilidad linealizada de z = (X, Q1, Q2, Gcgm, d, s).

    Linealiza el paso de ``dt`` minutos por diferencias centrales en el estado actual y apila
    H·Φ_k para k = 0 … steps−1 (H mide Gcgm). Las columnas se escalan por la desviación inicial
    del filtro, para que la condición sea comparable entre estados con unidades distintas.
    """
    steps = N_Z if steps is None else steps
    sim = estimator.sim
    z0 = estimator.z()
    scale = np.sqrt(np.diag(estimator._P0()))
    eps = 1e-3 * scale if eps is None else eps
    n = N_Z
    pts = np.vstack([z0] + [z0 + eps[i] * np.eye(n)[i] for i in range(n)] + [z0 - eps[i] * np.eye(n)[i]
                                                                           for i in range(n)])
    x = np.repeat(sim.x, len(pts), axis=0)
    x[:, list(FILTER_STATES)] = pts[:, :4]
    sim._ensure(sim.t + dt * steps)
    rows = np.repeat(sim.timeline[:, sim.t:sim.t + dt * steps].copy(), len(pts), axis=0)
    rows[:, :, U["d"]] = pts[:, 4:5]
    Pm = np.repeat(sim.P, len(pts), axis=0)
    Pm[:, P["p3"]] = estimator.p3 * pts[:, 5]
    res = simulate(x, Pm, rows, estimator.config, save_every=dt)
    O = []
    for k in range(steps):
        gk = res.states[:, k, S["Gcgm"]]
        O.append([(gk[1 + i] - gk[1 + n + i]) / (2 * eps[i]) for i in range(n)])
    O = np.array(O) * scale[None]
    sv = np.linalg.svd(O, compute_uv=False)
    rank = int(np.sum(sv > sv[0] * 1e-8))
    return {"rank": rank, "n": n, "singular_values": sv, "condition": float(sv[0] / sv[-1]) if sv[-1] > 0 else np.inf}
