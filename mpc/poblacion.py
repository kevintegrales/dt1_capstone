"""Población amplia de las pruebas finales: personas que exploran muchos perfiles, no solo variaciones de los
pacientes publicados (``pruebas_finales/POBLACION.md``).

Cada persona ``k`` se arma en dos pasos:

1. **Covariables** (:func:`covariables`): grupo de edad, edad, peso, carbohidratos del día y dosis diaria de insulina
   por kilo buscada. Se sortean de distribuciones anchas, centradas en lo que se sabe de las personas con diabetes
   tipo 1 en Chile y en la literatura. Son las mismas para el mismo ``k`` en los tres mundos.
2. **Fisiología** de cada simulador (:func:`cohort_patient`, :func:`uva_person_amplia`,
   :func:`mgipsim_person_amplia`). Parte de una persona publicada del grupo de edad, toma el peso y los
   carbohidratos de las covariables y sortea su sensibilidad a la insulina, su producción de glucosa y la velocidad
   de absorción con desviaciones mayores que las de la cohorte original. Se rechaza el sorteo si la dosis diaria que
   resulta no es plausible para su grupo de edad.

Composición: en ``cohorte`` y ``uva`` una de cada tres personas es menor de 20 años (``k % 3 == 0``); mGIPsim solo
tiene modelos de adultos. En la cohorte, el perfil de ejercicio rota con ``(k // 3) % 3``: cada 9 personas seguidas
están todas las combinaciones de edad y ejercicio, así que cualquier bloque de índices seguidos es una muestra
equilibrada.

Fuentes de las covariables: IMC 25,0 ± 3,4 kg/m² de 205 adultos chilenos con DT1 (Grassi et al., Rev Med Chile 2019;
147: 451-457); 17 % de menores de 20 entre las personas con DT1 en Chile (IDF Atlas 2025); dosis diaria
0,4–1,0 U/kg/día en adultos y 0,7–1,2 en menores, con 40–50 % de basal (``docs/rangos_parametros.md`` [18]–[20]).
La estatura (1,65 ± 0,09 m), el peso de los menores por edad y los carbohidratos del día son supuestos declarados.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from t1dsim.params import update

SEED = 910_000
MINOR = "menor de 20"
ADULT = "adulto"
PROFILES = ("sedentario", "moderado", "activo")
BASAL_FRACTION = 0.45                 # fracción basal de la dosis diaria con MDI (40–50 %)
TDD_RANGE = {ADULT: (0.3, 1.2), MINOR: (0.5, 1.5)}      # U/kg/día aceptados (exploración: más ancho que lo típico)
TDD_MEDIAN = {ADULT: 0.65, MINOR: 0.9}
WEIGHT_BY_AGE = ((6, 21.0), (8, 26.0), (10, 33.0), (12, 41.0), (14, 51.0), (16, 58.0), (19, 63.0))  # kg, aprox.
MAX_DRAWS = 300


@dataclass(frozen=True)
class Covariables:
    k: int
    grupo: str              # ADULT o MINOR
    edad: float             # años
    peso: float             # kg
    carbs: float            # g/día
    tdd_kg: float           # U/kg/día buscada (en Deichmann se usa tal cual; en los otros mundos sale de la fisiología)
    perfil: str             # perfil de ejercicio (solo cohorte)

    @property
    def basal_u_dia(self):
        return BASAL_FRACTION * self.tdd_kg * self.peso


def _lognormal(rng, median, sd, lo, hi):
    return float(np.clip(median * np.exp(rng.normal(0.0, sd)), lo, hi))


def covariables(k, adults_only=False):
    """Covariables de la persona ``k`` (las mismas en todos los mundos; ``adults_only``: mGIPsim)."""
    rng = np.random.default_rng([SEED, k])
    minor = (k % 3 == 0) and not adults_only
    if minor:
        edad = float(rng.uniform(6.0, 19.9))
        ages, weights = zip(*WEIGHT_BY_AGE)
        peso = _lognormal(rng, float(np.interp(edad, ages, weights)), 0.2, 15.0, 110.0)
        carbs = _lognormal(rng, 0.10 * (1000.0 + 100.0 * min(edad, 16.0)), 0.2, 90.0, 350.0)
    else:
        edad = float(np.clip(rng.normal(36.0, 13.0), 20.0, 75.0))
        imc = float(np.clip(rng.normal(25.0, 3.4 * 1.5), 17.0, 42.0))     # 1,5 × la DE chilena: exploración
        talla = float(np.clip(rng.normal(1.65, 0.09), 1.45, 1.92))
        peso = imc * talla ** 2
        carbs = _lognormal(rng, 210.0, 0.25, 90.0, 350.0)
    grupo = MINOR if minor else ADULT
    tdd = _lognormal(rng, TDD_MEDIAN[grupo], 0.25, *TDD_RANGE[grupo])
    return Covariables(k=k, grupo=grupo, edad=round(edad, 1), peso=round(peso, 1), carbs=round(carbs),
                       tdd_kg=round(tdd, 3), perfil=PROFILES[(k // 3) % 3])


def plausible_basal(basal_u_dia, cov):
    """¿La basal que deja la fisiología corresponde a una dosis diaria plausible para su grupo de edad?"""
    lo, hi = TDD_RANGE[cov.grupo]
    tdd_kg = basal_u_dia / BASAL_FRACTION / cov.peso
    return bool(np.isfinite(tdd_kg) and lo <= tdd_kg <= hi)


# ---------------------------------------------------------------------------- Deichmann (mundo «cohorte»)
@lru_cache(maxsize=None)
def _child(i):
    from .virtual_patients import child
    return child(i)


def cohort_patient(k):
    """Paciente ``k`` de la cohorte amplia de Deichmann (gemelo con efectos ocultos en el mundo de prueba)."""
    from .practice import POPULATION
    from .virtual_patients import HUPA_0027, VirtualPatient, _consistent
    cov = covariables(k)
    rng = np.random.default_rng([SEED + 1, k])
    if cov.grupo == MINOR:
        base = _child(int(rng.integers(1, 6)))
        p1, p3, gb, src = base.params["p1"], base.params["p3"], base.params["Gb"], base.name
    elif rng.random() < 0.5:
        p1, p3, gb, src = POPULATION["p1"], POPULATION["p3"], 120.0, "población de Deichmann"
        base = None
    else:
        p1, p3, gb, src = HUPA_0027["p1"], HUPA_0027["p3"], HUPA_0027["Gb"], "HUPA-0027"
        base = None
    params_base = base.params if base is not None else POPULATION
    # sensibilidad: amplia, y un poco ligada a la dosis por kilo (más dosis por kilo, menos sensible)
    rel = cov.tdd_kg / TDD_MEDIAN[cov.grupo]
    p3 = p3 * rel ** -0.5 * float(np.exp(rng.normal(0.0, 0.4)))
    p1 = p1 * float(np.exp(rng.normal(0.0, 0.4)))
    gb = float(np.clip(gb + rng.normal(0.0, 12.0), 90.0, 160.0))
    params = update(params_base, p1=p1, p3=p3, Gb=gb, BW=cov.peso)
    basal = cov.basal_u_dia
    return VirtualPatient(name=f"c{k:04d}", params=_consistent(params, basal), basal_u_per_day=basal,
                          daily_carbs=float(cov.carbs),
                          info={"fuente": f"población amplia, de {src}", "covariables": cov.__dict__})


# ---------------------------------------------------------------------------- UVA/Padova
UVA_SD = {"Vmx": 0.45, "kp3": 0.35, "kabs": 0.3, "kmax": 0.3}
UVA_INDEX_OFFSET = 6000              # índice de semillas: 6000 + k (la cohorte original usa 3000 + k)


def uva_person_amplia(k):
    """Persona ``k`` de UVA/Padova en la población amplia."""
    from .practice import POPULATION, UVA_GROUPS, Person
    from .uva_padova import ADOLESCENTS, ADULTS, CHILDREN, basal_u_per_min, load_params, load_quest
    from .virtual_patients import VirtualPatient, _consistent
    cov = covariables(k)
    rng = np.random.default_rng([SEED + 2, k])
    names = ADULTS if cov.grupo == ADULT else (CHILDREN if cov.edad < 13 else ADOLESCENTS)
    for _ in range(MAX_DRAWS):
        base_name = names[int(rng.integers(len(names)))]
        p = load_params(base_name)
        if not 0.5 <= cov.peso / p["BW"] <= 2.0:      # el peso no se aleja demasiado del de la persona publicada
            continue
        for n, sd in UVA_SD.items():
            p[n] = p[n] * float(np.exp(rng.normal(0.0, sd)))
        p["kmin"] = min(p["kmin"], p["kmax"])
        p["BW"] = cov.peso                            # los parámetros de UVA/Padova son por kilo
        basal = basal_u_per_min(p) * 1440.0
        if plausible_basal(basal, cov):
            break
    else:
        raise RuntimeError(f"UVA/Padova amplia: sin persona plausible para k = {k}")
    group = base_name.split("#")[0]
    label = UVA_GROUPS[group][0]
    name = f"{label} a{k:04d} (UVA/Padova, de {base_name})"
    params = _consistent(update(POPULATION, BW=p["BW"], Gb=p["Gb"]), basal)
    base = VirtualPatient(name=name, params=params, basal_u_per_day=basal, daily_carbs=float(cov.carbs),
                          info={"fuente": f"simglucose {base_name}, población amplia ({k})", "quest": load_quest(base_name),
                                "covariables": cov.__dict__})
    return Person(name=name, base=base, params=params, index=UVA_INDEX_OFFSET + k, uva=p, sessions=("none",))


# ---------------------------------------------------------------------------- mGIPsim
MGIPSIM_SD = {"kb": 0.45, "EGP0": 0.2, "tmaxI": 0.25, "tmaxG": 0.25}
MGIPSIM_INDEX_OFFSET = 5000


def mgipsim_person_amplia(k):
    """Persona ``k`` de mGIPsim en la población amplia (solo adultos: el modelo es de adultos)."""
    from .closed_loop import SESSION_TYPES
    from .mgipsim import PATIENTS, basal_equilibrium, load_demographics, load_params
    from .practice import POPULATION, Person
    from .virtual_patients import VirtualPatient, _consistent
    cov = covariables(k, adults_only=True)
    rng = np.random.default_rng([SEED + 3, k])
    for _ in range(MAX_DRAWS):
        base_name = PATIENTS[int(rng.integers(len(PATIENTS)))]
        p = load_params(base_name)
        s = cov.peso / p["BW"]                        # volúmenes y producción de glucosa crecen con el peso
        p.update(BW=cov.peso, VG=p["VG"] * s, VI=p["VI"] * s, EGP0=p["EGP0"] * s)
        kb = float(np.exp(rng.normal(0.0, MGIPSIM_SD["kb"])))
        p.update(kb1=p["kb1"] * kb, kb2=p["kb2"] * kb, kb3=p["kb3"] * kb,
                 **{n: p[n] * float(np.exp(rng.normal(0.0, MGIPSIM_SD[n]))) for n in ("EGP0", "tmaxI", "tmaxG")})
        basal_h = basal_equilibrium(p) * 60.0 / 1000.0
        if np.isfinite(basal_h) and plausible_basal(24.0 * basal_h, cov):
            break
    else:
        raise RuntimeError(f"mGIPsim amplia: sin persona plausible para k = {k}")
    basal = 24.0 * basal_h
    name = f"mgipsim a{k:04d} (de {base_name})"
    params = _consistent(update(POPULATION, BW=cov.peso, Gb=108.0), basal)
    base = VirtualPatient(name=name, params=params, basal_u_per_day=basal, daily_carbs=float(cov.carbs),
                          info={"fuente": f"py-mgipsim {base_name}, población amplia ({k})",
                                "ficha": load_demographics(base_name), "covariables": cov.__dict__})
    return Person(name=name, base=base, params=params, index=MGIPSIM_INDEX_OFFSET + k, sessions=SESSION_TYPES,
                  external="mgipsim", ext={"params": p, "basal_u_per_h": basal_h, "base": base_name})


def describe(person_or_patient):
    """Covariables y dosis diaria efectiva (≈ basal / fracción basal) de una persona de la población amplia."""
    base = getattr(person_or_patient, "base", person_or_patient)
    cov = base.info["covariables"]
    return {**cov, "tdd_kg_efectiva": base.basal_u_per_day / BASAL_FRACTION / base.params["BW"]}


__all__ = ["Covariables", "covariables", "cohort_patient", "uva_person_amplia", "mgipsim_person_amplia", "describe",
           "MINOR", "ADULT", "PROFILES"]
