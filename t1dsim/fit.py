"""Personalización: ajustar el modelo a los datos de un paciente (Fase 6).

Se ajustan solo los parámetros que el CGM permite determinar (artículo, pág. 12):

* ``p1``: efectividad de la glucosa;
* ``p3``: sensibilidad a la insulina (junto con p2, que queda fijo);
* ``Gb``: glucosa basal del día;
* ``f`` y ``tau_m`` de cada comida (corrigen errores de registro y composición distinta).

Los parámetros de ejercicio y de insulina quedan en sus valores poblacionales (Informe, secc. 5).

Método: mínimos cuadrados (``scipy.optimize.least_squares``) sobre las lecturas **medidas**
del CGM, desde varios puntos de partida. Para que sea rápido, el jacobiano (cuánto cambia el
error al mover cada parámetro) se calcula con una sola simulación en lote: una fila por
parámetro perturbado.

Además del valor ajustado, se entrega la incertidumbre (covarianza aproximada desde el
jacobiano), que el MPC usa para muestrear escenarios y el mundo de prueba para crear el
paciente «real» (decisión C19 del plan).
"""

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import least_squares

from .integrate import simulate
from .layout import U
from .metrics import mard, rmsd
from .params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, to_matrix, update
from .steady_state import Ib_from_ub, initial_states
from .inputs import meal_ra


@dataclass(frozen=True)
class FitSettings:
    """Qué se ajusta y con qué cotas (decisión D9; basadas en los ajustes del artículo)."""

    fit_p1: bool = True
    fit_p3: bool = True
    fit_Gb: bool = True
    fit_meals: bool = True
    use_sensor_delay: bool = True    # comparar el CGM con la glucosa intersticial del modelo
    p1_bounds: tuple = (0.0, 0.05)   # 1/min; el artículo obtuvo p1 ≈ 0 en los niños
    p3_bounds: tuple = (1e-6, 1e-4)  # mL/(μU·min²)
    Gb_bounds: tuple = (30.0, 250.0)  # mg/dL
    f_bounds: tuple = (0.0, 3.0)
    tau_bounds: tuple = (10.0, 150.0)  # min
    n_starts: int = 5
    seed: int = 0
    max_nfev: int = 300
    suspicious_f: float = 2.0         # f mayor que esto sugiere una comida mal registrada
    # «Resorte» opcional sobre las comidas (ajuste por máximo a posteriori): tira f hacia meal_f_ref
    # y tau_m hacia meal_tau_ref. Sin él (None), como el artículo, cada comida queda libre y puede
    # compensar a p3 (ver documento explicativo, Fase 6).
    meal_prior_sd: tuple | None = None   # (desv. estándar de f, desv. estándar de ln tau_m)
    meal_f_ref: float = 1.0
    meal_tau_ref: float = 45.0
    sigma_cgm: float = 12.0              # mg/dL: escala del error del sensor para pesar el resorte
    fit_imputed_meals: bool = True       # False: las comidas imputadas quedan con f y tau_m de referencia (no se ajustan)
    # «Resorte» opcional sobre p3 (apagado por defecto): término log-normal ln(p3/p3_ref)/p3_prior_sd, en las
    # mismas unidades que el error del CGM. Motivación (docs/rangos_parametros.md): el factor de corrección de
    # adultos con MDI varía ~×3 entre personas (≈ 30–100 mg/dL/U), así que p3 no debería alejarse más que eso de
    # la población. p3_ref None: el p3 de los parámetros de partida. Con varios días se aplica una sola vez.
    p3_prior_sd: float | None = None
    p3_ref: float | None = None


# Transformaciones al «espacio de ajuste» (números de orden 1 para el optimizador)
_SCALE = {"p1": 0.01, "Gb": 100.0, "tau": 100.0}


def _to_theta(name, value):
    if name == "p3":
        return np.log(value / 1e-5)
    if name.startswith("f_"):
        return value
    if name.startswith("tau_"):
        return value / _SCALE["tau"]
    return value / _SCALE[name]


def _from_theta(name, theta):
    if name == "p3":
        return 1e-5 * np.exp(theta)
    if name.startswith("f_"):
        return theta
    if name.startswith("tau_"):
        return theta * _SCALE["tau"]
    return theta * _SCALE[name]


def _dvalue_dtheta(name, value):
    if name == "p3":
        return value
    if name.startswith("f_"):
        return 1.0
    if name.startswith("tau_"):
        return _SCALE["tau"]
    return _SCALE[name]


@dataclass
class FitResult:
    """Resultado de la personalización de un día."""

    day_name: str
    params: dict                 # conjunto completo con p1, p3 y Gb ajustados
    meal_f: np.ndarray
    meal_tau: np.ndarray
    names: list                  # parámetros ajustados
    values: np.ndarray
    stderr: np.ndarray
    ci_low: np.ndarray
    ci_high: np.ndarray
    corr: np.ndarray
    theta: np.ndarray            # solución en el espacio de ajuste
    cov_theta: np.ndarray        # covarianza en el espacio de ajuste
    rmsd: float
    mard: float
    n_points: int
    success: bool
    cost: float
    at_bounds: list = field(default_factory=list)
    suspicious_meals: list = field(default_factory=list)
    residuals: np.ndarray = None  # modelo − CGM en las lecturas
    G: np.ndarray = None          # glucosa en sangre del modelo, por minuto
    Gcgm: np.ndarray = None       # glucosa intersticial del modelo, por minuto
    x_end: np.ndarray = None      # estado al final del día (para encadenar con el día siguiente)

    def value(self, name):
        return float(self.values[self.names.index(name)])

    def p1_p3_correlation(self):
        if "p1" in self.names and "p3" in self.names:
            return float(self.corr[self.names.index("p1"), self.names.index("p3")])
        return float("nan")

    def summary(self):
        lines = [f"{self.day_name}: RMSD {self.rmsd:.1f} mg/dL, MARD {self.mard:.1f} %, {self.n_points} lecturas"]
        for name in ("p1", "p3", "Gb"):
            if name in self.names:
                i = self.names.index(name)
                lines.append(f"  {name} = {self.values[i]:.4g}  (IC95 {self.ci_low[i]:.3g} – {self.ci_high[i]:.3g})")
        if self.suspicious_meals:
            lines.append(f"  comidas sospechosas (f alto o en la cota): {self.suspicious_meals}")
        return "\n".join(lines)

    def sample_params(self, rng, n, names=("p1", "p3", "Gb")):
        """Muestrea ``n`` conjuntos de parámetros desde la incertidumbre del ajuste (escenarios del MPC)."""
        idx = [self.names.index(k) for k in names if k in self.names]
        if not idx:
            return [dict(self.params) for _ in range(n)]
        mean = self.theta[idx]
        cov = self.cov_theta[np.ix_(idx, idx)]
        draws = rng.multivariate_normal(mean, cov, size=n, method="svd")
        out = []
        for row in draws:
            values = {}
            for j, i in enumerate(idx):
                name = self.names[i]
                values[name] = float(np.clip(_from_theta(name, row[j]), *self._bounds_of(name)))
            out.append(update(self.params, **values))
        return out

    _bounds: dict = field(default_factory=dict, repr=False)

    def _bounds_of(self, name):
        return self._bounds.get(name, (-np.inf, np.inf))


class DayProblem:
    """El problema de ajuste de un día: arma entradas y calcula residuos para muchos candidatos a la vez."""

    def __init__(self, day, base_params, settings=FitSettings(), meal_f=None, meal_tau=None, warmup=None):
        self.day = day
        self.settings = settings
        Ib = day.Ib if day.Ib is not None else Ib_from_ub(float(np.mean(day.ub_series)), update(base_params, BW=day.weight))
        self.base = update(base_params, BW=day.weight, Ib=Ib)
        t_meal, g_meal = day.meal_arrays()
        self.t_meal, self.mg_meal = t_meal, g_meal * 1e3
        n_meals = len(t_meal)
        self.meal_f0 = np.broadcast_to(np.asarray(DEFAULT_MEAL_F if meal_f is None else meal_f, float), (n_meals,)).copy()
        self.meal_tau0 = np.broadcast_to(np.asarray(DEFAULT_MEAL_TAU if meal_tau is None else meal_tau, float),
                                         (n_meals,)).copy()

        # Parámetros a ajustar
        self.names = [k for k, on in (("p1", settings.fit_p1), ("p3", settings.fit_p3), ("Gb", settings.fit_Gb)) if on]
        # Comidas imputadas (t1dsim/imputation.py): no se usan para aprender la absorción, quedan con f y tau_m fijos
        fixed_meals = set() if settings.fit_imputed_meals else set(day.info.get("comidas_imputadas", ()))
        self.free_meals = [j for j in range(n_meals) if j not in fixed_meals]
        if settings.fit_meals:
            self.names += [f"f_{j}" for j in self.free_meals] + [f"tau_{j}" for j in self.free_meals]
        bounds = {"p1": settings.p1_bounds, "p3": settings.p3_bounds, "Gb": settings.Gb_bounds}
        for j in range(n_meals):
            bounds[f"f_{j}"] = settings.f_bounds
            bounds[f"tau_{j}"] = settings.tau_bounds
        self.bounds = {k: bounds[k] for k in self.names}
        self.lo = np.array([_to_theta(k, self.bounds[k][0]) for k in self.names])
        self.hi = np.array([_to_theta(k, self.bounds[k][1]) for k in self.names])

        # Entradas fijas (todo menos la aparición de glucosa de las comidas del día) y calentamiento
        day_inputs = day.inputs()
        day_inputs[:, U["Ra"]] = 0.0
        if warmup is not None:
            w_day, w_f, w_tau = warmup
            w_inputs = w_day.inputs(w_f, w_tau)
            self.offset = w_day.n_minutes
            tail_t, tail_g = w_day.meal_arrays()
            fixed = np.concatenate([w_inputs, day_inputs], axis=0)
            if tail_t.size:  # las comidas del día previo siguen apareciendo en el día
                fixed[self.offset:, U["Ra"]] += meal_ra(day.n_minutes, tail_t, tail_g * 1e3,
                                                        np.broadcast_to(w_f, tail_t.shape),
                                                        np.broadcast_to(w_tau, tail_t.shape), start=self.offset)
            self.ub0 = float(w_day.ub_series[0])
            self.G0 = w_day.G0
        else:
            self.offset = 0
            fixed = day_inputs
            self.ub0 = float(day.ub_series[0])
            self.G0 = day.G0
        self.fixed_inputs = fixed
        self.obs_idx = self.offset + np.asarray(day.cgm_t, dtype=int)
        self.p3_ref = float(settings.p3_ref if settings.p3_ref is not None else self.base["p3"])
        self.p3_prior_weight = 1.0   # fit_days lo reparte entre los días (p3 es común)
        self.cgm = np.asarray(day.cgm, dtype=float)

    # ---------------------------------------------------------------- conversión
    def theta0(self):
        return np.array([_to_theta(k, self._value0(k)) for k in self.names])

    def _value0(self, name):
        if name.startswith("f_"):
            return self.meal_f0[int(name[2:])]
        if name.startswith("tau_"):
            return self.meal_tau0[int(name[4:])]
        return float(np.clip(self.base[name], *self.bounds[name]))

    def unpack(self, theta):
        """θ → (parámetros, f por comida, tau por comida)."""
        values = {k: _from_theta(k, t) for k, t in zip(self.names, theta)}
        params = update(self.base, **{k: v for k, v in values.items() if k in ("p1", "p3", "Gb")})
        f = np.array([values.get(f"f_{j}", self.meal_f0[j]) for j in range(len(self.t_meal))])
        tau = np.array([values.get(f"tau_{j}", self.meal_tau0[j]) for j in range(len(self.t_meal))])
        return params, f, tau

    # ---------------------------------------------------------------- simulación
    def simulate_batch(self, thetas):
        thetas = np.atleast_2d(thetas)
        unpacked = [self.unpack(t) for t in thetas]
        Pm = to_matrix([u[0] for u in unpacked])
        inputs = np.repeat(self.fixed_inputs[None], len(thetas), axis=0)
        n_day = self.day.n_minutes
        if len(self.t_meal):
            for i, (_, f, tau) in enumerate(unpacked):
                inputs[i, self.offset:, U["Ra"]] += meal_ra(n_day, self.t_meal, self.mg_meal, f, tau)
        x0 = initial_states(Pm, ub=self.ub0, G0=self.G0)
        return simulate(x0, Pm, inputs, save_every=inputs.shape[1])

    def residuals_batch(self, thetas):
        thetas = np.atleast_2d(thetas)
        res = self.simulate_batch(thetas)
        trace = res.Gcgm if self.settings.use_sensor_delay else res.G
        data = trace[:, self.obs_idx] - self.cgm[None, :]
        prior = self.prior_residuals(thetas)
        return data if prior is None else np.hstack([data, prior])

    def prior_residuals(self, thetas):
        """Términos del resorte sobre las comidas, en las mismas unidades que el error del CGM."""
        s = self.settings
        parts = []
        if s.p3_prior_sd is not None and "p3" in self.names:
            log_p3 = thetas[:, [self.names.index("p3")]] + np.log(1e-5)
            parts.append(self.p3_prior_weight * s.sigma_cgm * (log_p3 - np.log(self.p3_ref)) / s.p3_prior_sd)
        sd = s.meal_prior_sd
        if sd is not None and s.fit_meals and len(self.free_meals) > 0:
            cols_f = [self.names.index(f"f_{j}") for j in self.free_meals]
            cols_t = [self.names.index(f"tau_{j}") for j in self.free_meals]
            f = thetas[:, cols_f]
            log_tau = np.log(thetas[:, cols_t] * _SCALE["tau"])
            parts.append(s.sigma_cgm * np.hstack([(f - s.meal_f_ref) / sd[0], (log_tau - np.log(s.meal_tau_ref)) / sd[1]]))
        return np.hstack(parts) if parts else None

    def residuals(self, theta):
        return self.residuals_batch(theta[None])[0]

    def jacobian(self, theta):
        """Diferencias finitas hacia adelante (o atrás en la cota), todas en una simulación en lote."""
        k = len(theta)
        steps = 1e-6 * np.maximum(1.0, np.abs(theta))
        sign = np.where(theta + steps > self.hi, -1.0, 1.0)
        thetas = np.repeat(theta[None], k + 1, axis=0)
        thetas[1:] += np.diag(sign * steps)
        r = self.residuals_batch(thetas)
        return ((r[1:] - r[0]) / (sign * steps)[:, None]).T


def fit_day(day, base_params, settings=FitSettings(), meal_f=None, meal_tau=None, warmup=None):
    """Personaliza el modelo con un día de datos.

    Parámetros
    ----------
    day : DayData
    base_params : dict
        Punto de partida (p. ej. el paciente estándar o los parámetros vigentes). Lo que no se
        ajusta queda con estos valores.
    meal_f, meal_tau : opcional
        Valores iniciales (o fijos, si ``settings.fit_meals`` es False) de cada comida.
    warmup : (DayData, f, tau), opcional
        Día previo que se simula antes (calentamiento) en vez de partir del equilibrio.
    """
    problem = DayProblem(day, base_params, settings, meal_f, meal_tau, warmup)
    rng = np.random.default_rng(settings.seed)
    starts = [np.clip(problem.theta0(), problem.lo, problem.hi)]
    for _ in range(max(0, settings.n_starts - 1)):
        starts.append(_random_start(problem, rng))

    best = None
    for theta0 in starts:
        if not problem.names:
            break
        sol = least_squares(problem.residuals, theta0, jac=problem.jacobian, bounds=(problem.lo, problem.hi),
                            method="trf", max_nfev=settings.max_nfev)
        if best is None or sol.cost < best.cost:
            best = sol
    theta = best.x if best is not None else np.zeros(0)
    return _make_result(problem, theta, best)


def _lag1_autocorr(resid):
    """Autocorrelación de los residuos entre lecturas seguidas, en [0, 0.95] (0 si no se puede calcular)."""
    resid = np.asarray(resid, dtype=float)
    if resid.size < 4 or np.std(resid[:-1]) == 0 or np.std(resid[1:]) == 0:
        return 0.0
    rho = np.corrcoef(resid[:-1], resid[1:])[0, 1]
    return float(np.clip(rho, 0.0, 0.95)) if np.isfinite(rho) else 0.0


def _random_start(problem, rng):
    theta = []
    for name in problem.names:
        if name == "p1":
            v = rng.uniform(0.0, 0.03)
        elif name == "p3":
            v = float(np.exp(rng.uniform(np.log(5e-6), np.log(6e-5))))
        elif name == "Gb":
            v = rng.uniform(80.0, 180.0)
        elif name.startswith("f_"):
            v = rng.uniform(0.4, 1.5)
        else:
            v = rng.uniform(20.0, 90.0)
        theta.append(_to_theta(name, v))
    return np.clip(np.array(theta), problem.lo, problem.hi)


def _make_result(problem, theta, sol):
    params, f, tau = problem.unpack(theta)
    sim = problem.simulate_batch(theta[None])
    trace = sim.Gcgm if problem.settings.use_sensor_delay else sim.G
    resid = trace[0, problem.obs_idx] - problem.cgm
    names = list(problem.names)
    k, n = len(names), len(resid)

    if k:
        J = problem.jacobian(theta)  # incluye las filas del resorte si está activo
        s2 = float(np.sum(resid ** 2) / max(1, n - k))
        rho = _lag1_autocorr(resid)
        inflation = (1 + rho) / (1 - rho)  # residuos autocorrelacionados => menos información efectiva
        cov_theta = s2 * inflation * np.linalg.pinv(J.T @ J)
        se_theta = np.sqrt(np.clip(np.diag(cov_theta), 0.0, None))
    else:
        cov_theta, se_theta = np.zeros((0, 0)), np.zeros(0)

    values = np.array([_from_theta(nm, t) for nm, t in zip(names, theta)])
    stderr = np.array([se * abs(_dvalue_dtheta(nm, v)) for nm, se, v in zip(names, se_theta, values)])
    lo = np.array([_from_theta(nm, t - 1.96 * se) for nm, t, se in zip(names, theta, se_theta)])
    hi = np.array([_from_theta(nm, t + 1.96 * se) for nm, t, se in zip(names, theta, se_theta)])
    bounds = problem.bounds
    lo = np.array([max(l, bounds[nm][0]) for nm, l in zip(names, lo)])
    hi = np.array([min(h, bounds[nm][1]) for nm, h in zip(names, hi)])
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = cov_theta / np.outer(se_theta, se_theta) if k else np.zeros((0, 0))

    tol = 1e-6
    at_bounds = [nm for nm, t, l, h in zip(names, theta, problem.lo, problem.hi)
                 if (t - l) < tol * max(1, abs(l)) or (h - t) < tol * max(1, abs(h))]
    suspicious = [j for j in range(len(f)) if f[j] > problem.settings.suspicious_f or f"f_{j}" in at_bounds]

    off = problem.offset
    result = FitResult(day_name=problem.day.name, params=params, meal_f=f, meal_tau=tau, names=names, values=values,
                       stderr=stderr, ci_low=lo, ci_high=hi, corr=corr, theta=theta, cov_theta=cov_theta,
                       rmsd=rmsd(trace[0, problem.obs_idx], problem.cgm), mard=mard(trace[0, problem.obs_idx], problem.cgm),
                       n_points=n, success=bool(sol.success) if sol is not None else True,
                       cost=float(sol.cost) if sol is not None else float(0.5 * np.sum(resid ** 2)),
                       at_bounds=at_bounds, suspicious_meals=suspicious, residuals=resid,
                       G=sim.G[0, off:], Gcgm=sim.Gcgm[0, off:], x_end=sim.final[0].copy())
    result._bounds = dict(bounds)
    return result


@dataclass
class MultiDayFit:
    """Ajuste de varios días: p1 y p3 compartidos; Gb y comidas, propios o compartidos (ver :func:`fit_days`)."""

    days: list                # FitResult por día
    shared_names: list        # "p1", "p3" y, si se comparten, "Gb", "f" y "tau"
    shared_values: np.ndarray
    shared_ci_low: np.ndarray
    shared_ci_high: np.ndarray
    rmsd: float
    mard: float

    @property
    def params(self):
        """Parámetros del último día (los vigentes para predecir el siguiente)."""
        return self.days[-1].params

    def shared(self, name, default=None):
        """Valor de un parámetro compartido (p. ej. ``"f"`` o ``"tau"`` con comidas comunes)."""
        return float(self.shared_values[self.shared_names.index(name)]) if name in self.shared_names else default


def _global_key(name, day_index, share_meals, share_Gb):
    """Nombre del parámetro en el vector común a todos los días."""
    if name in ("p1", "p3") or (share_Gb and name == "Gb"):
        return name
    if share_meals and name.startswith(("f_", "tau_")):
        return name.split("_")[0]
    return f"{name}@{day_index}"


def fit_days(days, base_params, settings=FitSettings(), warmup=None, share_meals=False, share_Gb=False):
    """Personaliza con varios días a la vez: p1 y p3 compartidos; Gb y comidas, propios de cada día.

    Con un solo día de CGM, p3 y la absorción de cada comida se compensan entre sí (una subida
    mayor se explica con más carbohidratos absorbidos o con menos sensibilidad). Varios días
    con p1 y p3 comunes determinan mejor la sensibilidad (ver documento explicativo).

    Para **predecir** conviene ajustar igual que se predice (decisión D11): lo que no se
    conocerá del día siguiente no debe quedar libre en el ajuste.

    * ``share_meals``: un solo f y un solo tau_m para todas las comidas de la ventana (los que
      se usarán para las comidas del día predicho). Con esta opción conviene no usar el resorte
      sobre las comidas (``meal_prior_sd = None``): f y tau_m ya quedan bien determinados.
    * ``share_Gb``: un solo Gb para toda la ventana.

    Así p1, p3 y Gb absorben el comportamiento promedio de las comidas en vez de que cada comida
    se ajuste a su día (lo que deja p1 ≈ 0 y una predicción peor que una línea plana).

    Ojo: con registros de comidas imprecisos, f y p3 se achican (atenuación). Esos valores sirven
    para pronosticar, no para dosificar: para decidir dosis, p3 debe salir del ajuste con
    comidas libres (ver documento explicativo, Hallazgo 4).
    """
    if len(days) == 1 and not (share_meals or share_Gb):
        single = fit_day(days[0], base_params, settings, warmup=warmup)
        idx = [single.names.index(k) for k in ("p1", "p3") if k in single.names]
        return MultiDayFit(days=[single], shared_names=[single.names[i] for i in idx],
                           shared_values=single.values[idx], shared_ci_low=single.ci_low[idx],
                           shared_ci_high=single.ci_high[idx], rmsd=single.rmsd, mard=single.mard)

    problems = [DayProblem(day, base_params, settings, warmup=warmup if i == 0 else None)
                for i, day in enumerate(days)]
    for prob in problems:  # p3 es común a todos los días: su resorte cuenta una sola vez
        prob.p3_prior_weight = 1.0 / np.sqrt(len(problems))
    keys, local_name, bounds, layout = [], {}, {}, []
    for i, prob in enumerate(problems):
        cols = []
        for name in prob.names:
            key = _global_key(name, i, share_meals, share_Gb)
            if key not in keys:
                keys.append(key)
                local_name[key] = name  # para convertir θ a unidades (f_0 → f, etc.)
                bounds[key] = prob.bounds[name]
            cols.append(keys.index(key))
        layout.append(np.array(cols, dtype=int))
    shared = [k for k in keys if "@" not in k]
    n = len(keys)
    lo, hi, theta0 = np.empty(n), np.empty(n), np.empty(n)
    for prob, cols in zip(problems, layout):
        lo[cols], hi[cols], theta0[cols] = prob.lo, prob.hi, prob.theta0()
    theta0 = np.clip(theta0, lo, hi)

    def residuals(theta):
        return np.concatenate([prob.residuals(theta[cols]) for prob, cols in zip(problems, layout)])

    def jacobian(theta):
        """Diferencias finitas por parámetro común: un parámetro compartido se perturba una vez por día."""
        rows = []
        for prob, cols in zip(problems, layout):
            used = np.unique(cols)
            steps = 1e-6 * np.maximum(1.0, np.abs(theta[used]))
            sign = np.where(theta[used] + steps > hi[used], -1.0, 1.0)
            thetas = np.repeat(theta[None], len(used) + 1, axis=0)
            thetas[np.arange(1, len(used) + 1), used] += sign * steps
            r = prob.residuals_batch(thetas[:, cols])
            Jd = np.zeros((r.shape[1], n))
            Jd[:, used] = ((r[1:] - r[0]) / (sign * steps)[:, None]).T
            rows.append(Jd)
        return np.vstack(rows)

    rng = np.random.default_rng(settings.seed)
    starts = [theta0]
    for _ in range(max(0, settings.n_starts - 1)):
        cand = theta0.copy()
        for prob, cols in zip(problems, layout):
            cand[cols] = _random_start(prob, rng)
        starts.append(np.clip(cand, lo, hi))
    best = None
    for th in starts:
        sol = least_squares(residuals, th, jac=jacobian, bounds=(lo, hi), method="trf", max_nfev=settings.max_nfev)
        if best is None or sol.cost < best.cost:
            best = sol
    theta = best.x

    # Incertidumbre con todos los días juntos
    J = jacobian(theta)
    resid_data = np.concatenate([_make_result(prob, theta[cols], best).residuals for prob, cols in zip(problems, layout)])
    s2 = float(np.sum(resid_data ** 2) / max(1, resid_data.size - n))
    rho = _lag1_autocorr(resid_data)
    cov = s2 * (1 + rho) / (1 - rho) * np.linalg.pinv(J.T @ J)
    se_all = np.sqrt(np.clip(np.diag(cov), 0.0, None))
    results = []
    for prob, cols in zip(problems, layout):
        res = _make_result(prob, theta[cols], best)
        res.cov_theta = cov[np.ix_(cols, cols)]
        se = se_all[cols]
        res.stderr = np.array([s * abs(_dvalue_dtheta(nm, v)) for nm, s, v in zip(res.names, se, res.values)])
        res.ci_low = np.array([max(_from_theta(nm, t - 1.96 * s), prob.bounds[nm][0])
                               for nm, t, s in zip(res.names, theta[cols], se)])
        res.ci_high = np.array([min(_from_theta(nm, t + 1.96 * s), prob.bounds[nm][1])
                                for nm, t, s in zip(res.names, theta[cols], se)])
        results.append(res)

    def shared_stat(offset):
        out = []
        for k in shared:
            j = keys.index(k)
            value = _from_theta(local_name[k], theta[j] + offset * se_all[j])
            out.append(min(max(value, bounds[k][0]), bounds[k][1]))
        return np.array(out)

    all_model = np.concatenate([r.residuals + p.cgm for r, p in zip(results, problems)])
    all_obs = np.concatenate([p.cgm for p in problems])
    return MultiDayFit(days=results, shared_names=shared, shared_values=shared_stat(0.0),
                       shared_ci_low=shared_stat(-1.96), shared_ci_high=shared_stat(1.96),
                       rmsd=rmsd(all_model, all_obs), mard=mard(all_model, all_obs))


# Configuraciones con nombre (decisión D9, ver documento explicativo, Fase 6)
PAPER_SETTINGS = FitSettings(use_sensor_delay=False)            # como el artículo: 1 día, comidas libres
RECOMMENDED_SETTINGS = FitSettings(meal_prior_sd=(0.3, 0.4))    # con resorte sobre las comidas
RECOMMENDED_WINDOW_DAYS = 3                                     # días que se ajustan juntos (p1, p3 comunes)
# Para pronosticar (decisión D11): ventana de 14 días con comidas y Gb comunes, sin resorte
# (fit_days(..., share_meals=True, share_Gb=True)). Ver resultados/gemelo_datos_reales/resultados_plataforma.md. Para dosificar,
# p3 sale de RECOMMENDED_SETTINGS (con comidas libres), no de aquí.
PREDICTION_SETTINGS = FitSettings()
PREDICTION_WINDOW_DAYS = 14


def meal_prior(fits, exclude_suspicious=True):
    """Valores de referencia (mediana) de f y tau_m a partir de comidas ya ajustadas (modo predicción)."""
    f_all, tau_all = [], []
    for fit in fits:
        for j, (f, tau) in enumerate(zip(fit.meal_f, fit.meal_tau)):
            if exclude_suspicious and j in fit.suspicious_meals:
                continue
            f_all.append(f)
            tau_all.append(tau)
    if not f_all:
        return DEFAULT_MEAL_F, DEFAULT_MEAL_TAU
    return float(np.median(f_all)), float(np.median(tau_all))
