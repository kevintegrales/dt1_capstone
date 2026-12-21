"""Corredor común de experimentos de lazo cerrado (fase 1 del plan para la presentación final).

Un solo lugar para simular **cualquier estrategia** (``mpc/presets.py``) en **cualquier mundo** con las mismas
reglas de juego, en lugar de un script con etapas propias por experimento:

* **Mismos días para todas las estrategias**: el día sale de la semilla, y la semilla del paciente y del día. Las
  comparaciones son pareadas.
* **Días de ajuste y días de evaluación** separados (``TUNE`` y ``EVAL``): se elige en unos y se confirma en otros.
* **Reanudable**: cada día simulado es una fila de ``resultados/<experimento>/runs.csv``; al volver a correr
  solo se simula lo que falta. Sirve para alargar una corrida o para partirla entre la nube y un computador local.
* **Siempre contra la mejor calculadora** (:func:`best_calculator`): la calculadora con más tiempo en rango entre
  las que cumplen las metas de hipoglicemia, en los mismos días.

Mundos (:data:`WORLDS`):

* ``deichmann``: los pacientes de :func:`mpc.virtual_patients.cohort` con los efectos ocultos del mundo de prueba,
  5 tipos de día. Usa las mismas semillas que ``scripts/control_mpc/mpc_experiments.py``: un mismo día da el mismo resultado.
* ``uva``: personas del simulador UVA/Padova (simglucose), sin ejercicio, con el gemelo ajustado a 28 días de
  historial. Usa las semillas de ``scripts/control_mpc/uva_gemelo.py``.
* ``mgipsim``: personas del Hovorka extendido de py-mgipsim, **con** ejercicio (por FC), con el gemelo ajustado a
  28 días de historial como en ``uva``. Las 20 del original y, si se pide, una cohorte sorteada alrededor de ellas.

Los mundos de otros modelos comparten :class:`ExternalWorld`: para agregar otro simulador basta su mundo «real»
(``mpc/<modelo>.py``), sus personas (``mpc/practice.py``) y una subclase aquí (``docs/simuladores_externos.md``).

Una :class:`Variant` es una estrategia con nombre más cambios puntuales: al MPC (``cfg``), al escudo (``safety``),
a la calculadora (``calc``) o al mundo (``world``: por ejemplo otro sensor). Así un barrido es una lista de variantes.
"""

import csv
import hashlib
import json
import multiprocessing
import os
import pickle
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np

from t1dsim.sensor import SensorModel
from t1dsim.test_world import TEST_SENSOR

from .calibration import calibrate_calculator
from .closed_loop import (BEDTIME_TOD, DAY_START_TOD, SESSION_TYPES, deviate_session, irregular_meals, make_day_plan,
                          run_day)
from .config import MPCConfig, SafetyConfig
from .presets import CALCULATORS, get_preset
from .strategies import CalculatorStrategy, MPCStrategy

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "resultados"
CALIB = OUT / "calibraciones"           # calculadoras ya calibradas, por mundo
LOCAL = ROOT / "datos_locales"          # caché local (git la ignora)

TUNE, EVAL = "ajuste", "evaluacion"
REAL_RESCUES = 2.0                      # tope de rescates al día con que se calibra la calculadora inteligente (M32)

# Metas clínicas (consenso CGM) y carga realista (literatura + 1; decisión M32)
GOALS = {"tbr70": 4.0, "tbr54": 1.0}
LOAD = {"rescates": 2.0, "inyecciones": 6.0, "colaciones": 3.0}

KEYS = ("mundo", "variante", "paciente", "seed")
FIELDS = ["mundo", "variante", "paciente", "grupo", "sesion", "dia", "semillas", "seed", "tir", "tbr70", "tbr54",
          "tar180", "tar250", "cv", "insulina", "carbs", "inyecciones", "ingestas", "rescates", "decisiones",
          "certificadas", "seg_mediana", "seg_max", "rescates_noche",
          "alarmas_noche", "dosis_dormir", "colacion_dormir", "tbr70_noche", "gmin_noche",
          "tir_ej", "tbr70_ej", "tbr54_ej", "gmin_ej", "rescates_ej", "carbs_ej", "tar180_ej",
          "tbr54_noche", "tar180_noche", "evento54_noche", "despertares_espontaneos"]   # *_ej: ventana del ejercicio   # rescates_noche: CSV nuevos (fase 3, noche)
TEXT = ("mundo", "variante", "paciente", "grupo", "sesion", "semillas")


# ---------------------------------------------------------------------------- variantes
@dataclass(frozen=True)
class Variant:
    """Una estrategia a simular: un preset con nombre más cambios puntuales."""

    name: str                                   # nombre con que queda en los resultados
    preset: str                                 # estrategia de mpc/presets.py
    cfg: tuple = ()                             # cambios a MPCConfig: ((campo, valor), ...)
    safety: tuple = ()                          # cambios a SafetyConfig
    calc: tuple = ()                            # cambios a CalculatorSettings (la calculadora o la política base)
    world: tuple = ()                           # cambios al mundo: ("sensor", ((campo, valor), ...)), ("tau_s", min)
    rescue_max: float | None = REAL_RESCUES     # tope de rescates al calibrar la calculadora inteligente

    @property
    def kind(self):
        return get_preset(self.preset).kind


def variant(name, preset=None, cfg=None, safety=None, calc=None, world=None, **kw):
    """Atajo: ``variant("MPC mejor")`` o ``variant("horizonte 3 h", "MPC mejor", cfg={"horizon_meal": 180})``."""
    def tup(d):
        return tuple(sorted((k, tup(v) if isinstance(v, dict) else v) for k, v in (d or {}).items()))
    return Variant(name, preset or name, tup(cfg), tup(safety), tup(calc), tup(world), **kw)


def resolve(v):
    """(tipo, MPCConfig o None, SafetyConfig, cambios a la calculadora, de dónde sale el ICR y el CF)."""
    p = get_preset(v.preset)
    safety = replace(p.safety, **dict(v.safety))
    calc_over = {**p.calc_over, **dict(v.calc)}
    over = {**p.cfg, **dict(v.cfg)}
    if isinstance(over.get("scenarios"), tuple):   # cambios a ScenarioSettings: ((campo, valor), ...)
        over["scenarios"] = replace(MPCConfig().scenarios, **dict(over["scenarios"]))
    cfg = replace(MPCConfig(), **over) if p.kind == "mpc" else None
    return p.kind, cfg, safety, calc_over, ("calibrada" if p.kind == "mpc" else p.calc_source)


def patient_calc(calc, calc_over, weight):
    """La calculadora con los cambios de la variante. ``rescue_g_per_kg``: rescate según el peso (múltiplos de 5 g)."""
    over = dict(calc_over)
    per_kg = over.pop("rescue_g_per_kg", None)
    if per_kg:
        over["rescue_grams"] = float(max(5.0, 5.0 * round(per_kg * weight / 5.0)))
    return replace(calc, **over)


def sensor_of(v, default=TEST_SENSOR):
    over = dict(v.world).get("sensor")
    return replace(default, **dict(over)) if over else default


def _digest(*parts):
    return hashlib.sha1(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:10]


def _default_safety(s):
    return {k: v for k, v in asdict(s).items() if v != getattr(SafetyConfig(), k)}


# ---------------------------------------------------------------------------- mundo de Deichmann
class DeichmannWorld:
    """Pacientes del modelo de Deichmann con los efectos ocultos del mundo de prueba (t1dsim/test_world.py)."""

    name = "deichmann"
    bases = {TUNE: 300_000, EVAL: 500_000}       # las de scripts/control_mpc/mpc_experiments.py
    sessions = SESSION_TYPES
    legacy = True                                # reutiliza las calibraciones de scripts/control_mpc/mpc_experiments.py

    def __init__(self):
        from .virtual_patients import cohort
        self.patients = cohort()
        self.calib_path = CALIB / "calibracion_deichmann.json"
        self._calib = None
        self._slots = {}

    def subjects(self):
        return list(range(len(self.patients)))

    def label(self, k):
        return self.patients[k].name, "deichmann"

    def days(self, k, n_days, seeds, sessions=None):
        """[(sesión, día, semilla)]: ``n_days`` días por tipo de sesión."""
        out = []
        for day in range(n_days):
            for j, s in enumerate(self.sessions):
                if sessions is None or s in sessions:
                    out.append((s, day, self.bases[seeds] + 10_000 * (k + 1) + 100 * j + day))
        return out

    # --- calculadoras: se calibran una vez por paciente y quedan en el repositorio (son deterministas)
    @property
    def calib(self):
        if self._calib is None:
            self._calib = json.loads(self.calib_path.read_text(encoding="utf-8")) if self.calib_path.exists() else {}
            legacy = ROOT / "resultados" / "diseno_mpc" / "calibracion.json"   # las de scripts/control_mpc/mpc_experiments.py
            if self.legacy and legacy.exists():
                old = json.loads(legacy.read_text(encoding="utf-8"))
                for k in self.subjects():
                    for key, new in ((f"nominal|libre|{k}", self._key(k, "calibrada", {}, SafetyConfig(), None)),
                                     (f"nominal|stock|{k}", self._key(k, "calibrada_stock", {}, _M29, None)),
                                     (f"smart3|{k}", self._key(k, "inteligente", _SMART3, _REAL, REAL_RESCUES))):
                        if key in old:
                            self._calib.setdefault(new, old[key])
        return self._calib

    def _key(self, k, source, calc_over, safety, rescue_max, sensor=None):
        if source == "calibrada":
            return f"{k}|calibrada"
        if source == "calibrada_stock":   # la regla del rescate no entra en la calibración (como en M29–M30)
            return f"{k}|calibrada_stock|{_digest(_default_safety(safety))}"
        return f"{k}|inteligente|{_digest(calc_over, _default_safety(safety), rescue_max, sensor and asdict(sensor))}"

    def calc_key(self, k, v):
        _, _, safety, calc_over, source = resolve(v)
        if source.startswith("reglas"):
            return None
        sensor = sensor_of(v) if dict(v.world).get("sensor") else None
        return self._key(k, source, calc_over, safety, v.rescue_max, sensor)

    def calibrate(self, k, v):
        """ICR y CF de la calculadora de la variante ``v`` para el paciente ``k`` (en el gemelo, días de calibración)."""
        _, _, safety, calc_over, source = resolve(v)
        p = self.patients[k]
        if source == "calibrada":
            calc, _ = calibrate_calculator(p, safety=SafetyConfig())
        elif source == "calibrada_stock":
            calc, _ = calibrate_calculator(p, safety=safety)
        else:   # inteligente: con su regla de rescate, su stock, el sensor ruidoso y el tope de rescates
            p = p.with_calc(patient_calc(p.calc, calc_over, p.weight))
            calc, _ = calibrate_calculator(p, safety=safety, sensor=sensor_of(v), rescue_max=v.rescue_max)
        return {"icr": calc.icr, "cf": calc.cf}

    def has_calc(self, k, v):
        key = self.calc_key(k, v)
        return key is None or key in self.calib

    def store_calc(self, key, value):
        self.calib[key] = value
        self.save_calib()

    def save_calib(self):
        self.calib_path.parent.mkdir(parents=True, exist_ok=True)
        self.calib_path.write_text(json.dumps(self.calib, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")

    def strategy(self, k, v):
        from .config import CalculatorSettings
        from .practice import rules_calculator
        kind, cfg, safety, calc_over, source = resolve(v)
        p = self.patients[k]
        anchor = dict(v.world).get("anchor")
        if source.startswith("reglas"):
            base = rules_calculator(2.0 * p.basal_u_per_day, 500.0, float(source.split("_")[1]))
        elif source == "habitual":
            base = self.habitual(k)
        else:
            base = CalculatorSettings(**self.calib[self.calc_key(k, v)])
        if anchor and source in ("calibrada", "calibrada_stock", "inteligente"):
            base = anchored(base, self.habitual(k), anchor)   # anclada a la receta titulada, como en los otros mundos
        p = p.with_calc(patient_calc(base, calc_over, p.weight))
        if kind == "calc":
            return p, CalculatorStrategy(p, safety=safety)
        slots = self.meal_slots(k, dict(v.world).get("meals")) if cfg.anticipate_meals else ()
        cap_calc = (patient_calc(self.habitual(k), calc_over, p.weight)
                    if cfg.dose_cap_factor is not None and anchor else None)
        return p, MPCStrategy(p, cfg=cfg, safety=safety, anaerobic=_anaerobic_library(1000 + k), meal_slots=slots,
                              cap_calc=cap_calc)

    def habitual(self, k):
        """Receta titulada del paciente ``k`` (solo la cohorte amplia la tiene)."""
        raise ValueError("la calculadora habitual (titulada) solo existe en la cohorte amplia y en los mundos de otros "
                         "modelos (uva, mgipsim)")

    def meal_slots(self, k, meals=None, history_days=28):
        """Patrón de comidas del paciente, aprendido de un historial de 28 días generado como los días de prueba."""
        from .meal_pattern import learn_meal_pattern
        key = (k, meals)
        if key not in self._slots:
            p, days = self.patients[k], []
            for i in range(history_days):
                plan = make_day_plan(np.random.default_rng([7000 + k, i, 2]), p, "none")
                if meals:
                    plan = irregular_meals(plan, np.random.default_rng([7000 + k, i, 3]), **dict(meals))
                days.append([(plan.tod0 + m.t, m.grams_announced) for m in plan.meals])
            self._slots[key] = learn_meal_pattern(days)
        return self._slots[key]

    def run(self, k, v, session, seed):
        from .virtual_patients import real_patient
        from t1dsim.params import update
        p, strat = self.strategy(k, v)
        real = real_patient(p, np.random.default_rng([seed, 1]))
        tau_s = dict(v.world).get("tau_s")
        if tau_s is not None:
            real = update(real, tau_s=float(tau_s))
        plan = make_day_plan(np.random.default_rng([seed, 2]), p, session, seed=seed)
        meals = dict(v.world).get("meals")
        if meals:   # comidas corridas u omitidas (sorteo aparte: el resto del día no cambia)
            plan = irregular_meals(plan, np.random.default_rng([seed, 3]), **dict(meals))
        plan = deviate_session(plan, dict(v.world).get("deviation"), np.random.default_rng([seed, 4]))
        plan = personal_plan(plan, dict(v.world), seed)
        return run_day(p, real, strat, plan, sensor=sensor_of(v), quiet_night=bool(dict(v.world).get("quiet_night")),
                       session_lead=dict(v.world).get("session_lead"), session_info=dict(v.world).get("session_info"),
                       night_alarms=dict(v.world).get("night_alarms", True),
                       spontaneous_wake=bool(dict(v.world).get("spontaneous_wake")))


def personal_plan(plan, w, seed):
    """Personalización del día (T12): otra hora de dormir (``bedtime_tod``) o una cuarta comida (``meals4``)."""
    from .closed_loop import add_afternoon_meal, shift_bedtime
    if w.get("meals4"):
        plan = add_afternoon_meal(plan, np.random.default_rng([seed, 5]))
    if w.get("bedtime_tod") is not None:
        plan = shift_bedtime(plan, float(w["bedtime_tod"]))
    return plan


def anchored(calc, ref, bounds):
    """``calc`` con su ICR y su CF recortados a ``bounds`` × los de ``ref`` (la terapia titulada de la persona).

    Corrige el gemelo mal especificado de mGIPsim (docs/compatibilidad_mpc_mgipsim.md): la calculadora calibrada en
    el gemelo no puede alejarse de lo que ya se probó en la persona."""
    lo, hi = bounds
    return replace(calc, icr=round(float(np.clip(calc.icr, lo * ref.icr, hi * ref.icr)), 2),
                   cf=round(float(np.clip(calc.cf, lo * ref.cf, hi * ref.cf)), 2))


def _anaerobic_library(seed):
    """Biblioteca (A, T) «ajustada» a sesiones previas (como en scripts/control_mpc/mpc_experiments.py)."""
    from t1dsim.anaerobic import AnaerobicFit, AnaerobicLibrary
    rng = np.random.default_rng(seed)
    lib = AnaerobicLibrary()
    for _ in range(10):
        lib.add("intervals", AnaerobicFit(float(rng.uniform(20, 60)), float(rng.uniform(30, 120)), 0, 0, 0))
        lib.add("strength", AnaerobicFit(float(rng.uniform(10, 40)), float(rng.uniform(30, 120)), 0, 0, 0))
    return lib


_M29 = SafetyConfig(stock=True, max_injections_stock=8, max_snacks_per_day=4)
_REAL = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=3, snacks_exclude_rescues=True)
_SMART3 = {"rescue_smart": True, "rescue_confirm": 3, "rescue_skip_rising": True}


# ---------------------------------------------------------------------------- cohorte de pacientes virtuales
PROFILES = {   # perfil de ejercicio: probabilidad de cada tipo de día
    "sedentario": {"none": 1.0},
    "moderado": {"none": 0.5, "aerobic_low": 0.25, "aerobic_high": 0.1, "intervals": 0.05, "strength": 0.1},
    "activo": {"none": 0.15, "aerobic_low": 0.25, "aerobic_high": 0.25, "intervals": 0.15, "strength": 0.2},
}


class CohortWorld(DeichmannWorld):
    """Cohorte grande: pacientes sorteados alrededor de los seis de siempre, en tres perfiles de ejercicio.

    El paciente ``i`` parte del paciente base ``i % 6`` y cambia su sensibilidad (p1, p3), peso, basal, glucosa
    basal y carbohidratos diarios; su perfil es el ``i % 3``. El mundo «real» de cada día se sortea igual que en
    :class:`DeichmannWorld` (efectos ocultos, otro sensor). Las calculadoras se calibran por paciente.
    """

    name = "cohorte"
    bases = {TUNE: 30_000_000, EVAL: 50_000_000}
    legacy = False

    def __init__(self, n=300, calib_file=None, poblacion="original"):
        from .virtual_patients import sampled_patient
        super().__init__()
        self.poblacion = poblacion
        if poblacion == "amplia":   # pruebas finales: mpc/poblacion.py (edades, pesos y dietas variadas)
            from .poblacion import cohort_patient, covariables
            self.bases = AMPLIA_BASES
            self.patients = [cohort_patient(i) for i in range(n)]
            self.profiles = [covariables(i).perfil for i in range(n)]
            self.ages = [covariables(i).grupo for i in range(n)]
            self.calib_path = OUT / calib_file if calib_file else CALIB / "calibracion_cohorte_amplia.json"
            return
        base = self.patients
        self.profiles = [list(PROFILES)[(i // len(base)) % 3] for i in range(n)]   # cada base, en los tres perfiles
        self.patients = [sampled_patient(base[i % len(base)], i) for i in range(n)]
        self.calib_path = CALIB / "calibracion_cohorte.json"
        if calib_file:   # archivo propio (p. ej. un tramo de pacientes de las pruebas finales); parte de las ya hechas
            self.shared_calib, self.calib_path = self.calib_path, OUT / calib_file

    @property
    def calib(self):
        if self._calib is None:
            self._calib = json.loads(self.calib_path.read_text(encoding="utf-8")) if self.calib_path.exists() else {}
            shared = getattr(self, "shared_calib", None)
            if shared is not None and shared.exists():
                for key, value in json.loads(shared.read_text(encoding="utf-8")).items():
                    self._calib.setdefault(key, value)
        return self._calib

    def habitual(self, k):
        """Receta titulada del paciente ``k``: reglas 500/1800 ajustadas cada semana, como en los otros mundos
        (``mpc/practice.py: titrate``). Se guarda con las calibraciones (clave ``"<k>|habitual"``)."""
        from .config import CalculatorSettings
        if self.poblacion != "amplia":
            return super().habitual(k)
        key = f"{k}|habitual"
        if key not in self.calib:
            from .practice import PERSON_SEED, Person, titrate
            from .virtual_patients import real_patient
            p = self.patients[k]
            index = HABITUAL_INDEX_OFFSET + k
            person = Person(name=p.name, base=p, params=real_patient(p, np.random.default_rng([PERSON_SEED, index])),
                            index=index)
            calc, _ = titrate(person)
            self.calib[key] = {"icr": calc.icr, "cf": calc.cf}
        return CalculatorSettings(**self.calib[key])

    def label(self, k):
        if self.poblacion == "amplia":
            return f"c{k:04d}", f"{self.ages[k]} · {self.profiles[k]}"
        return f"v{k:04d}", self.profiles[k]

    def days(self, k, n_days, seeds, sessions=None):
        """[(sesión, día, semilla)]: ``n_days`` días con el tipo de sesión sorteado según el perfil."""
        weights = PROFILES[self.profiles[k]]
        out = []
        for day in range(n_days):
            seed = self.bases[seeds] + 1000 * k + day
            session = str(np.random.default_rng([seed, 9]).choice(list(weights), p=list(weights.values())))
            if sessions is None or session in sessions:
                out.append((session, day, seed))
        return out


# ---------------------------------------------------------------------------- mundos de otros modelos
class ExternalWorld:
    """Base de los mundos cuyas personas son de **otro modelo** que el gemelo (UVA/Padova, mGIPsim, …).

    De cada persona solo se conoce su historial (28 días con la terapia habitual): con él se ajusta el gemelo de
    Deichmann y se calibran las calculadoras (``mpc/practice.py``). Esa preparación tarda y queda en
    ``datos_locales/<cache_name>`` (caché local, se regenera sola).

    Una subclase define: ``name``, ``bases`` (semillas de ajuste y de evaluación), ``sessions`` (tipos de día que
    puede vivir la persona), ``cache_name``, la lista de personas (``self.names``) y :meth:`make_person`. Opcional:
    :meth:`label` y ``uses_anaerobic`` (el MPC recibe la biblioteca anaeróbica si hay sesiones de fuerza o
    intervalos). Los días, las calculadoras, las estrategias y la simulación son comunes.
    """

    name = None
    bases = {}
    sessions = ("none",)
    cache_name = ""
    uses_anaerobic = False

    def __init__(self, names):
        self.names = list(names)
        self.cache = LOCAL / self.cache_name
        self._prep, self._calcs, self._persons, self._slots = {}, {}, {}, {}

    def subjects(self):
        return list(self.names)

    def make_person(self, name):
        """La :class:`mpc.practice.Person` del sujeto ``name``."""
        raise NotImplementedError

    def _person(self, name):
        if name not in self._persons:
            self._persons[name] = self.make_person(name)
        return self._persons[name]

    def label(self, name):
        return self._person(name).name, self.name

    def days(self, name, n_days, seeds, sessions=None):
        """[(sesión, día, semilla)]: ``n_days`` días por tipo de sesión (un solo tipo: sin ejercicio)."""
        index = self._person(name).index
        if len(self.sessions) == 1:
            return [(self.sessions[0], day, self.bases[seeds] + 1000 * index + day) for day in range(n_days)]
        if n_days > 100:
            raise ValueError("a lo más 100 días por tipo de sesión (las semillas no se pueden repetir)")
        return [(s, day, self.bases[seeds] + 1000 * index + 100 * j + day)
                for day in range(n_days) for j, s in enumerate(self.sessions) if sessions is None or s in sessions]

    def _file(self, name, prefix=""):
        return self.cache / f"{prefix}{name.replace('#', '_')}.pkl"

    def _load_prep(self, name):
        """Preparación ya guardada (``None`` si no hay)."""
        path = self._file(name, "prep_")
        return pickle.loads(path.read_bytes()) if path.exists() else None

    def prep(self, name):
        """Titulación, historial, gemelo ajustado y calculadoras de la práctica (cacheado en disco)."""
        if name not in self._prep:
            from .practice import PracticeSettings, prepare
            prepared = self._load_prep(name)
            if prepared is None:
                prepared = prepare(self._person(name), PracticeSettings())
                self.cache.mkdir(parents=True, exist_ok=True)
                tmp = self._file(name, f"prep_{os.getpid()}_")
                tmp.write_bytes(pickle.dumps(prepared))
                tmp.replace(self._file(name, "prep_"))
            self._prep[name] = prepared
        return self._prep[name]

    def _legacy_calcs(self, name):
        """Calculadoras calibradas por scripts anteriores (solo UVA/Padova)."""
        return {}

    def _calc_cache(self, name):
        if name not in self._calcs:
            path = self._file(name, "calcs_")
            self._calcs[name] = pickle.loads(path.read_bytes()) if path.exists() else {}
            for key, calc in self._legacy_calcs(name).items():
                self._calcs[name].setdefault(key, calc)
        return self._calcs[name]

    @staticmethod
    def _key(source, calc_over, safety, rescue_max, sensor=None):
        if source == "calibrada_stock":
            return f"calibrada_stock|{_digest(_default_safety(safety))}"
        return f"inteligente|{_digest(calc_over, _default_safety(safety), rescue_max, sensor and asdict(sensor))}"

    def calc_key(self, name, v):
        _, _, safety, calc_over, source = resolve(v)
        if source not in ("calibrada_stock", "inteligente"):
            return None           # reglas, habitual y la calibrada del gemelo salen de la preparación
        sensor = sensor_of(v) if dict(v.world).get("sensor") else None
        return f"{name}|" + self._key(source, calc_over, safety, v.rescue_max, sensor)

    def calibrate(self, name, v):
        _, _, safety, calc_over, source = resolve(v)
        key = self.calc_key(name, v).split("|", 1)[1]
        if key not in self._calc_cache(name):
            self._calcs.pop(name, None)           # otro proceso pudo haberla calibrado: se relee del disco
        cache = self._calc_cache(name)
        if key not in cache:
            twin = self.prep(name).twin
            if source == "calibrada_stock":
                calc, _ = calibrate_calculator(twin, safety=safety)
            else:
                twin = twin.with_calc(replace(twin.calc, **calc_over))
                calc, _ = calibrate_calculator(twin, safety=safety, sensor=sensor_of(v), rescue_max=v.rescue_max)
            self._calcs.pop(name, None)           # se relee antes de escribir para no pisar lo de otros procesos
            cache = self._calc_cache(name)
            cache[key] = calc
            self.cache.mkdir(parents=True, exist_ok=True)
            tmp = self._file(name, f"calcs_{os.getpid()}_")
            tmp.write_bytes(pickle.dumps(cache))
            tmp.replace(self._file(name, "calcs_"))
        return {"icr": cache[key].icr, "cf": cache[key].cf}

    def has_calc(self, name, v):
        key = self.calc_key(name, v)
        return key is None or key.split("|", 1)[1] in self._calc_cache(name)

    def store_calc(self, key, value):
        pass                                      # ya quedó en el disco

    def meal_slots(self, name):
        """Patrón de comidas de la persona, aprendido de lo anotado en su historial (comidas anticipadas)."""
        from .meal_pattern import learn_meal_pattern
        if name not in self._slots:
            days = self.prep(name).history.days
            self._slots[name] = learn_meal_pattern([[(d.tod0 + t, g) for t, g in d.meals] for d in days])
        return self._slots[name]

    def strategy(self, name, v):
        kind, cfg, safety, calc_over, source = resolve(v)
        prep = self.prep(name)
        anchor = dict(v.world).get("anchor")
        if kind == "mpc":
            twin = prep.twin
            if anchor:   # la política base del MPC no se aleja de la terapia titulada (pruebas finales, paso 2)
                twin = twin.with_calc(anchored(twin.calc, prep.habitual, anchor))
            kw = {}
            if self.uses_anaerobic:
                kw["anaerobic"] = _anaerobic_library(1000 + self._person(name).index)
            if cfg.anticipate_meals:
                kw["meal_slots"] = self.meal_slots(name)
            if cfg.dose_cap_factor is not None and anchor:   # el tope se mide contra la receta titulada
                kw["cap_calc"] = replace(prep.habitual, **calc_over)
            return MPCStrategy(twin.with_calc(replace(twin.calc, **calc_over)), cfg=cfg, safety=safety, **kw)
        if source in ("calibrada_stock", "inteligente"):
            self.calibrate(name, v)
            base = self._calc_cache(name)[self.calc_key(name, v).split("|", 1)[1]]
        else:
            base = prep.calculators[{"reglas_1800": "reglas 500/1800", "reglas_1500": "reglas 500/1500",
                                     "habitual": "habitual (titulada)", "calibrada": "calibrada en el gemelo"}[source]]
        if anchor and source in ("calibrada", "calibrada_stock", "inteligente"):
            base = anchored(base, prep.habitual, anchor)
        return CalculatorStrategy(prep.person.patient(replace(base, **calc_over)), safety=safety)

    def run(self, name, v, session, seed):
        from .practice import PracticeSettings, practice_day
        settings = PracticeSettings()
        person = self.prep(name).person
        plan = practice_day(person, session, seed, settings)
        meals = dict(v.world).get("meals")
        if meals:   # comidas corridas u omitidas (sorteo aparte: el resto del día no cambia)
            plan = irregular_meals(plan, np.random.default_rng([seed, 3]), **dict(meals))
        plan = deviate_session(plan, dict(v.world).get("deviation"), np.random.default_rng([seed, 4]))
        w = dict(v.world)
        plan = personal_plan(plan, w, seed)
        world = person.world(plan, settings, sensor=sensor_of(v))
        return run_day(person.base, None, self.strategy(name, v), plan, world=world,
                       quiet_night=bool(w.get("quiet_night")), session_lead=w.get("session_lead"),
                       session_info=w.get("session_info"), night_alarms=w.get("night_alarms", True),
                       spontaneous_wake=bool(w.get("spontaneous_wake")))


class UVAWorld(ExternalWorld):
    """Personas del simulador UVA/Padova (simglucose): otro modelo que el del gemelo, sin ejercicio.

    Reutiliza las cachés de ``scripts/control_mpc/uva_gemelo.py`` (``datos_locales/uva_gemelo``).
    """

    name = "uva"
    bases = {EVAL: 730_000, TUNE: 760_000}       # evaluación: las de scripts/control_mpc/uva_gemelo.py
    sessions = ("none",)
    cache_name = "uva_gemelo"

    def __init__(self, per_group=5, n=None, poblacion="original"):
        from .uva_padova import ADOLESCENTS, ADULTS, CHILDREN
        if poblacion == "amplia":   # pruebas finales: mpc/poblacion.py
            self.bases = AMPLIA_BASES
            super().__init__([f"uvaA#{k:04d}" for k in range(n)])
        elif n is None:
            super().__init__([n for g in (CHILDREN, ADOLESCENTS, ADULTS) for n in g[:per_group]])
        else:   # cohorte: las 30 del original (con sus nombres y cachés de siempre) y desde la 30, sorteadas
            from .practice import UVA_ORDER
            super().__init__([UVA_ORDER[k] if k < len(UVA_ORDER) else f"uva#{k:04d}" for k in range(n)])

    def make_person(self, name):
        from .practice import uva_person, uva_persons
        if name.startswith("uvaA#"):
            from .poblacion import uva_person_amplia
            return uva_person_amplia(int(name.split("#")[1]))
        if name.startswith("uva#"):
            return uva_person(int(name.split("#")[1]))
        return uva_persons([name])[0]

    def label(self, name):
        if name.startswith("uvaA#"):
            from .poblacion import covariables
            return self._person(name).name, covariables(int(name.split("#")[1])).grupo
        if name.startswith("uva#"):
            from .practice import UVA_ORDER
            return self._person(name).name, UVA_ORDER[int(name.split("#")[1]) % len(UVA_ORDER)].split("#")[0]
        return self._person(name).name, name.split("#")[0]

    def _load_prep(self, name):
        old = self._file(name)
        if old.exists():      # caché de scripts/control_mpc/uva_gemelo.py: (Prepared, extras)
            return pickle.loads(old.read_bytes())[0]
        return super()._load_prep(name)

    def _legacy_calcs(self, name):
        out = {}
        old = self._file(name)
        if old.exists():
            extra = pickle.loads(old.read_bytes())[1]
            if "stock_calc" in extra:
                out[self._key("calibrada_stock", {}, _M29, None)] = extra["stock_calc"]
        smart = self._file(name, "smart3_")
        if smart.exists():
            out[self._key("inteligente", _SMART3, _REAL, REAL_RESCUES)] = pickle.loads(smart.read_bytes())
        return out


class MGIPsimBenchWorld(ExternalWorld):
    """Personas del Hovorka extendido de py-mgipsim (:mod:`mpc.mgipsim`): otro modelo, **con** ejercicio.

    Las 20 primeras son los pacientes virtuales del original; con ``n > 20`` se agrega una cohorte sorteada
    alrededor de ellos (:func:`mpc.practice.mgipsim_person`). Viven los cinco tipos de día del mundo de prueba,
    ``n_days`` de cada uno, como en el mundo de Deichmann. Caché en ``datos_locales/mgipsim_gemelo``.
    """

    name = "mgipsim"
    bases = {EVAL: 830_000, TUNE: 860_000}       # distintas de las de UVA/Padova (730 000+) y de Deichmann
    sessions = SESSION_TYPES
    cache_name = "mgipsim_gemelo"
    uses_anaerobic = True

    def __init__(self, n=20, poblacion="original"):
        if poblacion == "amplia":   # pruebas finales: mpc/poblacion.py (solo adultos: el modelo es de adultos)
            self.bases = AMPLIA_BASES
            super().__init__([f"mgipsimA#{k:04d}" for k in range(n)])
        else:
            super().__init__([f"mgipsim#{k:04d}" for k in range(n)])

    def make_person(self, name):
        if name.startswith("mgipsimA#"):
            from .poblacion import mgipsim_person_amplia
            return mgipsim_person_amplia(int(name.split("#")[1]))
        from .practice import mgipsim_person
        return mgipsim_person(int(name.split("#")[1]))

    def label(self, name):
        if name.startswith("mgipsimA#"):
            return self._person(name).name, "adulto"
        k = int(name.split("#")[1])
        return self._person(name).name, "mgipsim" if k < 20 else "mgipsim sorteado"


HABITUAL_INDEX_OFFSET = 9000   # índice de semillas de la titulación de la cohorte amplia (9000 + k)

# Semillas de la población amplia (pruebas finales): lejos de todas las anteriores, de la titulación (710 000 + …) y
# del historial (720 000 + …), y con ajuste y evaluación separados por más que cualquier índice × 1000.
AMPLIA_BASES = {EVAL: 20_000_000, TUNE: 40_000_000}

WORLDS = {"deichmann": DeichmannWorld, "cohorte": CohortWorld, "uva": UVAWorld, "mgipsim": MGIPsimBenchWorld}
_world_cache = {}


def get_world(name, **kwargs):
    key = (name, tuple(sorted(kwargs.items())))
    if key not in _world_cache:
        _world_cache[key] = WORLDS[name](**kwargs)
    return _world_cache[key]


# ---------------------------------------------------------------------------- tareas (en procesos aparte)
def _calibrate_task(task):
    world_name, world_kw, subject, v = task
    return get_world(world_name, **world_kw).calibrate(subject, v)


def _habitual_task(task):
    world_name, world_kw, subject = task
    h = get_world(world_name, **world_kw).habitual(subject)
    return {"icr": h.icr, "cf": h.cf}


def _prepare_task(task):
    world_name, world_kw, subject = task
    get_world(world_name, **world_kw).prep(subject)
    return subject


EVENT54_MINUTES = 15   # evento de hipoglucemia de nivel 2: ≥ 15 min seguidos bajo 54 mg/dL (METAS.md)


def _longest_run(mask):
    best = run = 0
    for v in mask:
        run = run + 1 if v else 0
        best = max(best, run)
    return best


def _night(out):
    """La noche (de la hora de dormir a las 6:00): alarmas que despiertan a la persona, la decisión de la hora de
    dormir, la glucosa y los eventos bajo 54."""
    night = getattr(out, "bedtime", BEDTIME_TOD - DAY_START_TOD)
    bed = [d for d in out.decisions if d["evento"] == "bedtime"]
    G = np.asarray(out.G)[int(night):]
    nan = float("nan")
    return {"alarmas_noche": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["t"] > night),
            "dosis_dormir": float(sum(d["dosis"] or 0.0 for d in bed)),
            "colacion_dormir": float(sum(d["carbohidratos"] or 0.0 for d in bed)),
            "tbr70_noche": float(100 * np.mean(G < 70)) if G.size else nan,
            "gmin_noche": float(G.min()) if G.size else nan,
            "tbr54_noche": float(100 * np.mean(G < 54)) if G.size else nan,
            "tar180_noche": float(100 * np.mean(G > 180)) if G.size else nan,
            "evento54_noche": float(_longest_run(G < 54) >= EVENT54_MINUTES) if G.size else nan,
            "despertares_espontaneos": sum(1 for d in out.decisions if d.get("espontaneo"))}


EXERCISE_AFTER = 240   # min después del fin de la sesión que cuentan como «ventana del ejercicio»


def _exercise(out):
    """Ventana del ejercicio (inicio de la sesión real → fin + 4 h, según el reloj): glucosa, rescates y carbohidratos."""
    keys = ("tir_ej", "tbr70_ej", "tbr54_ej", "gmin_ej", "rescates_ej", "carbs_ej", "tar180_ej")
    on = np.flatnonzero(np.asarray(out.ac) > 0) if out.ac is not None else np.array([], int)
    if on.size:
        a, b = int(on[0]), int(on[-1]) + 1 + EXERCISE_AFTER
    elif getattr(out, "planned", None):   # la sesión no ocurrió: la ventana de la sesión anunciada
        a, b = int(out.planned[0][0]), int(out.planned[0][1]) + EXERCISE_AFTER
    else:
        return dict.fromkeys(keys, float("nan"))
    G = np.asarray(out.G)[a:b + 1]
    inside = [d for d in out.decisions if a <= d["t"] <= b]
    return {"tir_ej": float(100 * np.mean((G >= 70) & (G <= 180))), "tbr70_ej": float(100 * np.mean(G < 70)),
            "tbr54_ej": float(100 * np.mean(G < 54)), "gmin_ej": float(G.min()),
            "tar180_ej": float(100 * np.mean(G > 180)),
            "rescates_ej": sum(1 for d in inside if d["evento"] == "alarm" and d["carbohidratos"] > 0),
            "carbs_ej": float(sum(d["carbohidratos"] or 0.0 for d in inside))}


def _day_task(task):
    """Un día de un paciente con una estrategia → una fila de resultados."""
    world_name, world_kw, subject, v, session, day, seeds, seed, calib = task
    world = get_world(world_name, **world_kw)
    if calib is not None:
        world._calib = calib      # las calculadoras ya calibradas por el proceso principal
    out = world.run(subject, v, session, seed)
    m = out.metrics
    own = [d for d in out.decisions if not d.get("espontaneo")]   # los despertares espontáneos no son decisiones
    secs = [d["segundos"] for d in own] or [0.0]
    cert = [d["certificada"] for d in own if d["certificada"] is not None] if v.kind == "mpc" else []
    name, group = world.label(subject)
    return {"mundo": world_name, "variante": v.name, "paciente": name, "grupo": group, "sesion": session, "dia": day,
            "semillas": seeds, "seed": seed, "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"],
            "tar180": m["tar180_pct"], "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": out.insulin_bolus,
            "carbs": out.carbs_extra, "inyecciones": out.injections, "ingestas": out.intakes,
            "rescates": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0),
            "rescates_noche": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0
                                  and d["t"] > getattr(out, "bedtime", BEDTIME_TOD - DAY_START_TOD)),
            **_night(out), **_exercise(out),
            "decisiones": len(out.decisions), "certificadas": float(np.mean(cert)) if cert else float("nan"),
            "seg_mediana": float(np.median(secs)), "seg_max": float(np.max(secs))}


# ---------------------------------------------------------------------------- guardar y leer
def runs_path(experiment):
    return OUT / experiment / "runs.csv"


def load_runs(experiment):
    path = runs_path(experiment)
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for k in FIELDS:
            if k not in TEXT:
                r[k] = float(r[k]) if r.get(k) not in ("", None) else float("nan")   # columnas nuevas: nan
        r["seed"], r["dia"] = int(r["seed"]), int(r["dia"])
    return rows


def _append(experiment, row):
    path = runs_path(experiment)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    fields = FIELDS
    if not new:   # un CSV anterior conserva sus columnas
        with open(path, newline="", encoding="utf-8") as fh:
            fields = next(csv.reader(fh), FIELDS)
    with open(path, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})


def _key(row):
    return tuple(row[k] for k in KEYS)


# ---------------------------------------------------------------------------- orquestación
def run_experiment(experiment, world_name, variants, n_days, seeds=EVAL, subjects=None, sessions=None, processes=None,
                   minutes=None, world_kw=None, log=print):
    """Simula lo que falta de ``variants`` × pacientes × días en ``world_name`` y lo agrega al CSV del experimento.

    Recorre por día primero y por estrategia después: si se corta (``minutes``), todas las estrategias quedan con
    los mismos días. Devuelve todas las filas del experimento.
    """
    world_kw = dict(world_kw or {})
    world = get_world(world_name, **world_kw)
    subjects = list(subjects) if subjects is not None else world.subjects()
    rows = load_runs(experiment)
    done = {_key(r) for r in rows}
    t0 = time.time()

    def say(msg):
        log(f"[{(time.time() - t0) / 60:5.1f} min] {msg}")

    todo = []
    per_subject = {s: world.days(s, n_days, seeds, sessions) for s in subjects}
    labels = {s: world.label(s)[0] for s in subjects}
    for i in range(max((len(d) for d in per_subject.values()), default=0)):
        for s in subjects:
            if i < len(per_subject[s]):
                session, day, seed = per_subject[s][i]
                for v in variants:
                    if (world_name, v.name, labels[s], seed) not in done:
                        todo.append((s, v, session, day, seed))
    if not todo:
        say(f"{experiment} · {world_name}: nada que simular")
        return rows

    pool = ProcessPoolExecutor(max_workers=processes or os.cpu_count(), mp_context=multiprocessing.get_context("spawn"))
    try:
        # 1. preparación por persona (mundo UVA/Padova: gemelo ajustado al historial)
        if hasattr(world, "prep"):
            need = sorted({s for s, *_ in todo})
            say(f"preparando {len(need)} personas (se guarda en datos_locales/)")
            for f in as_completed([pool.submit(_prepare_task, (world_name, world_kw, s)) for s in need]):
                f.result()
        # 2. calculadoras que faltan
        need = {}
        for s, v, *_ in todo:
            if not world.has_calc(s, v):
                need.setdefault(world.calc_key(s, v), (s, v))
        if need:
            say(f"calibrando {len(need)} calculadoras")
            futs = {pool.submit(_calibrate_task, (world_name, world_kw, s, v)): key for key, (s, v) in need.items()}
            for f in as_completed(futs):
                world.store_calc(futs[f], f.result())
        if isinstance(world, CohortWorld) and world.poblacion == "amplia":   # receta titulada (anclaje y habitual)
            need = sorted({s for s, *_ in todo} - {int(k.split("|")[0]) for k in world.calib if k.endswith("|habitual")})
            if need:
                say(f"titulando {len(need)} pacientes")
                for s, value in zip(need, pool.map(_habitual_task, [(world_name, world_kw, s) for s in need])):
                    world.calib[f"{s}|habitual"] = value
        calib = dict(world.calib) if hasattr(world, "calib") else None
        # 3. días
        say(f"{experiment} · {world_name}: {len(todo)} días simulados por hacer ({len(variants)} estrategias)")
        deadline = t0 + 60 * minutes if minutes else None
        futs = [pool.submit(_day_task, (world_name, world_kw, s, v, session, day, seeds, seed, calib))
                for s, v, session, day, seed in todo]
        n = 0
        for f in as_completed(futs):
            try:
                row = f.result()
            except Exception as exc:      # un día que falla no detiene el resto
                say(f"  error: {exc!r}")
                continue
            _append(experiment, row)
            rows.append(row)
            n += 1
            if n % 100 == 0:
                say(f"  {n}/{len(todo)}")
            if deadline and time.time() > deadline:
                pending = [x for x in futs if not x.done()]
                for x in pending:
                    x.cancel()
                say(f"tiempo agotado: quedan {len(pending)} días (vuelva a correr el mismo comando para seguir)")
                break
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
    say("listo")
    return rows


# ---------------------------------------------------------------------------- resúmenes
NUM = ("tir", "tbr70", "tbr54", "tar180", "tar250", "insulina", "carbs", "inyecciones", "ingestas", "rescates")


def select(rows, world, seeds=EVAL, names=None):
    """{variante: {(paciente, semilla): fila}} de un mundo, solo en los días que tienen **todas** las variantes."""
    table = {}
    for r in rows:
        if r["mundo"] == world and r["semillas"] == seeds and (names is None or r["variante"] in names):
            table.setdefault(r["variante"], {})[(r["paciente"], r["seed"])] = r
    if not table:
        return {}, 0
    shared = set.intersection(*(set(v) for v in table.values()))
    return {n: {k: v[k] for k in shared} for n, v in table.items()}, len(shared)


def stats(day_rows):
    """Promedios por día, peor paciente y peor 10 % de los pacientes; metas clínicas y carga realista."""
    rs = list(day_rows.values())
    s = {k: float(np.mean([r[k] for r in rs])) for k in NUM}
    by_p = {}
    for (p, _), r in day_rows.items():
        by_p.setdefault(p, []).append(r)
    tbr = np.array([np.mean([r["tbr70"] for r in v]) for v in by_p.values()])
    tir = np.array([np.mean([r["tir"] for r in v]) for v in by_p.values()])
    s.update(n=len(rs), pacientes=len(by_p), tbr70_peor=float(tbr.max()), tir_peor=float(tir.min()),
             tbr70_p90=float(np.percentile(tbr, 90)), tir_p10=float(np.percentile(tir, 10)),
             colaciones=s["ingestas"] - s["rescates"], rescates_p90=float(np.percentile([r["rescates"] for r in rs], 90)),
             pac_metas=float(np.mean([(np.mean([r["tbr70"] for r in v]) <= GOALS["tbr70"])
                                      and (np.mean([r["tbr54"] for r in v]) <= GOALS["tbr54"]) for v in by_p.values()]))
             * 100)
    s["metas"] = bool(s["tbr70"] <= GOALS["tbr70"] and s["tbr54"] <= GOALS["tbr54"])
    s["metas_todos"] = bool(s["metas"] and s["tbr70_peor"] <= GOALS["tbr70"])
    s["carga"] = bool(s["rescates"] <= LOAD["rescates"] and s["inyecciones"] <= LOAD["inyecciones"]
                      and s["colaciones"] <= LOAD["colaciones"])
    return s


def paired(day_rows, ref_rows, metric="tir", n_boot=4000):
    """Diferencia media pareada (mismos días) e IC 95 % remuestreando pacientes completos."""
    groups = {}
    for k, r in day_rows.items():
        if k in ref_rows:
            groups.setdefault(k[0], []).append(r[metric] - ref_rows[k][metric])
    G = [np.array(v) for v in groups.values()]
    if not G:
        return None
    rng = np.random.default_rng(0)
    boot = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(n_boot)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(np.concatenate(G).mean()), float(lo), float(hi)


def best_calculator(table, candidates=None, require_load=False):
    """La calculadora contra la que se compara: la de más tiempo en rango entre las que cumplen las metas de
    hipoglicemia en promedio (bajo 70 ≤ 4 % y bajo 54 ≤ 1 %); si ninguna cumple, la de menos tiempo bajo 70.

    Se elige en los mismos días en que se compara. Eso favorece a la calculadora (se queda con la que tuvo mejor
    suerte en esos días), no al MPC: es el lado prudente del sesgo.
    """
    names = [n for n in table if (candidates is None and _is_calc(n)) or (candidates and n in candidates)]
    if not names:
        return None
    st = {n: stats(table[n]) for n in names}
    ok = [n for n in names if st[n]["metas"] and (st[n]["carga"] or not require_load)]
    if ok:
        return max(ok, key=lambda n: st[n]["tir"])
    return min(names, key=lambda n: st[n]["tbr70"])


def _is_calc(name):
    try:
        return get_preset(name).kind == "calc"
    except KeyError:
        return False


def fmt_diff(d):
    return "—" if d is None else f"{d[0]:+.1f} [{d[1]:+.1f}; {d[2]:+.1f}]"


def markdown_table(table, calculators=None):
    """Tabla en Markdown de un mundo: cada estrategia contra la mejor calculadora (marcada con ★)."""
    best = best_calculator(table, calculators)
    lines = ["| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | "
             "Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, rows in table.items():
        s = stats(rows)
        d = paired(rows, table[best]) if best and name != best else None
        lines.append(f"| {name}{' ★' if name == best else ''} | {s['tir']:.1f} % | {s['tbr70']:.1f} % "
                     f"({s['tbr70_peor']:.1f}) | {s['tbr54']:.2f} % | {s['tar180']:.1f} % | {s['rescates']:.1f} | "
                     f"{s['colaciones']:.1f} | {s['inyecciones']:.1f} | {fmt_diff(d)} | "
                     f"{'sí' if s['metas_todos'] else ('promedio' if s['metas'] else 'no')} | "
                     f"{'sí' if s['carga'] else 'no'} |")
    return lines, best


def calculator_variants(world_name):
    """Todas las calculadoras del mundo (la habitual solo existe donde hay historial: los mundos de otros modelos)."""
    has_history = (isinstance(WORLDS.get(world_name), type) and issubclass(WORLDS[world_name], ExternalWorld)
                   or world_name == "cohorte")   # la cohorte amplia también tiene receta titulada
    return [variant(n) for n in CALCULATORS if (has_history or n != "Habitual (titulada)") and n != "Política base del MPC"]


# ---------------------------------------------------------------------------- resultados anteriores
# Estrategia con nombre → (etapa, variante) en resultados/diseno_mpc/runs.csv y estrategia en resultados/diseno_mpc/uva_gemelo/runs.csv.
# El corredor reproduce esas simulaciones día por día (tests/test_bench.py), así que se pueden reutilizar.
LEGACY = {
    "Reglas 500/1800": (("rescates_conf", "reglas 500/1800"), "reglas 500/1800"),
    "Reglas 500/1500": (("rescates_conf", "reglas 500/1500"), "reglas 500/1500"),
    "Calculadora calibrada + stock": (("rescates_conf", "calc + stock + regla"), "calibrada + stock + regla"),
    "Calculadora inteligente": (("realista_conf", "calc inteligente, 3 lecturas"), "calc inteligente (3 lecturas)"),
    "Habitual (titulada)": (None, "habitual (titulada)"),
    "MPC R1 (M30)": (("rescates_conf", "R1 + rescates ≤ 3"), "MPC ajuste actual"),
    "MPC R1 realista": (("realista_conf", "R1 realista, 3 lecturas"), "MPC R1 realista (3 lecturas)"),
    "MPC conservadora realista": (("realista_conf", "conservadora realista, 3 lecturas"),
                                  "MPC conservadora realista (3 lecturas)"),
    "MPC mejor": (("grilla_conf", "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"),
                  "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"),
}


def import_legacy(experiment="base"):
    """Copia al experimento las simulaciones de evaluación ya hechas por los scripts anteriores. Devuelve cuántas."""
    def read(path):
        return list(csv.DictReader(open(path, newline="", encoding="utf-8"))) if path.exists() else []

    done = {_key(r) for r in load_runs(experiment)}
    d_old = read(ROOT / "resultados" / "diseno_mpc" / "runs.csv")
    u_old = read(ROOT / "resultados" / "diseno_mpc" / "uva_gemelo" / "runs.csv")
    base = DeichmannWorld.bases[EVAL]
    n = 0
    for name, (d_key, u_key) in LEGACY.items():
        new = []
        if d_key:
            for r in d_old:
                seed = int(float(r["seed"]))
                if (r["etapa"], r["variante"]) == d_key and base <= seed < base + 100_000:
                    new.append({**r, "mundo": "deichmann", "grupo": "deichmann"})
        for r in u_old:
            if r["estrategia"] == u_key:
                new.append({**r, "mundo": "uva", "paciente": r["persona"], "sesion": "none"})
        for r in new:
            row = {k: r.get(k, "") for k in FIELDS}
            row.update(variante=name, semillas=EVAL, seed=int(float(r["seed"])), dia=int(float(r["dia"])))
            for k in FIELDS:
                if k not in TEXT + ("seed", "dia") and row[k] != "":
                    row[k] = float(row[k])
            if _key(row) not in done:
                _append(experiment, row)
                done.add(_key(row))
                n += 1
    return n
