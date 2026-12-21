"""Validación «como en la práctica» (decisión M27): el gemelo sale de los datos de la persona.

En la evaluación de `scripts/control_mpc/mpc_evaluation.py` el paciente «real» se genera desde el gemelo
(un paciente distinto cada día) y el gemelo nunca se ajusta con datos. Aquí se hace como se
haría con una persona:

1. **Persona fija.** Por cada paciente base (5 niños del artículo y HUPA-0027) se crean
   personas cuyos p1, p3 y Gb se sortean **una vez** alrededor de los del paciente base y no
   cambian; tienen los efectos del mundo de prueba (glucagón, sensibilidad intradiaria,
   absorción acelerada por el ejercicio, residuo anaeróbico, sensor ruidoso) y, además,
   sensibilidad que cambia de un día a otro y colaciones que no anuncia.
2. **Terapia habitual titulada.** La persona parte de las reglas del 500 y del 1800 con la
   dosis diaria típica (2 × basal) y su equipo clínico ajusta la dosis cada semana mirando el
   CGM: baja si hay mucho tiempo bajo 70, sube si hay mucho sobre 180 (:func:`titrate`).
3. **Historial.** Con esa terapia vive ``history_days`` días. Queda registrado lo que quedaría
   en la plataforma (:func:`to_daydata`): CGM, bolos, comidas anotadas con el error de la foto
   y una hora aproximada, rescates, basal y actividad del reloj. Las colaciones no anunciadas
   no quedan.
4. **Gemelo ajustado.** p1, p3 y Gb salen **solo** del historial, con el mismo procedimiento
   que el gemelo de HUPA-0027 (ventanas de 3 días con resorte sobre las comidas; mediana).
   El ajuste parte de los valores de la población, no de los del paciente base
   (:func:`fit_twin`).
5. **Calculadoras de la práctica.** Las reglas del 500 y del 1800 (o 1500) con la dosis diaria
   del historial, sin reglas de ejercicio (:func:`rules_calculator`); la habitual titulada; y
   la calibrada en el gemelo ajustado.

Todo lo que se compara usa los mismos días (misma semilla) para todas las estrategias.

Con :func:`uva_persons` (decisión M28) las personas son adultos del simulador UVA/Padova
(:mod:`mpc.uva_padova`): otro modelo, sin ejercicio; el gemelo se ajusta igual.

Con :func:`mgipsim_persons` las personas son del Hovorka extendido de py-mgipsim (:mod:`mpc.mgipsim`): otro
modelo **con** ejercicio (por frecuencia cardíaca), así que viven los cinco tipos de día. Cualquier otro modelo
se agrega igual: una función que arme sus :class:`Person` con ``external`` y ``ext``, y su mundo en
:data:`EXTERNAL_WORLDS` (ver ``docs/simuladores_externos.md``).
"""

from dataclasses import dataclass, field, replace

import numpy as np

from t1dsim.data.schema import DayData
from t1dsim.fit import RECOMMENDED_SETTINGS, fit_days
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.metrics import glycemic_metrics
from t1dsim.params import load_original, update

from .calibration import calibrate_calculator
from .closed_loop import SESSION_TYPES, TICK, SimWorld, make_day_plan, run_day
from .config import CalculatorSettings
from .strategies import CalculatorStrategy
from .mgipsim import DAILY_CARBS_PER_KG, PATIENTS as MGIPSIM_PATIENTS, MGIPsimWorld, basal_equilibrium
from .mgipsim import basal_u_per_h as mgipsim_basal, load_demographics as mgipsim_demographics
from .mgipsim import load_params as mgipsim_params
from .uva_padova import ADOLESCENTS, ADULTS, CHILDREN, UVAPadovaWorld, basal_u_per_min, load_params, load_quest
from .virtual_patients import VirtualPatient, _consistent, real_patient

# Semillas propias (distintas de la evaluación, 500 000+, y de la calibración, 10 000+)
PERSON_SEED = 700_000
TITRATION_SEED = 710_000
HISTORY_SEED = 720_000
EVALUATION_SEED = 730_000

# El ajuste parte de la población (paciente T1D-V1 del código original), no del paciente base.
POPULATION = load_original("T1D-V1")
FIT_START = {"p1": POPULATION["p1"], "p3": POPULATION["p3"], "Gb": 120.0}


@dataclass(frozen=True)
class PracticeSettings:
    """Supuestos del protocolo (decisión M27). Son del equipo: se documentan en el plan del MPC."""

    persons_per_base: int = 2
    titration_weeks: int = 12           # visitas semanales como máximo
    titration_step: float = 1.3         # cambio de la dosis por visita (se achica si cambia de sentido)
    titration_tbr70: float = 4.0        # % bajo 70 que hace bajar la dosis…
    titration_tbr54: float = 1.0        # …o % bajo 54
    titration_tar180: float = 25.0      # % sobre 180 que hace subir la dosis
    history_days: int = 28
    fit_window_days: int = 3            # como el gemelo de HUPA-0027 (RECOMMENDED_WINDOW_DAYS)
    fit_starts: int = 3
    p3_day_sd: float = 0.12             # sensibilidad de un día a otro: p3 · e^{N(0, sd²)}
    hidden_snack_prob: float = 0.3      # probabilidad diaria de una colación sin anunciar ni bolo
    hidden_snack_grams: tuple = (10.0, 25.0)
    log_time_sd: float = 10.0           # min: error de la hora anotada de cada comida


@dataclass
class Person:
    """Una persona «real» fija: sus parámetros no cambian entre el historial y la evaluación."""

    name: str
    base: VirtualPatient     # paciente base: basal, carbohidratos del día, peso (su gemelo no se usa)
    params: dict             # parámetros verdaderos, con los módulos del mundo de prueba
    index: int               # identifica a la persona en las semillas
    uva: dict | None = None  # si la persona es del modelo UVA/Padova: sus parámetros (``params`` no se usa)
    sessions: tuple = SESSION_TYPES   # tipos de sesión de sus días
    external: str | None = None       # otro modelo (clave de EXTERNAL_WORLDS, p. ej. "mgipsim"); ``params`` no se usa
    ext: dict | None = None           # lo que necesita el mundo de ese modelo (sus parámetros, su basal…)

    @property
    def model(self):
        """Modelo de la persona: "deichmann", "uva" o la clave de su modelo externo."""
        if self.uva is not None:
            return "uva"
        return getattr(self, "external", None) or "deichmann"     # getattr: personas guardadas antes del campo

    @property
    def truth(self):
        """p1, p3 y Gb verdaderos (solo si la persona es del modelo de Deichmann)."""
        if self.model != "deichmann":
            return None
        return {k: float(self.params[k]) for k in ("p1", "p3", "Gb")}

    def world(self, plan, settings, sensor=None):
        """La persona viviendo el día ``plan`` (sus parámetros del día salen de la semilla del plan).

        ``sensor``: otro sensor (por defecto el del mundo de prueba)."""
        rng = np.random.default_rng([plan.seed, 1])
        kw = {} if sensor is None else {"sensor": sensor}
        if self.uva is not None:
            return UVAPadovaWorld(self.uva, plan, rng, settings.p3_day_sd, **kw)
        if self.model != "deichmann":
            return EXTERNAL_WORLDS[self.model](self.ext, plan, rng, settings.p3_day_sd, **kw)
        return SimWorld(self.base, self.day_params(rng, settings.p3_day_sd), plan, **kw)

    def day_params(self, rng, sd):
        """Parámetros de un día: la sensibilidad cambia un poco de un día a otro."""
        return update(self.params, p3=self.params["p3"] * float(np.exp(rng.normal(0.0, sd))))

    def patient(self, calc):
        """El paciente que ven las calculadoras (solo usan basal, peso y la cinética de la insulina)."""
        return replace(self.base, calc=calc)


def make_persons(bases, settings=PracticeSettings()):
    persons = []
    for k, base in enumerate(bases):
        for j in range(settings.persons_per_base):
            rng = np.random.default_rng([PERSON_SEED, k, j])
            persons.append(Person(name=f"{base.name} · {'ABCDEFGH'[j]}", base=base, params=real_patient(base, rng),
                                  index=k * 10 + j))
    return persons


UVA_GROUPS = {"adult": ("adulto", 100), "adolescent": ("adolescente", 120), "child": ("niño", 140)}


def uva_persons(names=ADULTS):
    """Pacientes del simulador UVA/Padova (simglucose) como personas «reales» (fase 2).

    Su paciente base solo da lo que se sabría de ellos: peso, basal (la de su equilibrio) y
    carbohidratos del día, (TDI − basal) × CR de su tabla clínica (≈ 200 g en los adultos). Los
    parámetros del modelo de Deichmann del paciente base son los de la población (el gemelo se
    ajusta igual). Acepta adultos, adolescentes y niños (``ADULTS``, ``ADOLESCENTS``, ``CHILDREN``);
    los adultos conservan sus semillas (índices 100–109).
    """
    persons = []
    for name in names:
        group, number = name.split("#")
        label, offset = UVA_GROUPS[group]
        i = int(number) - 1
        p, quest = load_params(name), load_quest(name)
        basal = basal_u_per_min(p) * 1440.0
        params = _consistent(update(POPULATION, BW=p["BW"], Gb=p["Gb"]), basal)
        base = VirtualPatient(name=f"{label} {i + 1} (UVA/Padova)", params=params, basal_u_per_day=basal,
                              daily_carbs=float(round((quest["TDI"] - basal) * quest["CR"])),
                              info={"fuente": f"simglucose {name}", "quest": quest})
        persons.append(Person(name=base.name, base=base, params=params, index=offset + i, uva=p, sessions=("none",)))
    return persons


def _mgipsim_world(ext, plan, rng, sensitivity_sd, sensor=None):
    kw = {} if sensor is None else {"sensor": sensor}
    return MGIPsimWorld(ext["params"], ext["basal_u_per_h"], plan, rng, sensitivity_sd, **kw)


# Mundo «real» de cada modelo externo: (ext, plan, rng, sd de la sensibilidad día a día, sensor=) → mundo con la
# interfaz de SimWorld. Para agregar un simulador: su módulo, su entrada aquí y una función que arme sus personas.
EXTERNAL_WORLDS = {"mgipsim": _mgipsim_world}

UVA_COHORT_OFFSET = 3000             # índices de la cohorte sorteada de UVA/Padova (persona k ≥ 30 → 3000 + k)
UVA_SAMPLE_SEED = 750_000            # sorteo de la cohorte ampliada de UVA/Padova
UVA_SAMPLE_SD = {"Vmx": 0.3, "kp3": 0.15, "kabs": 0.15, "kmax": 0.15, "BW": 0.1}
UVA_ORDER = CHILDREN + ADOLESCENTS + ADULTS


def uva_sampled_params(base_name, k, sd=UVA_SAMPLE_SD):
    """Persona ``k`` de la cohorte ampliada de UVA/Padova: la de ``base_name`` con otra sensibilidad a la insulina
    (``Vmx``: utilización; ``kp3``: producción, sd menor porque mueve el equilibrio), otra absorción de las comidas
    (``kabs``, ``kmax``; ``kmin`` ≤ ``kmax``) y otro peso. ``Vmx`` y la absorción no cambian el equilibrio en ayunas;
    ``kp3`` lo mueve poco (como la variación diaria del mundo). La misma ``k`` da la misma persona."""
    rng = np.random.default_rng([UVA_SAMPLE_SEED, k])
    p = load_params(base_name)
    for n in ("Vmx", "kp3", "kabs", "kmax", "BW"):
        p[n] = p[n] * float(np.exp(rng.normal(0.0, sd[n])))
    p["kmin"] = min(p["kmin"], p["kmax"])
    return p


def uva_person(k):
    """Persona ``k`` de UVA/Padova: las 30 primeras son las del original (10 niños, 10 adolescentes, 10 adultos, en
    ese orden); desde la 30 se sortean alrededor de la ``k % 30`` (:func:`uva_sampled_params`)."""
    base_name = UVA_ORDER[k % len(UVA_ORDER)]
    if k < len(UVA_ORDER):
        return uva_persons([base_name])[0]
    group, number = base_name.split("#")
    label, _ = UVA_GROUPS[group]
    p, quest = uva_sampled_params(base_name, k), load_quest(base_name)
    basal = basal_u_per_min(p) * 1440.0
    params = _consistent(update(POPULATION, BW=p["BW"], Gb=p["Gb"]), basal)
    scale = p["BW"] / load_params(base_name)["BW"]
    name = f"{label} v{k:04d} (UVA/Padova, de {base_name})"
    base = VirtualPatient(name=name, params=params, basal_u_per_day=basal,
                          daily_carbs=float(round((quest["TDI"] - basal / scale) * quest["CR"] * scale)),
                          info={"fuente": f"simglucose {base_name}, sorteado ({k})", "quest": quest})
    return Person(name=name, base=base, params=params, index=UVA_COHORT_OFFSET + k, uva=p, sessions=("none",))


MGIPSIM_OFFSET = 200                 # índices de las personas de mGIPsim en las semillas (UVA usa 100–149)
MGIPSIM_SAMPLE_SEED = 740_000        # sorteo de la cohorte ampliada de mGIPsim
MGIPSIM_SAMPLE_SD = {"kb": 0.3, "EGP0": 0.15, "tmaxI": 0.15, "tmaxG": 0.15}
# Basal diaria plausible de la cohorte sorteada [U/día]. Los 20 pacientes del original van de 9,3 a 48 U/día; sin
# filtro, el sorteo daba de 0,55 a 102 U/día (≈ 5,5 % fuera de 8–60), porque la basal de equilibrio depende de
# kb y EGP0 de forma no lineal.
MGIPSIM_BASAL_RANGE = (8.0, 60.0)
MGIPSIM_MAX_DRAWS = 100


def mgipsim_sampled_params(base_name, k, sd=MGIPSIM_SAMPLE_SD, basal_range=MGIPSIM_BASAL_RANGE):
    """Paciente ``k`` de la cohorte ampliada: el de ``base_name`` con otra sensibilidad, producción de glucosa y
    tiempos de absorción (× e^{N(0, sd²)}; la misma ``k`` da el mismo paciente). La basal se recalcula para que
    el equilibrio siga en 6 mmol/L, como en las fichas del original.

    Si la basal diaria queda fuera de ``basal_range`` [U/día] (o no existe el equilibrio), se vuelve a sortear con
    el mismo generador: quien ya estaba en el rango no cambia y la misma ``k`` sigue dando el mismo paciente.
    """
    rng = np.random.default_rng([MGIPSIM_SAMPLE_SEED, k])
    lo, hi = basal_range
    for _ in range(MGIPSIM_MAX_DRAWS):
        p = mgipsim_params(base_name)
        kb = float(np.exp(rng.normal(0.0, sd["kb"])))
        p.update(kb1=p["kb1"] * kb, kb2=p["kb2"] * kb, kb3=p["kb3"] * kb,
                 **{n: p[n] * float(np.exp(rng.normal(0.0, sd[n]))) for n in ("EGP0", "tmaxI", "tmaxG")})
        basal_h = basal_equilibrium(p) * 60.0 / 1000.0
        if np.isfinite(basal_h) and lo <= 24.0 * basal_h <= hi:
            return p, basal_h
    raise RuntimeError(f"mGIPsim: sin basal plausible para el paciente {k} ({base_name}) en {MGIPSIM_MAX_DRAWS} sorteos")


def mgipsim_person(k, n_native=len(MGIPSIM_PATIENTS)):
    """Persona ``k`` de mGIPsim: las 20 primeras son los pacientes del original (``Patient_{k+1}``); desde la 21
    se sortean alrededor del paciente ``k % 20`` (:func:`mgipsim_sampled_params`).

    Como en UVA/Padova, su paciente base solo da lo que se sabría de ella: peso, basal (la de su ficha, que es la
    del equilibrio a 6 mmol/L = 108 mg/dL) y carbohidratos del día (``DAILY_CARBS_PER_KG`` × peso). Los
    parámetros del modelo de Deichmann del paciente base son los de la población (el gemelo se ajusta igual).
    """
    base_name = MGIPSIM_PATIENTS[k % n_native]
    demo = mgipsim_demographics(base_name)
    if k < n_native:
        p, basal_h = mgipsim_params(base_name), mgipsim_basal(base_name)
        name = f"mgipsim {k + 1}"
    else:
        p, basal_h = mgipsim_sampled_params(base_name, k)
        name = f"mgipsim v{k:04d} (de {base_name})"
    basal = 24.0 * basal_h
    params = _consistent(update(POPULATION, BW=p["BW"], Gb=108.0), basal)
    base = VirtualPatient(name=name, params=params, basal_u_per_day=basal,
                          daily_carbs=float(round(DAILY_CARBS_PER_KG * p["BW"])),
                          info={"fuente": f"py-mgipsim {base_name}" + ("" if k < n_native else f", sorteado ({k})"),
                                "ficha": demo})
    return Person(name=name, base=base, params=params, index=MGIPSIM_OFFSET + k, sessions=SESSION_TYPES,
                  external="mgipsim", ext={"params": p, "basal_u_per_h": basal_h, "base": base_name})


def mgipsim_persons(n=len(MGIPSIM_PATIENTS)):
    """Las ``n`` primeras personas de mGIPsim (20 del original y, si ``n > 20``, la cohorte ampliada)."""
    return [mgipsim_person(k) for k in range(n)]


def practice_day(person, session_type, seed, settings=PracticeSettings()):
    """Un día de la persona (el plan). La misma semilla da el mismo día y los mismos parámetros del día."""
    plan = make_day_plan(np.random.default_rng([seed, 2]), person.base, session_type, seed=seed)
    rng = np.random.default_rng([seed, 3])
    if rng.random() < settings.hidden_snack_prob:
        t = TICK * round(rng.uniform(4 * 60, 16 * 60) / TICK)   # entre las 10:00 y las 22:00
        plan.hidden_snacks = [(int(t), float(round(rng.uniform(*settings.hidden_snack_grams))))]
    return plan


def run_practice_day(person, strategy, plan, settings=PracticeSettings(), announce_lead=0):
    """Un día de la persona con una estrategia."""
    return run_day(person.base, None, strategy, plan, announce_lead=announce_lead, world=person.world(plan, settings))


def _session(person, d):
    return person.sessions[d % len(person.sessions)]


def scaled(calc, k):
    """La misma calculadora con la dosis multiplicada por ``k`` (ICR y CF divididos por ``k``)."""
    return replace(calc, icr=round(calc.icr / k, 2), cf=round(calc.cf / k, 2))


def rules_calculator(tdd, icr_rule=500.0, cf_rule=1800.0):
    """Calculadora de las reglas clínicas: ICR = 500/TDD y CF = 1800/TDD (o 1500/TDD).

    Es la que usa mucha gente sin titular: sin reducciones ni carbohidratos por ejercicio, con
    el rescate de 15 g, la corrección sobre 200 y la colación al dormir.
    """
    return CalculatorSettings(icr=round(icr_rule / tdd, 2), cf=round(cf_rule / tdd, 2), riddell=False,
                              pre_exercise_snack=False)


def titrate(person, settings=PracticeSettings()):
    """Terapia habitual: reglas del 500 y del 1800 con TDD = 2 × basal, ajustadas cada semana.

    En cada visita el equipo mira el CGM de la última semana: si el tiempo bajo 70 o bajo 54
    pasa la meta, baja la dosis; si no y el tiempo sobre 180 pasa la meta, la sube; si cumple
    todo, la deja. El cambio se achica cuando cambia de sentido. Devuelve (calculadora, visitas).
    """
    tdd0 = 2.0 * person.base.basal_u_per_day
    start = CalculatorSettings(icr=500.0 / tdd0, cf=1800.0 / tdd0)
    k, step, last = 1.0, settings.titration_step, 0
    visits = []
    for week in range(settings.titration_weeks):
        calc = scaled(start, k)
        cgm = []
        for d in range(7):
            seed = TITRATION_SEED + 1000 * person.index + 10 * week + d
            plan = practice_day(person, _session(person, week * 7 + d), seed, settings)
            cgm.append(run_practice_day(person, CalculatorStrategy(person.patient(calc)), plan, settings).cgm)
        m = glycemic_metrics(np.concatenate(cgm))
        if m["tbr70_pct"] > settings.titration_tbr70 or m["tbr54_pct"] > settings.titration_tbr54:
            direction = -1
        elif m["tar180_pct"] > settings.titration_tar180:
            direction = 1
        else:
            direction = 0
        visits.append({"semana": week + 1, "factor": k, "icr": calc.icr, "cf": calc.cf, "cambio": direction,
                       **{key: m[key] for key in ("tir_pct", "tbr70_pct", "tbr54_pct", "tar180_pct")}})
        if direction == 0:
            break
        if last and direction != last:
            step = float(np.sqrt(step))
        k *= step ** direction
        last = direction
    return scaled(start, k), visits


def to_daydata(outcome, plan, person, rng, log_time_sd=10.0, name="día"):
    """Lo que quedaría registrado de un día (como los datos de la plataforma).

    * CGM: las lecturas del sensor de la persona.
    * Comidas: los gramos anunciados (con el error de la foto) a una hora aproximada.
    * Rescates y colaciones que recomendó la estrategia: exactos. Colaciones no anunciadas: no.
    * Bolos: los inyectados. Basal, peso y actividad del reloj: conocidos.
    """
    n = plan.n_minutes
    announced = {m.t: m.grams_announced for m in plan.meals}
    meals = []
    for t, grams, _, _, kind in outcome.events.meals:
        if kind == "hidden_snack" or t >= n:
            continue
        if kind == "meal":
            t_log = int(np.clip(round(t + rng.normal(0.0, log_time_sd)), 0, n - 1))
            meals.append((t_log, float(announced.get(t, grams))))
        else:
            meals.append((int(t), float(grams)))
    keep = outcome.cgm_t <= n
    return DayData(name=name, n_minutes=n, cgm_t=outcome.cgm_t[keep].astype(int), cgm=outcome.cgm[keep],
                   boluses=[(int(t), float(u)) for t, u in outcome.events.boluses if t < n], meals=sorted(meals),
                   ub=float(ub_from_daily_basal(person.base.basal_u_per_day)), ac=np.asarray(outcome.ac, float),
                   weight=float(person.base.weight),
                   sessions=[(s.t_start, s.t_end, s.kind) for s in plan.actual], tod0=plan.tod0,
                   info={"tipo_de_sesion": plan.session_type})


@dataclass
class History:
    days: list                     # DayData (lo registrado)
    cgm: np.ndarray                # todas las lecturas juntas
    bolus_per_day: float
    carbs_per_day: float           # comidas anotadas [g/día]
    tdd: float                     # dosis diaria total: basal + bolos [U/día]
    metrics: dict = field(default_factory=dict)


def history(person, calc, settings=PracticeSettings()):
    """``history_days`` días con la terapia habitual; devuelve lo registrado."""
    days, cgm, bolus = [], [], []
    for d in range(settings.history_days):
        seed = HISTORY_SEED + 1000 * person.index + d
        plan = practice_day(person, _session(person, d), seed, settings)
        out = run_practice_day(person, CalculatorStrategy(person.patient(calc)), plan, settings)
        day = to_daydata(out, plan, person, np.random.default_rng([seed, 4]), settings.log_time_sd,
                         name=f"{person.name}, día {d + 1}")
        days.append(day)
        cgm.append(day.cgm)
        bolus.append(sum(u for _, u in day.boluses))
    carbs = np.mean([sum(g for t, g in day.meals) for day in days])
    cgm = np.concatenate(cgm)
    bolus_day = float(np.mean(bolus))
    return History(days=days, cgm=cgm, bolus_per_day=bolus_day, carbs_per_day=float(carbs),
                   tdd=bolus_day + person.base.basal_u_per_day, metrics=glycemic_metrics(cgm))


def fit_twin(person, days, settings=PracticeSettings(), fixed_p1=False):
    """Gemelo ajustado con el historial: (VirtualPatient, detalle del ajuste).

    Como el gemelo de HUPA-0027 (decisión M12b): ventanas de 3 días con p1 y p3 comunes y
    resorte sobre las comidas (``RECOMMENDED_SETTINGS``); se usa la mediana de las ventanas. La
    absorción de referencia de las comidas es la mediana de las comidas no sospechosas.
    Con ``fixed_p1``, p1 queda en el valor de la población y solo se ajustan p3, Gb y las comidas.
    """
    base = update(person.base.params, **FIT_START)
    fs = replace(RECOMMENDED_SETTINGS, n_starts=settings.fit_starts, seed=person.index, fit_p1=not fixed_p1)
    w = settings.fit_window_days
    fits = [fit_days(days[i:i + w], base, fs) for i in range(0, len(days) - w + 1, w)]
    p1 = float(np.median([f.shared("p1", base["p1"]) for f in fits]))
    p3 = float(np.median([f.shared("p3") for f in fits]))
    Gb = float(np.median([r.params["Gb"] for f in fits for r in f.days]))
    meal_f = [fv for f in fits for r in f.days for j, fv in enumerate(r.meal_f) if j not in r.suspicious_meals]
    meal_tau = [tv for f in fits for r in f.days for j, tv in enumerate(r.meal_tau) if j not in r.suspicious_meals]
    basal = person.base.basal_u_per_day
    carbs = float(np.mean([sum(g for _, g in d.meals) for d in days]))
    twin = VirtualPatient(name=f"gemelo de {person.name}", params=_consistent(update(base, p1=p1, p3=p3, Gb=Gb), basal),
                          basal_u_per_day=basal, daily_carbs=carbs,
                          meal_f=float(np.median(meal_f)) if meal_f else 1.0,
                          meal_tau=float(np.median(meal_tau)) if meal_tau else 40.0,
                          info={"fuente": "ajustado con el historial simulado"})
    detail = {"p1": p1, "p3": p3, "Gb": Gb, "ventanas": len(fits), "rmsd": float(np.median([f.rmsd for f in fits])),
              "meal_f": twin.meal_f, "meal_tau": twin.meal_tau}
    return twin, detail


def oracle_twin(person):
    """Referencia no realizable: el gemelo con los p1, p3 y Gb verdaderos (sin los módulos)."""
    basal = person.base.basal_u_per_day
    params = _consistent(update(person.base.params, **person.truth), basal)
    return VirtualPatient(name=f"gemelo exacto de {person.name}", params=params, basal_u_per_day=basal,
                          daily_carbs=person.base.daily_carbs, meal_f=0.9, meal_tau=40.0,
                          info={"fuente": "parámetros verdaderos (referencia)"})


@dataclass
class Prepared:
    """Todo lo que se sabe de una persona antes de los días evaluados."""

    person: Person
    habitual: CalculatorSettings
    visits: list
    history: History
    twin: VirtualPatient            # con su calculadora calibrada (política base del MPC)
    fit: dict
    oracle: VirtualPatient | None   # con su calculadora calibrada (no existe si la persona es UVA/Padova)
    calculators: dict               # nombre -> CalculatorSettings de la práctica


def prepare(person, settings=PracticeSettings()):
    """Titulación, historial, gemelo ajustado y calculadoras de una persona."""
    habitual, visits = titrate(person, settings)
    hist = history(person, habitual, settings)
    twin, detail = fit_twin(person, hist.days, settings)
    twin = twin.with_calc(calibrate_calculator(twin)[0])
    oracle = None
    if person.truth is not None:
        oracle = oracle_twin(person)
        oracle = oracle.with_calc(calibrate_calculator(oracle)[0])
    calculators = {"reglas 500/1800": rules_calculator(hist.tdd, 500.0, 1800.0),
                   "reglas 500/1500": rules_calculator(hist.tdd, 500.0, 1500.0),
                   "habitual (titulada)": habitual,
                   "calibrada en el gemelo": twin.calc}
    return Prepared(person=person, habitual=habitual, visits=visits, history=hist, twin=twin, fit=detail,
                    oracle=oracle, calculators=calculators)
