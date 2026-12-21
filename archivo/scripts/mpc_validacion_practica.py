"""Validación «como en la práctica» del MPC contra las calculadoras (decisión M27).

Por cada paciente base (5 niños del artículo y HUPA-0027) se crean personas «reales» fijas
(:mod:`mpc.practice`). Cada una:

1. se trata con su terapia habitual, titulada semana a semana por su equipo clínico;
2. vive un historial de 28 días con esa terapia, del que queda solo lo registrado;
3. con ese historial se ajusta el gemelo del MPC y se arman las calculadoras de la práctica;
4. vive días nuevos (los mismos para todas las estrategias), con:

   * calculadoras: reglas del 500 y del 1800 (o 1500) sin reglas de ejercicio; la habitual
     titulada (y escalada ×0.7 a ×1.3, para trazar su frontera TIR–TBR); la calibrada en el
     gemelo ajustado; y, con pre-bolo, las reglas y la habitual;
   * MPC con el gemelo ajustado y la restricción en el tiempo bajo 70 (límite nominal de 2 a
     16 %, para trazar su frontera; la de 4 % también con pre-bolo);
   * referencia no realizable: el MPC con un gemelo de parámetros exactos.

Con ``--uva`` (fase 2) las personas «reales» son los 10 adultos del simulador UVA/Padova
(:mod:`mpc.uva_padova`): otro modelo, sin ejercicio; el gemelo del MPC sigue siendo Deichmann.

Uso:  python archivo/scripts/mpc_validacion_practica.py [--dias 3] [--personas 2] [--procesos N] [--cache archivo.pkl]
      python archivo/scripts/mpc_validacion_practica.py --uva [--dias 10]
      (``--rapido``: pocas personas y 1 día por tipo de sesión, para probar)
Escribe archivo/experimentos_intermedios/resultados_mpc_practica.md (o ..._uva.md) y archivo/experimentos_intermedios/figuras/practica_*.png (o practica_uva_*.png).
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")  # un proceso por día simulado; numba en un hilo
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")             # el álgebra lineal del ajuste, también en un hilo

import argparse  # noqa: E402
import multiprocessing  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

from mpc.closed_loop import SESSION_LABELS, SESSION_TYPES  # noqa: E402
from mpc.config import MPCConfig  # noqa: E402
from mpc.practice import (EVALUATION_SEED, PracticeSettings, make_persons, practice_day, prepare,  # noqa: E402
                          run_practice_day, scaled, uva_persons)
from mpc.strategies import CalculatorStrategy, MPCStrategy  # noqa: E402
from mpc.virtual_patients import cohort  # noqa: E402
from mpc_evaluation import PREBOLUS, PREBOLUS_LEAD, anaerobic_library, fmt  # noqa: E402
from t1dsim import datasets as ds  # noqa: E402
from t1dsim.metrics import glycemic_metrics  # noqa: E402

DOCS = ROOT / "archivo" / "experimentos_intermedios"
RULES = "reglas 500/1800"
RULES_1500 = "reglas 500/1500"
HABITUAL = "habitual (titulada)"
TWIN_CALC = "calibrada en el gemelo"
CALC_SCALES = (0.7, 0.85, 1.15, 1.3)
MPC_LIMITS = (0.02, 0.04, 0.08, 0.12, 0.16)   # límites nominales: el TBR real resulta menor
MAIN = "MPC (TBR ≤ 4 %)"
ORACLE = "MPC (TBR ≤ 4 %), gemelo exacto"
KEY = (RULES, HABITUAL, TWIN_CALC, MAIN, ORACLE)
CALC_COLUMNS = (RULES, RULES_1500, HABITUAL, TWIN_CALC)

# Datos reales de referencia para el chequeo de realismo (solo agregados):
# HUPA-0027, ventana 1 (81 días válidos; resultados/gemelo_datos_reales/resultados_plataforma.md, secc. 1). El bolo y los
# carbohidratos por día son medianas calculadas con los mismos días (datos locales, no en el repositorio).
REAL_HUPA = {"tir_pct": 87.0, "tbr70_pct": 3.7, "tar180_pct": 10.0, "cv_pct": 30.0, "bolo": 33.0, "carbs": 130.0}


def mpc_name(limit):
    return f"MPC (TBR ≤ {100 * limit:g} %)"


def habitual_name(k):
    return HABITUAL if k == 1.0 else f"habitual × {k:g}"


def strategies(prep):
    """[(nombre, estrategia, anticipación del anuncio de comidas [min])] de una persona."""
    person = prep["person"]
    lib = anaerobic_library(1000 + person.index)
    calcs = prep["calculators"]

    def calc(name, settings, lead=0):
        return (name, CalculatorStrategy(person.patient(settings)), lead)

    def mpc(name, twin, limit, lead=0):
        cfg = MPCConfig(constraint="tbr", tbr70_max=limit, tbr54_max=limit / 4)
        return (name, MPCStrategy(twin, cfg=cfg, anaerobic=lib), lead)

    out = [calc(name, settings) for name, settings in calcs.items()]
    out += [calc(habitual_name(k), scaled(calcs[HABITUAL], k)) for k in CALC_SCALES]
    out += [calc(RULES + PREBOLUS, calcs[RULES], PREBOLUS_LEAD), calc(HABITUAL + PREBOLUS, calcs[HABITUAL], PREBOLUS_LEAD)]
    out += [mpc(mpc_name(limit), prep["twin"], limit) for limit in MPC_LIMITS]
    out.append(mpc(MAIN + PREBOLUS, prep["twin"], 0.04, PREBOLUS_LEAD))
    if prep["oracle"] is not None:
        out.append(mpc(ORACLE, prep["oracle"], 0.04))
    return out


def one_day(task):
    """Un día de una persona con todas las estrategias (en un proceso aparte)."""
    prep, j, stype, day, settings = task
    person = prep["person"]
    seed = EVALUATION_SEED + 1000 * person.index + 10 * j + day
    plan = practice_day(person, stype, seed, settings)
    out = []
    for name, strat, lead in strategies(prep):
        o = run_practice_day(person, strat, plan, settings, announce_lead=lead)
        o.events, o.ac = None, None   # no hacen falta para el reporte
        out.append((person.name, stype, day, name, o))
    return out


def prepare_task(args):
    person, settings = args
    return prepare(person, settings)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=None, help="días evaluados por persona y tipo de sesión (3; 10 con --uva)")
    ap.add_argument("--uva", action="store_true", help="personas del modelo UVA/Padova (fase 2)")
    ap.add_argument("--personas", type=int, default=2, help="personas por paciente base")
    ap.add_argument("--bases", type=int, default=None, help="solo los primeros N pacientes base")
    ap.add_argument("--rapido", action="store_true", help="2 bases, 1 persona, 1 día por tipo (prueba)")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--cache", default=None, help="guarda (o reutiliza) los resultados en este archivo")
    args = ap.parse_args()
    if args.rapido:
        args.dias, args.personas, args.bases = 1, 1, 2
    args.dias = args.dias or (10 if args.uva else 3)
    suffix = "_uva" if args.uva else ""
    settings = PracticeSettings(persons_per_base=args.personas)
    t_start = time.time()
    if args.cache and Path(args.cache).exists():
        with open(args.cache, "rb") as fh:
            preps, runs, elapsed = pickle.load(fh)
        print(f"resultados leídos de {args.cache}")
    else:
        persons = uva_persons()[:args.bases] if args.uva else make_persons(cohort()[:args.bases], settings)
        ctx = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(max_workers=args.procesos, mp_context=ctx) as pool:
            preps = list(pool.map(prepare_task, [(p, settings) for p in persons]))
            print(f"{len(preps)} personas: titulación, historial y gemelo listos ({time.time() - t_start:.0f} s)",
                  flush=True)
            slim = [{"person": pr.person, "calculators": pr.calculators, "twin": pr.twin, "oracle": pr.oracle}
                    for pr in preps]
            tasks = [(s, SESSION_TYPES.index(stype), stype, day, settings) for s in slim
                     for stype in s["person"].sessions for day in range(args.dias)]
            runs = []
            for i, result in enumerate(pool.map(one_day, tasks)):
                runs.extend(result)
                if (i + 1) % 10 == 0:
                    print(f"  {i + 1}/{len(tasks)} días ({time.time() - t_start:.0f} s)", flush=True)
        elapsed = time.time() - t_start
        for pr in preps:   # el historial completo no hace falta para el reporte
            pr.history.days = pr.history.days[:1]
        if args.cache:
            with open(args.cache, "wb") as fh:
                pickle.dump((preps, runs, elapsed), fh)
    write_report(args, settings, preps, runs, elapsed, suffix)
    make_figures(preps, runs, suffix)
    print(f"Listo en {time.time() - t_start:.0f} s")


# ---------------------------------------------------------------------------- análisis
def per_person(runs):
    """{persona: {estrategia: métricas con todos sus días juntos}}."""
    groups = {}
    for person, _, _, strat, out in runs:
        groups.setdefault(person, {}).setdefault(strat, []).append(out)
    return {p: {s: glycemic_metrics(np.concatenate([o.G[:-1] for o in outs])) for s, outs in by.items()}
            for p, by in groups.items()}


def average(table, strat, key):
    return float(np.mean([table[p][strat][key] for p in table]))


def bootstrap_diff(table, a, b, key, n=10_000, seed=0):
    """Media de la diferencia a − b entre personas y su IC 95 % (bootstrap por persona)."""
    d = np.array([table[p][a][key] - table[p][b][key] for p in table])
    rng = np.random.default_rng(seed)
    boot = d[rng.integers(0, d.size, size=(n, d.size))].mean(axis=1)
    return float(d.mean()), float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)), d


def frontier(table, persons=None):
    """Puntos (TBR < 70, TIR) promedio de la calculadora habitual escalada y del MPC."""
    persons = persons or list(table)

    def point(s):
        return (float(np.mean([table[p][s]["tbr70_pct"] for p in persons])),
                float(np.mean([table[p][s]["tir_pct"] for p in persons])))

    calc = sorted([(k, *point(habitual_name(k))) for k in sorted((1.0,) + CALC_SCALES)])
    mpc = [(lim, *point(mpc_name(lim))) for lim in MPC_LIMITS]
    return calc, mpc, point


def tir_at(points, tbr):
    """TIR de una curva (lista de (tbr, tir)) a un TBR dado, interpolando; None si queda fuera."""
    pts = sorted(points)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if tbr < xs[0] or tbr > xs[-1]:
        return None
    return float(np.interp(tbr, xs, ys))


def goals(m):
    return m["tbr70_pct"] <= 4 and m["tbr54_pct"] <= 1 and m["tar180_pct"] <= 25


# ---------------------------------------------------------------------------- reporte
def real_children():
    """Métricas de los dos días reales de cada niño del artículo (agregadas)."""
    out = {}
    for i in range(1, 6):
        days = [ds.patient_day_data(i, d) for d in (1, 2)]
        m = glycemic_metrics(np.concatenate([d.cgm for d in days]))
        m["bolo"] = float(np.mean([sum(u for _, u in d.boluses) for d in days]))
        m["carbs"] = float(np.mean([sum(g for _, g in d.meals) for d in days]))
        out[f"niño {i}"] = m
    return out


def write_report(args, settings, preps, runs, elapsed, suffix=""):
    uva = suffix == "_uva"
    table = per_person(runs)
    persons = [pr.person.name for pr in preps]
    strat_names = list(dict.fromkeys(r[3] for r in runs))
    n_days = len({(r[1], r[2]) for r in runs})
    if uva:
        who = (f"1. **Personas de otro modelo.** Los {len(persons)} adultos del simulador UVA/Padova (versión abierta "
               "*simglucose*, `mpc/uva_padova.py`): el gemelo del MPC sigue siendo el modelo de Deichmann, así que el "
               "planificador no conoce las ecuaciones de la persona. Sin ejercicio (ese modelo no lo tiene). Su sensibilidad "
               f"cambia de un día a otro (±{100 * settings.p3_day_sd:.0f} %) y, con probabilidad "
               f"{100 * settings.hidden_snack_prob:.0f} % al día, comen una colación de "
               f"{settings.hidden_snack_grams[0]:g}–{settings.hidden_snack_grams[1]:g} g que no anuncian ni cubren con "
               "insulina. El CGM es el sensor del mundo de prueba.")
    else:
        who = (f"1. **Personas fijas.** {len(persons)} personas, {settings.persons_per_base} por paciente base: sus p1, p3 y "
               "Gb se sortean una vez alrededor de los del paciente base (±25 % y ±10 mg/dL) y no cambian. Tienen los "
               "efectos del mundo de prueba (glucagón, sensibilidad intradiaria, absorción acelerada por el ejercicio, "
               f"residuo anaeróbico, sensor más ruidoso), sensibilidad que cambia de un día a otro "
               f"(±{100 * settings.p3_day_sd:.0f} %) y, con probabilidad {100 * settings.hidden_snack_prob:.0f} % al día, "
               f"una colación de {settings.hidden_snack_grams[0]:g}–{settings.hidden_snack_grams[1]:g} g que no anuncian "
               "ni cubren con insulina.")
    L = [
        "# Validación del MPC «como en la práctica»" + (": personas del modelo UVA/Padova" if uva else ""),
        "",
        f"> Generado por `scripts/mpc_validacion_practica.py{' --uva' if uva else ''}` ({elapsed / 60:.0f} min). "
        "No editar a mano. Todos los datos son simulados; los datos reales aparecen solo como agregados de referencia.",
        "",
        "**Protocolo** (decisión M27; detalle en `mpc/practice.py` y en `docs/mpc_explicado.md`, secc. 10):",
        "",
        who,
        "2. **Terapia habitual titulada.** Parte de las reglas del 500 y del 1800 con la dosis diaria típica (2 × basal). "
        "Cada semana el equipo clínico mira el CGM: si el tiempo bajo 70 pasa de 4 % (o bajo 54 de 1 %) baja la dosis; si "
        f"no, y el tiempo sobre 180 pasa de 25 %, la sube (×{settings.titration_step:g}; el paso se achica al cambiar de "
        f"sentido; a lo más {settings.titration_weeks} semanas).",
        f"3. **Historial.** {settings.history_days} días con esa terapia. Queda registrado lo que guardaría la plataforma: "
        "CGM, bolos, comidas con el error de la foto y la hora aproximada "
        f"(±{settings.log_time_sd:g} min), rescates, basal y actividad del reloj; las colaciones no anunciadas, no.",
        "4. **Gemelo ajustado.** p1, p3 y Gb salen solo del historial, con el procedimiento del gemelo de HUPA-0027 "
        "(ventanas de 3 días con resorte sobre las comidas; mediana), partiendo de los valores de la población.",
        f"5. **Días evaluados.** {n_days} días nuevos por persona"
        + (" (sin ejercicio)" if uva else f" ({args.dias} por tipo de sesión)") + ", idénticos para todas las estrategias.",
        "",
        "**Estrategias.**",
        "",
        f"- *{RULES}* y *{RULES_1500}*: ICR = 500/TDD y CF = 1800/TDD (o 1500/TDD), con la dosis diaria total del "
        "historial; sin reglas de ejercicio. Es la calculadora que muchas personas usan sin titular.",
        f"- *{HABITUAL}*: la de la terapia habitual (con reducciones de Riddell). Las variantes «habitual × k» "
        "multiplican su dosis por k para trazar su frontera TIR–TBR.",
        f"- *{TWIN_CALC}*: ICR y CF elegidos en el gemelo ajustado (máximo TIR con TBR ≤ 4 %), con Riddell.",
        "- *MPC (TBR ≤ x %)*: el MPC con el gemelo ajustado y la restricción en el tiempo esperado bajo 70 (y bajo 54 "
        "≤ x/4 %). x es un límite **nominal**: el gemelo no conoce todo lo que protege a la persona, así que el tiempo "
        "bajo 70 que resulta es menor.",
    ]
    if ORACLE in strat_names:
        L.append(f"- *{ORACLE}*: referencia no realizable; mide cuánto cuesta el error del ajuste.")
    L += [f"- «{PREBOLUS.strip(', ')}»: comidas anunciadas {PREBOLUS_LEAD} min antes de comer.", ""]

    # 1. Realismo
    if uva:
        L += ["## 1. ¿Se parecen a sus valores clínicos de referencia?", "",
              "Historial simulado con la terapia habitual titulada, contra la tabla clínica de cada adulto en simglucose "
              "(CR, CF y dosis diaria total, TDI).", "",
              "| Persona | TIR [%] | TBR < 70 [%] | TAR > 180 [%] | CV [%] | TDD [U/día] | TDI de la tabla | ICR titulado | CR de la tabla | CF titulado | CF de la tabla |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for pr in preps:
            m, q, c = pr.history.metrics, pr.person.base.info["quest"], pr.calculators[HABITUAL]
            L.append(f"| {pr.person.name} | {m['tir_pct']:.0f} | {m['tbr70_pct']:.1f} | {m['tar180_pct']:.0f} | "
                     f"{m['cv_pct']:.0f} | {pr.history.tdd:.0f} | {q['TDI']:.0f} | {c.icr:.1f} | {q['CR']:g} | {c.cf:.0f} | "
                     f"{q['CF']:.0f} |")
    else:
        children = real_children()
        L += ["## 1. ¿Se parecen las personas simuladas a las reales?", "",
              "Historial simulado (con la terapia habitual titulada; promedio de las personas de cada paciente base) contra "
              "los datos reales del paciente base. Niños: los 2 días del artículo (muy pocos para comparar con precisión). "
              "HUPA-0027: 81 días válidos de la plataforma.", "",
              "| Paciente base | Datos | TIR [%] | TBR < 70 [%] | TAR > 180 [%] | CV [%] | Bolo [U/día] | Comidas anotadas [g/día] | g por U de bolo |",
              "|---|---|---|---|---|---|---|---|---|"]
        for base in dict.fromkeys(pr.person.base.name for pr in preps):
            mine = [pr for pr in preps if pr.person.base.name == base]
            sim = {k: np.mean([pr.history.metrics[k] for pr in mine]) for k in ("tir_pct", "tbr70_pct", "tar180_pct", "cv_pct")}
            bolo = np.mean([pr.history.bolus_per_day for pr in mine])
            carbs = np.mean([pr.history.carbs_per_day for pr in mine])
            L.append(f"| {base} | simulado | {sim['tir_pct']:.0f} | {sim['tbr70_pct']:.1f} | {sim['tar180_pct']:.0f} | "
                     f"{sim['cv_pct']:.0f} | {bolo:.0f} | {carbs:.0f} | {carbs / bolo:.1f} |")
            real = REAL_HUPA if base == "HUPA-0027" else children.get(base)
            if real:
                L.append(f"| {base} | real | {real['tir_pct']:.0f} | {real['tbr70_pct']:.1f} | {real['tar180_pct']:.0f} | "
                         f"{real['cv_pct']:.0f} | {real['bolo']:.0f} | {real['carbs']:.0f} | {real['carbs'] / real['bolo']:.1f} |")

    # 2. Titulación y calculadoras
    L += ["", "## 2. Terapia habitual y calculadoras de cada persona", "",
          "Semanas de titulación, factor final sobre las reglas iniciales, y el ICR [g/U] / CF [mg/dL/U] de cada "
          "calculadora. TDD: dosis diaria total del historial (basal + bolos).", "",
          "| Persona | Semanas | Factor final | Habitual | Reglas 500/1800 | TDD [U/día] | Calibrada en el gemelo |"
          + ("" if uva else " Calibrada en el gemelo exacto |"),
          "|---|---|---|---|---|---|---|" + ("" if uva else "---|")]
    for pr in preps:
        c = pr.calculators
        factor = 500.0 / (2.0 * pr.person.base.basal_u_per_day) / c[HABITUAL].icr
        row = (f"| {pr.person.name} | {len(pr.visits)} | {factor:.2f} | {c[HABITUAL].icr:.1f} / {c[HABITUAL].cf:.0f} | "
               f"{c[RULES].icr:.1f} / {c[RULES].cf:.0f} | {pr.history.tdd:.0f} | {c[TWIN_CALC].icr:.1f} / {c[TWIN_CALC].cf:.0f} |")
        if pr.oracle is not None:
            row += f" {pr.oracle.calc.icr:.1f} / {pr.oracle.calc.cf:.0f} |"
        L.append(row)

    # 3. Gemelo
    if uva:
        L += ["", "## 3. El gemelo ajustado", "",
              "La persona no es del modelo de Deichmann: no hay p1, p3 ni Gb «verdaderos». Se muestran los ajustados y la "
              "glucosa basal del adulto en su modelo como referencia.", "",
              "| Persona | p1 ajustado | p3 ajustado | Gb ajustado | Glucosa basal UVA/Padova | RMSD del ajuste [mg/dL] |",
              "|---|---|---|---|---|---|"]
        for pr in preps:
            f = pr.fit
            L.append(f"| {pr.person.name} | {f['p1']:.2g} | {f['p3']:.2e} | {f['Gb']:.0f} | {pr.person.uva['Gb']:.0f} | "
                     f"{f['rmsd']:.1f} |")
    else:
        L += ["", "## 3. ¿Cuánto se equivoca el gemelo ajustado?", "",
              "| Persona | p1 verdadero | p1 ajustado | p3 verdadero | p3 ajustado (razón) | Gb verdadero | Gb ajustado | RMSD del ajuste [mg/dL] |",
              "|---|---|---|---|---|---|---|---|"]
        ratios, gb_err = [], []
        for pr in preps:
            t, f = pr.person.truth, pr.fit
            ratios.append(f["p3"] / t["p3"])
            gb_err.append(f["Gb"] - t["Gb"])
            L.append(f"| {pr.person.name} | {t['p1']:.2g} | {f['p1']:.2g} | {t['p3']:.2e} | {f['p3']:.2e} "
                     f"({f['p3'] / t['p3']:.2f}) | {t['Gb']:.0f} | {f['Gb']:.0f} | {f['rmsd']:.1f} |")
        L += ["", f"Razón p3 ajustado / verdadero: mediana {np.median(ratios):.2f} (rango {min(ratios):.2f}–{max(ratios):.2f}). "
              f"Error de Gb: mediana {np.median(gb_err):+.0f} mg/dL (rango {min(gb_err):+.0f} a {max(gb_err):+.0f}). "
              "Un p3 ajustado mayor que el verdadero hace al gemelo más prudente (cree que la insulina baja más la glucosa); "
              "un Gb ajustado menor también (cree que la glucosa tiende a bajar sola)."]

    # 4. Promedios
    L += ["", "## 4. Resultado por estrategia (promedio de las personas)", "",
          "| Estrategia | TIR [%] | TBR < 70 [%] (máx. por persona) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | Insulina rápida [U/día] | Carbohidratos extra [g/día] |",
          "|---|---|---|---|---|---|---|---|"]
    outs = {s: [r[4] for r in runs if r[3] == s] for s in strat_names}
    for s in strat_names:
        mx = max(table[p][s]["tbr70_pct"] for p in persons)
        L.append(f"| {s} | {average(table, s, 'tir_pct'):.1f} | {average(table, s, 'tbr70_pct'):.2f} ({mx:.1f}) | "
                 f"{average(table, s, 'tbr54_pct'):.2f} | {average(table, s, 'tar180_pct'):.1f} | "
                 f"{average(table, s, 'tar250_pct'):.1f} | {np.mean([o.insulin_bolus for o in outs[s]]):.1f} | "
                 f"{np.mean([o.carbs_extra for o in outs[s]]):.0f} |")

    # 5. Diferencias pareadas
    L += ["", "## 5. El MPC contra cada calculadora (diferencias pareadas)", "",
          f"Diferencia por persona (MPC − calculadora) con los mismos días; media e IC 95 % por bootstrap sobre las "
          f"{len(persons)} personas. «Gana» = más TIR y no más tiempo bajo 70.", "",
          "| MPC | contra | Δ TIR [puntos] | Δ TBR < 70 [puntos] | Δ TAR > 180 [puntos] | Personas en que gana |",
          "|---|---|---|---|---|---|"]
    pairs = [(MAIN, RULES), (MAIN, RULES_1500), (MAIN, HABITUAL), (MAIN, TWIN_CALC),
             (MAIN + PREBOLUS, RULES + PREBOLUS), (MAIN + PREBOLUS, HABITUAL + PREBOLUS), (ORACLE, HABITUAL),
             (mpc_name(0.08), RULES), (mpc_name(0.08), HABITUAL), (mpc_name(0.12), HABITUAL)]
    for a, b in pairs:
        if a not in strat_names or b not in strat_names:
            continue
        cells = []
        for key in ("tir_pct", "tbr70_pct", "tar180_pct"):
            m, lo, hi, _ = bootstrap_diff(table, a, b, key)
            cells.append(f"{m:+.1f} ({lo:+.1f} a {hi:+.1f})")
        wins = sum(table[p][a]["tir_pct"] > table[p][b]["tir_pct"] and
                   table[p][a]["tbr70_pct"] <= table[p][b]["tbr70_pct"] + 1e-9 for p in persons)
        L.append(f"| {a} | {b} | " + " | ".join(cells) + f" | {wins} de {len(persons)} |")

    # 6. Criterio del Informe
    L += ["", "## 6. Criterio de éxito del Informe (5.4), por persona", "",
          "Metas clínicas (TBR < 70 ≤ 4 %, < 54 ≤ 1 %, TAR > 180 ≤ 25 %) y, frente a cada calculadora, más TIR sin más "
          "tiempo bajo 70.", "",
          "| Persona | Metas: reglas | Metas: habitual | Metas: MPC | MPC cumple vs reglas | MPC cumple vs habitual | MPC cumple vs calibrada en el gemelo |",
          "|---|---|---|---|---|---|---|"]
    count = {RULES: 0, HABITUAL: 0, TWIN_CALC: 0}
    meet = {RULES: 0, HABITUAL: 0, MAIN: 0}
    for p in persons:
        t = table[p]
        cells = []
        for b in (RULES, HABITUAL, TWIN_CALC):
            ok = goals(t[MAIN]) and t[MAIN]["tir_pct"] > t[b]["tir_pct"] and t[MAIN]["tbr70_pct"] <= t[b]["tbr70_pct"] + 1e-9
            count[b] += ok
            cells.append("sí" if ok else "no")
        for s in meet:
            meet[s] += goals(t[s])
        L.append(f"| {p} | {'sí' if goals(t[RULES]) else 'no'} | {'sí' if goals(t[HABITUAL]) else 'no'} | "
                 f"{'sí' if goals(t[MAIN]) else 'no'} | " + " | ".join(cells) + " |")
    L += ["", f"Metas clínicas: reglas {meet[RULES]} de {len(persons)}; habitual {meet[HABITUAL]}; MPC {meet[MAIN]}. "
          f"Criterio completo del MPC: contra las reglas {count[RULES]} de {len(persons)}; contra la habitual "
          f"{count[HABITUAL]}; contra la calibrada en el gemelo {count[TWIN_CALC]}."]

    # 7. Frontera
    calc_pts, mpc_pts, point = frontier(table, persons)
    L += ["", "## 7. Frontera TIR–TBR (promedio de las personas)", "",
          "¿Cuánto TIR da cada estrategia para un mismo tiempo bajo 70? La calculadora habitual se escala (×k en la dosis) y "
          "el MPC cambia su límite de TBR.", "",
          "| Curva | Punto | TBR < 70 [%] | TIR [%] | TIR de la otra curva al mismo TBR [%] |", "|---|---|---|---|---|"]
    for k, tbr, tir in calc_pts:
        other = tir_at([(x, y) for _, x, y in mpc_pts], tbr)
        L.append(f"| calculadora habitual | ×{k:g} | {tbr:.2f} | {tir:.1f} | {fmt(other) if other is not None else 'fuera de rango'} |")
    for lim, tbr, tir in mpc_pts:
        other = tir_at([(x, y) for _, x, y in calc_pts], tbr)
        L.append(f"| MPC | TBR ≤ {100 * lim:g} % | {tbr:.2f} | {tir:.1f} | {fmt(other) if other is not None else 'fuera de rango'} |")
    for s in (RULES, RULES_1500, TWIN_CALC, ORACLE, RULES + PREBOLUS, HABITUAL + PREBOLUS, MAIN + PREBOLUS):
        if s in strat_names:
            tbr, tir = point(s)
            L.append(f"| punto suelto | {s} | {tbr:.2f} | {tir:.1f} | — |")
    L += ["", "**¿Qué MPC le gana a cada calculadora?** Personas en que el MPC da más TIR sin más tiempo bajo 70, y la "
          "diferencia media de TIR y de tiempo bajo 70 (MPC − calculadora), con el mismo límite para todas las personas.", "",
          "| MPC | " + " | ".join(CALC_COLUMNS) + " |", "|---|" + "---|" * len(CALC_COLUMNS)]
    for lim in MPC_LIMITS:
        a = mpc_name(lim)
        cells = []
        for b in CALC_COLUMNS:
            wins = sum(table[p][a]["tir_pct"] > table[p][b]["tir_pct"] and
                       table[p][a]["tbr70_pct"] <= table[p][b]["tbr70_pct"] + 1e-9 for p in persons)
            dtir = average(table, a, "tir_pct") - average(table, b, "tir_pct")
            dtbr = average(table, a, "tbr70_pct") - average(table, b, "tbr70_pct")
            cells.append(f"{wins} de {len(persons)} ({dtir:+.1f}; {dtbr:+.1f})")
        L.append(f"| {a} | " + " | ".join(cells) + " |")
    L += ["", f"![Frontera](figuras/practica{suffix}_frontera.png)", "", f"![Por persona](figuras/practica{suffix}_personas.png)"]

    # 8. Por persona
    L += ["", "## 8. Por persona (estrategias principales)", "",
          "| Persona | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | CV [%] |",
          "|---|---|---|---|---|---|---|---|"]
    key = [s for s in KEY if s in strat_names]
    for p in persons:
        for s in key:
            m = table[p][s]
            L.append(f"| {p} | {s} | {m['tir_pct']:.1f} | {m['tbr70_pct']:.1f} | {m['tbr54_pct']:.1f} | "
                     f"{m['tar180_pct']:.1f} | {m['tar250_pct']:.1f} | {m['cv_pct']:.0f} |")

    # 9. Por tipo de sesión
    L += ["", "## 9. Por tipo de sesión (todas las personas juntas)", "",
          "| Tipo de sesión | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] |", "|---|---|---|---|---|---|"]
    for stype in dict.fromkeys(r[1] for r in runs):
        for s in key:
            sel = [r[4] for r in runs if r[1] == stype and r[3] == s]
            if not sel:
                continue
            m = glycemic_metrics(np.concatenate([o.G[:-1] for o in sel]))
            L.append(f"| {SESSION_LABELS[stype]} | {s} | {m['tir_pct']:.1f} | {m['tbr70_pct']:.1f} | {m['tbr54_pct']:.1f} | "
                     f"{m['tar180_pct']:.1f} |")

    # 10. Cómo decide
    L += ["", "## 10. Cómo decide el MPC", "",
          "| Estrategia | Decisiones/día | Certificadas [%] | Tiempo por decisión: mediana / p95 / máx [s] |", "|---|---|---|---|"]
    for s in strat_names:
        if not s.startswith("MPC"):
            continue
        decs = [d for o in outs[s] for d in o.decisions]
        secs = np.array([d["segundos"] for d in decs])
        L.append(f"| {s} | {len(decs) / len(outs[s]):.0f} | {100 * np.mean([d['certificada'] for d in decs]):.0f} | "
                 f"{np.median(secs):.2f} / {np.percentile(secs, 95):.2f} / {secs.max():.2f} |")
    L.append("")
    doc = DOCS / f"resultados_mpc_practica{suffix}.md"
    doc.write_text("\n".join(L), encoding="utf-8")
    print(f"  {doc.relative_to(ROOT)}")


# ---------------------------------------------------------------------------- figuras
def make_figures(preps, runs, suffix=""):
    import matplotlib.pyplot as plt
    import _style
    _style.FIG_DIR = ROOT / "archivo" / "experimentos_intermedios" / "figuras"
    from _style import AQUA, BLUE, INK2, ORANGE, REF, REF_DARK, save, setup

    setup()
    table = per_person(runs)
    persons = [pr.person.name for pr in preps]
    calc_pts, mpc_pts, point = frontier(table, persons)

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    cx, cy = [p[1] for p in calc_pts], [p[2] for p in calc_pts]
    mx, my = [p[1] for p in mpc_pts], [p[2] for p in mpc_pts]
    ax.axvspan(4, max(cx + mx + [5]) + 0.5, color="#f6e3dc", lw=0, zorder=0)
    ax.plot(cx, cy, "-o", color=REF_DARK, ms=6, label="calculadora habitual (dosis ×0,7 a ×1,3)", zorder=3)
    limits = ", ".join(f"{100 * lim:g}" for lim in MPC_LIMITS)
    ax.plot(mx, my, "-o", color=ORANGE, ms=6, label=f"MPC con gemelo ajustado (límite nominal {limits} %)", zorder=3)
    for k, x, y in calc_pts:
        ax.annotate(f"×{k:g}", (x, y), textcoords="offset points", xytext=(5, -10), fontsize=7, color=INK2)
    for lim, x, y in mpc_pts:
        ax.annotate(f"≤ {100 * lim:g} %", (x, y), textcoords="offset points", xytext=(5, 4), fontsize=7, color=INK2)
    singles = [(RULES, REF, "s", "reglas 500/1800"), (RULES_1500, REF, "D", "reglas 500/1500"),
               (TWIN_CALC, AQUA, "^", "calculadora calibrada en el gemelo"),
               (ORACLE, ORANGE, "*", "MPC con gemelo exacto (referencia)")]
    for s, color, marker, label in singles:
        if s not in table[persons[0]]:
            continue
        x, y = point(s)
        ax.plot([x], [y], marker, color=color, ms=9 if marker == "*" else 7, label=label, zorder=4,
                markeredgecolor="white", markeredgewidth=1)
    ax.set_xlabel("tiempo bajo 70 mg/dL [%] (zona sombreada: sobre la meta de 4 %)")
    ax.set_ylabel("tiempo en rango 70–180 [%]")
    ax.set_title("Frontera TIR–TBR, promedio de las personas (arriba a la izquierda es mejor)")
    ax.set_xlim(left=0)
    ax.legend(loc="lower right", fontsize=7)
    fig.tight_layout()
    save(fig, f"practica{suffix}_frontera.png")

    extra = {}
    for person, _, _, strat, out in runs:
        extra.setdefault((person, strat), []).append(out.carbs_extra)
    fig, axes = plt.subplots(1, 3, figsize=(12, 1.2 + 0.32 * len(persons)), sharey=True)
    y = np.arange(len(persons))
    series = ((MAIN, BLUE, "MPC, límite nominal 4 %"), (mpc_name(0.08), ORANGE, "MPC, límite nominal 8 %"))
    panels = (("tir_pct", "Δ tiempo en rango [puntos]"), ("tbr70_pct", "Δ tiempo bajo 70 [puntos]"),
              ("carbs", "Δ carbohidratos extra [g/día]"))
    for ax, (key, title) in zip(axes, panels):
        ax.axvline(0, color=REF, lw=1)
        for off, (a, color, label) in zip((-0.15, 0.15), series):
            if key == "carbs":
                d = [np.mean(extra[(p, a)]) - np.mean(extra[(p, HABITUAL)]) for p in persons]
            else:
                d = [table[p][a][key] - table[p][HABITUAL][key] for p in persons]
            ax.plot(d, y + off, "o", color=color, ms=7, label=label, markeredgecolor="white", markeredgewidth=1)
        ax.set_title(title)
        ax.set_yticks(y)
        ax.set_yticklabels(persons)
        ax.invert_yaxis()
    axes[0].legend(loc="lower right", fontsize=7)
    fig.suptitle("MPC con el gemelo ajustado menos la calculadora habitual (titulada), persona por persona",
                 fontsize=9, fontweight="bold")
    fig.tight_layout()
    save(fig, f"practica{suffix}_personas.png")


if __name__ == "__main__":
    main()
