"""R1 · Replay con datos reales de la plataforma dm1lab.cl: Deichmann, UVA/Padova y mGIPsim (pruebas finales).

Pregunta (``archivo/planes_y_bitacoras/pruebas_finales/PLAN.md``, sección R1): ¿cuál de los tres modelos reproduce mejor la glucosa de personas
reales con lo que ellas registraron (comidas, insulina, ejercicio)?

Para cada persona autorizada en la plataforma y cada día de prueba:

1. **Ventana de ajuste**: los días válidos de los 14 días anteriores (al menos ``--min-dias``). El día de prueba
   nunca entra en su ajuste.
   * Deichmann: ``fit_days`` con p1, p3, Gb y una absorción común (``PREDICTION_SETTINGS``, como
     ``scripts/gemelo/hupa_pronostico.py``).
   * UVA/Padova y mGIPsim: 4 parámetros comunes desde la persona virtual con la basal más parecida
     (:mod:`mpc.replay_real`).
   * UVA/Padova no tiene ejercicio: su ventana y sus días de prueba son **solo días sin sesión y sin sesión en los
     dos días anteriores**.
2. **Replay del día completo**: el modelo simula el día desde el equilibrio con la primera lectura, sin mirar más
   el CGM.
3. **Pronóstico** a 30, 60, 120 y 240 min desde una lectura cada 30 min, corrigiendo solo el **nivel** con la
   lectura del origen, igual en los tres modelos. Se compara con la persistencia en los mismos orígenes. Como
   referencia se agrega el pronóstico que usa el MPC (Deichmann + filtro de Kalman, D11).
4. Los errores se separan por **tramo**: después de una comida (0–3 h), después de un bolo de corrección sin comida
   (0–3 h), noche (0–6 h sin comida en las 4 h previas) y ejercicio (desde el inicio de la sesión hasta 4 h después
   del final).

**Frecuencia cardíaca de HUPA-UCM.** La plataforma no la tiene. Se toma del conjunto público (Mendeley Data,
doi 10.17632/3hbcscwz44.1, CC BY 4.0) en ``datos_locales/``, por día local, y se detectan las sesiones con la regla
de :mod:`t1dsim.data.hupa` (FC de reserva ≥ 50 % por ≥ 20 min). Solo la FC: glucosa, comidas e insulina son las de la
plataforma (comprobado: en los minutos comunes la glucosa coincide y comidas y bolos difieren ≈ 5 min, la grilla del
CSV). En los días de cambio de hora con sesiones no se une la FC y el día queda fuera.

Privacidad: los datos descargados y los resultados por día quedan en ``datos_locales/`` (fuera de git). Al
repositorio llegan solo agregados por persona (``resultados/gemelo_datos_reales/replay_real/<código>.json``) y el informe
``resultados/gemelo_datos_reales/resultados_replay_real.md``.

Uso (credenciales en el entorno, ver ``t1dsim/data/mcp_client.py``)::

    python scripts/gemelo/replay_real.py --procesos 4
    python scripts/gemelo/replay_real.py --solo-reporte
"""

import argparse
import json
import multiprocessing
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc.config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D  # noqa: E402
from mpc.forecast import ukf_forecast  # noqa: E402
from mpc.replay_real import DayInputs, fit_external, nearest_virtual  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, FitSettings, fit_days  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original  # noqa: E402
from t1dsim.validation import horizon_forecast, predict_day  # noqa: E402

HORIZONS = (30, 60, 120, 240)
EVERY = 30
MODELS = ("deichmann", "uva", "mgipsim", "persistencia")
STRATA = ("todo", "comida", "correccion", "noche", "ejercicio")
CACHE = ROOT / "datos_locales" / "plataforma"
DAY_OUT = ROOT / "datos_locales" / "replay_real"          # resultados por día: fuera de git
OUT = ROOT / "resultados" / "gemelo_datos_reales" / "replay_real"
DOC = ROOT / "resultados" / "gemelo_datos_reales" / "resultados_replay_real.md"
AFTER_MEAL, AFTER_BOLUS, AFTER_SESSION, NIGHT_END, NIGHT_QUIET = 180, 180, 240, 360, 240


# ============================================================================ datos
def load_person(client, code, patient):
    """Días de la plataforma; para HUPA, con la FC del conjunto público unida por día local."""
    from t1dsim.data import hupa
    from t1dsim.data.platform import PlatformSource, build_days

    src = PlatformSource(client, cache_dir=CACHE)
    days = build_days(src, code, patient["primer_dia"], patient["ultimo_dia"])
    hr_note = "plataforma (actividades con FC)"
    if code.startswith("HUPA-"):
        folder = ROOT / hupa.DEFAULT_DIR
        if not hupa.file_of(code, folder).exists():
            hr_note = "sin FC (no está el CSV de HUPA-UCM)"
        else:
            csv = {d.info["dia"]: d for d in hupa.build_days(code, folder, hupa.HupaOptions(exercise=True))}
            joined = dst_out = 0
            for d in days:
                c = csv.get(d.info["dia"])
                if c is None:
                    d.info["fc"] = False
                    continue
                if d.n_minutes != c.n_minutes:          # cambio de hora: solo se une si no hay sesiones
                    if c.sessions:
                        d.valid, dst_out = False, dst_out + 1
                        d.info["motivo"] = (d.info["motivo"] + "; " if d.info["motivo"] else "") + "cambio de hora con sesión"
                    d.info["fc"] = not c.sessions
                    continue
                d.ac, d.sessions = c.ac.copy(), list(c.sessions)
                d.info["fc"] = True
                joined += 1
            hr_note = f"conjunto público HUPA-UCM (FC del Fitbit) unida en {joined} días; {dst_out} días fuera por cambio de hora"
    return days, hr_note


def flag_free(days):
    """Marca ``libre``: sin sesión ese día ni en los dos días calendario anteriores."""
    for i, d in enumerate(days):
        d.info["libre"] = all(not days[j].sessions for j in range(max(0, i - 2), i + 1))


def window_of(days, i, only_free=False):
    sel = days[max(0, i - PREDICTION_WINDOW_DAYS):i]
    return [d for d in sel if d.valid and (not only_free or d.info.get("libre"))]


def test_days(days, min_days, max_days, max_ex):
    """Días de prueba: válidos con al menos ``min_days`` válidos en los 14 previos. Hasta ``max_days`` repartidos,
    y hasta ``max_ex`` días con sesión más, repartidos."""
    ok = [i for i in range(1, len(days)) if days[i].valid and len(window_of(days, i)) >= min_days]

    def spread(idx, k):
        return idx if len(idx) <= k else [idx[int(round(j))] for j in np.linspace(0, len(idx) - 1, k)]

    chosen = set(spread(ok, max_days))
    ex = [i for i in ok if days[i].sessions and i not in chosen]
    chosen |= set(spread(ex, max_ex))
    return sorted(chosen)


# ============================================================================ tramos
def strata_masks(day, t):
    """{tramo: máscara booleana} para los minutos ``t`` (objetivo del pronóstico o lectura del replay)."""
    t = np.asarray(t, dtype=float)
    meals = np.array([m for m, _ in day.meals], dtype=float)
    bol = np.array([b for b, _ in day.boluses], dtype=float)
    after = lambda ev, w: np.zeros(t.shape, bool) if ev.size == 0 else np.any(  # noqa: E731
        (t[:, None] >= ev[None, :]) & (t[:, None] <= ev[None, :] + w), axis=1)
    corr = np.array([b for b in bol if meals.size == 0 or np.min(np.abs(meals - b)) > 60], dtype=float)
    ex = np.zeros(t.shape, bool)
    for a, b, _ in day.sessions:
        ex |= (t >= a) & (t <= b + AFTER_SESSION)
    tod = t  # los días empiezan a medianoche local
    night = (tod < NIGHT_END) & ~after(meals, NIGHT_QUIET)
    return {"todo": np.ones(t.shape, bool), "comida": after(meals, AFTER_MEAL), "correccion": after(corr, AFTER_BOLUS),
            "noche": night, "ejercicio": ex}


def accumulate(day, t, pred, obs):
    """{tramo: [suma de cuadrados, n, suma de errores (modelo − CGM)]}."""
    t, pred, obs = (np.asarray(x, dtype=float) for x in (t, pred, obs))
    ok = np.isfinite(pred) & np.isfinite(obs)
    err = pred - obs
    out = {}
    for name, mask in strata_masks(day, t).items():
        m = mask & ok
        out[name] = [float(np.sum(err[m] ** 2)), int(m.sum()), float(np.sum(err[m]))]
    return out


# ============================================================================ un día de prueba
def _job(job):
    code, idx, target, window, window_free, virtual, n_starts = job
    t0 = time.time()
    rec = {"codigo": code, "dia": target.info["dia"], "libre": bool(target.info.get("libre")),
           "sesiones": len(target.sessions), "replay": {}, "pron": {}, "ajuste": {}}

    # ---------------------------------------------------------------- Deichmann
    settings = FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": n_starts})
    multi = fit_days(window, load_original("T1D-V1"), settings, share_meals=True, share_Gb=True)
    fit = multi.days[-1]
    f, tau = multi.shared("f", DEFAULT_MEAL_F), multi.shared("tau", DEFAULT_MEAL_TAU)
    rec["ajuste"]["deichmann"] = {"rmsd": float(multi.rmsd), "dias": len(window), "p1": float(fit.params["p1"]),
                                  "p3": float(fit.params["p3"]), "Gb": float(fit.params["Gb"]), "f": float(f),
                                  "tau": float(tau)}
    rp = predict_day(target, fit.params, f, tau)
    rec["replay"]["deichmann"] = accumulate(target, target.cgm_t, rp.model_at_cgm, target.cgm)
    hf = horizon_forecast(target, fit.params, f, tau, horizons=HORIZONS, every=EVERY, trend_decay=None)
    rec["gmax"] = {"deichmann": _nanmax([np.nanmax(rp.G)] + [np.nanmax(hf.pairs[h][0]) if len(hf.pairs[h][0]) else
                                                              np.nan for h in HORIZONS])}
    origins = [int(o) for o in hf.origins]
    cgm_at = dict(zip(np.asarray(target.cgm_t, int).tolist(), np.asarray(target.cgm, float).tolist()))
    rec["pron"]["deichmann"], rec["pron"]["persistencia"] = {}, {}
    for h in HORIZONS:
        tt = [o + h for o in origins if (o + h) in cgm_at]
        pred, obs = hf.pairs[h]
        rec["pron"]["deichmann"][str(h)] = accumulate(target, tt, pred, obs)
        rec["pron"]["persistencia"][str(h)] = accumulate(target, tt, [cgm_at[o] for o in origins if (o + h) in cgm_at],
                                                         [cgm_at[x] for x in tt])
    # referencia: el pronóstico del MPC (filtro de Kalman, D11); su propio día anterior como estado inicial
    x0 = fit.x_end if _consecutive(window[-1], target) else None
    uk = ukf_forecast(target, fit.params, f, tau, settings=PLATFORM_15MIN, horizons=HORIZONS, x0=x0,
                      tau_d=PLATFORM_15MIN_TAU_D)
    rec["gmax"]["deichmann_ukf"] = _nanmax([np.nanmax(uk.pairs[h][0]) if len(uk.pairs[h][0]) else np.nan
                                            for h in HORIZONS])
    rec["pron"]["deichmann_ukf"] = {str(h): [float(np.sum((np.array(uk.pairs[h][0]) - np.array(uk.pairs[h][1])) ** 2)),
                                             len(uk.pairs[h][0])] for h in HORIZONS}

    # ---------------------------------------------------------------- UVA/Padova y mGIPsim
    inputs = DayInputs.from_day(target)
    for kind, win in (("mgipsim", window), ("uva", window_free)):
        if kind == "uva" and (not rec["libre"] or win is None):
            continue
        ef = fit_external(kind, virtual[kind], [DayInputs.from_day(d) for d in win], n_starts=n_starts)
        rec["ajuste"][kind] = {"rmsd": ef.rmsd, "dias": ef.n_days, "nfev": ef.nfev, **ef.model.values}
        r, gmax = ef.model.replay(inputs, with_max=True)
        if r is not None:
            rec["replay"][kind] = accumulate(target, target.cgm_t, r, target.cgm)
        fc = ef.model.forecast(inputs, origins, HORIZONS)
        rec["pron"][kind] = {str(h): accumulate(target, *fc[h]) for h in HORIZONS}
        rec["gmax"][kind] = _nanmax([gmax] + [max(fc[h][1]) if fc[h][1] else np.nan for h in HORIZONS])
    rec["segundos"] = time.time() - t0
    return rec


def _nanmax(values):
    v = np.asarray(values, dtype=float)
    return float(np.nanmax(v)) if np.isfinite(v).any() else float("nan")


DIVERGE_MGDL = 600.0   # glucosa del modelo físicamente imposible: el día se reporta aparte


def diverged(rec):
    """Modelos cuya glucosa (replay o pronóstico) pasó de ``DIVERGE_MGDL`` ese día."""
    return [m for m, g in rec.get("gmax", {}).items() if np.isfinite(g) and g > DIVERGE_MGDL]


def _consecutive(prev, day):
    from datetime import date
    return (date.fromisoformat(day.info["dia"]) - date.fromisoformat(prev.info["dia"])).days == 1


# ============================================================================ agregados
def add(acc, part):
    for k, v in part.items():
        if isinstance(v, dict):
            add(acc.setdefault(k, {}), v)
        else:
            cur = acc.get(k)
            acc[k] = list(v) if cur is None else [a + b for a, b in zip(cur, v)]


def summarize_person(code, records, info):
    """Agregado por persona (sin datos por día): sumas de cuadrados y n por modelo, tramo y horizonte."""
    out_div = {}
    for r in records:
        for m in diverged(r):
            out_div.setdefault(m, []).append({"sesiones": r["sesiones"], "libre": r["libre"]})
    records = [r for r in records if not diverged(r)]     # comparación pareada: sin los días que divergen
    out = {"codigo": code, **info, "dias_prueba": len(records),
           "dias_divergentes": {m: len(v) for m, v in out_div.items()},
           "dias_divergentes_con_sesion": {m: sum(x["sesiones"] > 0 for x in v) for m, v in out_div.items()},
           "dias_prueba_libres": sum(r["libre"] for r in records),
           "dias_prueba_con_sesion": sum(r["sesiones"] > 0 for r in records)}
    for subset, keep in (("todos", lambda r: True), ("libres", lambda r: r["libre"]),
                         ("con_sesion", lambda r: r["sesiones"] > 0)):
        sel = [r for r in records if keep(r)]
        # «comunes»: días de prueba en que todos los modelos de ese subconjunto se evaluaron
        acc = {"replay": {}, "pron": {}}
        for r in sel:
            add(acc["replay"], r["replay"])
            add(acc["pron"], r["pron"])
        out[subset] = acc
    params = {}
    for model in ("deichmann", "uva", "mgipsim"):
        rows = [r["ajuste"][model] for r in records if model in r["ajuste"]]
        if rows:
            params[model] = {k: float(np.median([x[k] for x in rows])) for k in rows[0] if isinstance(rows[0][k], (int, float))}
    out["ajuste_mediana"] = params
    return out


# ============================================================================ informe
def rmsd_of(cell):
    return float(np.sqrt(cell[0] / cell[1])) if cell and cell[1] else float("nan")


def bias_of(cell):
    return float(cell[2] / cell[1]) if cell and len(cell) > 2 and cell[1] else float("nan")


def fmt(x, nd=1):
    return "—" if not np.isfinite(x) else f"{x:.{nd}f}"


def report():
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(OUT.glob("*.json"))]
    rows = [r for r in rows if r.get("dias_prueba")]
    L = ["# Replay con datos reales: Deichmann, UVA/Padova y mGIPsim (R1)", "",
         "Generado por `scripts/gemelo/replay_real.py` (`archivo/planes_y_bitacoras/pruebas_finales/PLAN.md`, sección R1) con las personas autorizadas "
         "para uso con IA en la plataforma dm1lab.cl. Todo es error de **predicción**: cada día de prueba se predice "
         "con parámetros ajustados solo con los 14 días anteriores. Error típico en mg/dL (RMSD; menor es mejor). "
         "Solo resultados agregados: ninguna serie de ninguna persona.", "",
         "## Cómo se comparan los modelos", "",
         "- **Deichmann** (el gemelo del MPC): p1, p3, Gb y una absorción común a la ventana (`fit_days`, como "
         "`scripts/gemelo/hupa_pronostico.py`).",
         "- **UVA/Padova** (simglucose 2008) y **mGIPsim** (Hovorka extendido): desde la persona virtual adulta con la "
         "basal diaria más parecida se ajustan 4 parámetros comunes a la ventana: escala de la sensibilidad a la "
         "insulina, glucosa de reposo (la producción de glucosa se fija para que la basal real la mantenga), "
         "velocidad de absorción y cantidad efectiva de las comidas (`mpc/replay_real.py`). Mismo optimizador "
         "(`least_squares`, `trf`), 3 partidas.",
         "- **Replay**: el día completo desde el equilibrio con la primera lectura, sin volver a mirar el CGM.",
         "- **Pronóstico**: desde una lectura cada 30 min, corrigiendo solo el nivel con esa lectura (igual en los tres "
         "modelos), contra la **persistencia** («la glucosa sigue igual») en los mismos orígenes. Como referencia, el "
         "pronóstico del MPC (Deichmann + filtro de Kalman, D11), que además corrige la tendencia.",
         "- **UVA/Padova no tiene ejercicio**: solo se ajusta y se evalúa en días sin sesión y sin sesión en los dos "
         "días anteriores. La comparación de los tres modelos es en esos días (tabla 2).", ""]

    L += ["## Personas", "", "Días de prueba ya sin los días en que algún modelo diverge (ver abajo).", "",
          "| Persona | Días válidos | Días de prueba | sin ejercicio | con sesión | Días que divergen | FC | "
          "Virtual UVA/Padova | Virtual mGIPsim |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        div = r.get("dias_divergentes", {})
        divs = ", ".join(f"{LABEL[m]}: {n} ({r['dias_divergentes_con_sesion'][m]} con sesión)" for m, n in div.items()) or "0"
        L.append(f"| {r['codigo']} | {r['dias_validos']} | {r['dias_prueba']} | {r['dias_prueba_libres']} | "
                 f"{r['dias_prueba_con_sesion']} | {divs} | {r['fc']} | {r['virtual']['uva']} | {r['virtual']['mgipsim']} |")
    L += ["", f"**Divergencias.** Un día «diverge» si la glucosa de un modelo (replay o pronóstico) pasa de "
          f"{DIVERGE_MGDL:.0f} mg/dL, algo físicamente imposible. Esos días se cuentan arriba y salen de todas las tablas "
          "(para todos los modelos, así la comparación sigue pareada).", ""]

    def table(subset, models, title, note):
        out = [f"## {title}", "", note, "",
               "| Persona | Modelo | Replay del día | " + " | ".join(f"{h} min" for h in HORIZONS) + " |",
               "|---|---|---|" + "---|" * len(HORIZONS)]
        pooled = {m: {"replay": [0, 0, 0], **{h: [0, 0, 0] for h in HORIZONS}} for m in models}
        wins = {m: {h: 0 for h in HORIZONS} for m in models}
        npers = 0
        for r in rows:
            acc = r[subset]
            if not acc["pron"].get("persistencia"):
                continue
            npers += 1
            for m in models:
                rep = acc["replay"].get(m, {}).get("todo")
                cells = []
                for h in HORIZONS:
                    c = acc["pron"].get(m, {}).get(str(h), {})
                    c = c.get("todo") if isinstance(c, dict) else c
                    cells.append(fmt(rmsd_of(c)))
                    if c:
                        pooled[m][h] = [a + b for a, b in zip(pooled[m][h], c + [0] * (3 - len(c)))]
                    p = acc["pron"]["persistencia"][str(h)]["todo"]
                    if m != "persistencia" and c and rmsd_of(c) < rmsd_of(p):
                        wins[m][h] += 1
                if rep:
                    pooled[m]["replay"] = [a + b for a, b in zip(pooled[m]["replay"], rep)]
                out.append(f"| {r['codigo']} | {LABEL[m]} | {fmt(rmsd_of(rep))} | " + " | ".join(cells) + " |")
        for m in models:
            out.append(f"| **todas** | **{LABEL[m]}** | **{fmt(rmsd_of(pooled[m]['replay']))}** | "
                       + " | ".join(f"**{fmt(rmsd_of(pooled[m][h]))}**" for h in HORIZONS) + " |")
        out += ["", "Personas en que el modelo le gana a la persistencia (pronóstico): "
                + "; ".join(f"{LABEL[m]}: " + ", ".join(f"{wins[m][h]}/{npers} a {h} min" for h in HORIZONS)
                            for m in models if m != "persistencia") + ".", ""]
        return out, pooled

    t1, pooled_all = table("todos", ("deichmann", "mgipsim", "persistencia", "deichmann_ukf"),
                           "1. Todos los días de prueba: Deichmann y mGIPsim",
                           "Días con y sin ejercicio. UVA/Padova no entra (no tiene ejercicio). «Todas»: error juntando "
                           "las lecturas de todas las personas.")
    t2, pooled_free = table("libres", ("deichmann", "uva", "mgipsim", "persistencia"),
                            "2. Días sin ejercicio: los tres modelos",
                            "Días de prueba sin sesión ni sesión en los dos días anteriores.")
    t3, pooled_ex = table("con_sesion", ("deichmann", "mgipsim", "persistencia"),
                          "3. Días con sesión de ejercicio: Deichmann y mGIPsim", "El día completo de los días con sesión.")
    L += t1 + t2 + t3

    # tramos
    L += ["## 4. Por tramo del día", "",
          "Juntando todas las personas. Replay: error y sesgo (modelo − CGM; negativo = el modelo predice más bajo). "
          "Pronóstico a 2 h por la hora del objetivo. Comida: 0–3 h después; corrección: 0–3 h después de un bolo sin "
          "comida a menos de 1 h; noche: 0–6 h sin comida en las 4 h previas; ejercicio: desde el inicio de la sesión "
          "hasta 4 h después del final. Lecturas (n) del replay de Deichmann entre paréntesis.", "",
          "| Días | Tramo | Deichmann: replay / sesgo / 2 h | UVA/Padova: replay / sesgo / 2 h | "
          "mGIPsim: replay / sesgo / 2 h | Persistencia 2 h |", "|---|---|---|---|---|---|"]
    for subset, label in (("libres", "sin ejercicio"), ("todos", "todos")):
        for s in STRATA:
            acc_rep = {m: [0, 0, 0] for m in MODELS}
            acc_fc = {m: [0, 0, 0] for m in MODELS}
            for r in rows:
                a = r[subset]
                for m in MODELS:
                    c = a["replay"].get(m, {}).get(s)
                    if c:
                        acc_rep[m] = [x + y for x, y in zip(acc_rep[m], c)]
                    c = a["pron"].get(m, {}).get("120", {}).get(s)
                    if c:
                        acc_fc[m] = [x + y for x, y in zip(acc_fc[m], c)]
            cells = []
            for m in ("deichmann", "uva", "mgipsim"):
                if subset == "todos" and m == "uva":
                    cells.append("—")
                    continue
                cells.append(f"{fmt(rmsd_of(acc_rep[m]))} / {fmt(bias_of(acc_rep[m]), 0)} / {fmt(rmsd_of(acc_fc[m]))}")
            L.append(f"| {label} | {s} ({acc_rep['deichmann'][1]}) | " + " | ".join(cells)
                     + f" | {fmt(rmsd_of(acc_fc['persistencia']))} |")
    L += [""]

    # parámetros
    L += ["## 5. Parámetros ajustados (mediana de los días de prueba)", "",
          "| Persona | Deichmann: RMSD ajuste · p3 (×10⁻⁶) · Gb · f · tau | UVA/Padova: RMSD ajuste · s_ins · Gb · s_vel · s_cho | "
          "mGIPsim: RMSD ajuste · s_ins · Gb · s_vel · s_cho |", "|---|---|---|---|"]
    for r in rows:
        a = r["ajuste_mediana"]
        d = a.get("deichmann", {})
        cells = [f"{fmt(d.get('rmsd', np.nan))} · {fmt(d.get('p3', np.nan) * 1e6, 2)} · {fmt(d.get('Gb', np.nan), 0)} · "
                 f"{fmt(d.get('f', np.nan), 2)} · {fmt(d.get('tau', np.nan), 0)}"]
        for m in ("uva", "mgipsim"):
            e = a.get(m)
            cells.append("—" if not e else f"{fmt(e['rmsd'])} · {fmt(e['s_ins'], 2)} · {fmt(e['Gb'], 0)} · "
                                           f"{fmt(e['s_vel'], 2)} · {fmt(e['s_cho'], 2)}")
        L.append(f"| {r['codigo']} | " + " | ".join(cells) + " |")
    L += ["", "Una escala en el borde de su cota (0,03–5 en s_ins; 0,1–5 en s_vel; 0,1–3 en s_cho) indica que el modelo necesita "
          "más de lo que esos parámetros permiten.", ""]
    L += ["## 6. Conclusión", "", "<!-- CONCLUSION -->", ""]
    L += ["## Limitaciones", "",
          "- Pocas personas: las autorizadas en la plataforma (5 de HUPA-UCM y P001). Tres de HUPA tienen solo unas dos "
          "semanas de datos y aportan pocos días de prueba.",
          "- UVA/Padova solo se evalúa en días sin ejercicio: no se puede decir si reproduce la respuesta al ejercicio.",
          "- En HUPA-UCM el ejercicio sale de la FC del Fitbit (sesiones de FC de reserva ≥ 50 % por ≥ 20 min), sin "
          "tipo de deporte: todas se tratan como aeróbicas. En P001, de las actividades registradas en la plataforma.",
          "- El peso no está en la plataforma: Deichmann usa 70 kg, y la persona virtual se elige solo por la basal.",
          "- Cotas de las escalas: s_ins 0,03–5; s_vel 0,1–5; s_cho 0,1–3 (en Deichmann, f 0–3 y tau 10–150 min).",
          "- UVA/Padova y mGIPsim ajustan 4 parámetros desde una persona virtual: un ajuste más rico podría acercarlos. "
          "Deichmann tiene la ventaja de haberse diseñado y afinado (D11) con datos de la plataforma.",
          "- El pronóstico corrige solo el nivel; el filtro del MPC (referencia) corrige también la tendencia.", ""]
    text = "\n".join(L) + "\n"
    if DOC.exists():
        old = DOC.read_text(encoding="utf-8")
        if "## 6. Conclusión" in old and "<!-- CONCLUSION -->" not in old:   # conserva la conclusión escrita a mano
            concl = old.split("## 6. Conclusión", 1)[1].split("## Limitaciones", 1)[0]
            text = text.replace("## 6. Conclusión\n\n<!-- CONCLUSION -->\n\n", "## 6. Conclusión" + concl)
    DOC.write_text(text, encoding="utf-8")
    print(text)
    print(f"→ {DOC.relative_to(ROOT)}")


LABEL = {"deichmann": "Deichmann", "uva": "UVA/Padova", "mgipsim": "mGIPsim", "persistencia": "persistencia",
         "deichmann_ukf": "Deichmann + filtro (MPC, ref.)"}


# ============================================================================ principal
def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigos", default="", help="separados por coma; por defecto, todas las personas autorizadas")
    ap.add_argument("--min-dias", type=int, default=7, help="días válidos mínimos en la ventana de ajuste")
    ap.add_argument("--min-dias-uva", type=int, default=5, help="ídem para UVA/Padova (solo días sin ejercicio)")
    ap.add_argument("--max-dias", type=int, default=20, help="días de prueba repartidos por persona")
    ap.add_argument("--max-ejercicio", type=int, default=10, help="días de prueba con sesión adicionales por persona")
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--solo-reporte", action="store_true")
    args = ap.parse_args()
    if not args.solo_reporte:
        from t1dsim.data.mcp_client import MCPClient

        client = MCPClient()
        client.initialize()
        patients = {p["codigo"]: p for p in client.call("listar_pacientes")["pacientes"]}
        codes = args.codigos.split(",") if args.codigos else sorted(patients)
        OUT.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        people = {}
        for code in codes:
            days, hr_note = load_person(client, code, patients[code])
            flag_free(days)
            idx = test_days(days, args.min_dias, args.max_dias, args.max_ejercicio)
            basal = float(np.median([d.info["basal_u_dia"] for d in days if d.valid and d.info.get("basal_u_dia")]))
            virtual = {m: nearest_virtual(m, basal) for m in ("uva", "mgipsim")}
            people[code] = (days, idx, virtual, {"dias": len(days), "dias_validos": sum(d.valid for d in days),
                                                 "fc": hr_note, "virtual": virtual, "basal_u_dia": basal,
                                                 "dataset": patients[code].get("dataset") or patients[code]["origen"]})
            print(f"[{(time.time() - t0) / 60:5.1f} min] {code}: {len(days)} días, {sum(d.valid for d in days)} válidos, "
                  f"{len(idx)} de prueba ({sum(days[i].info['libre'] for i in idx)} sin ejercicio, "
                  f"{sum(bool(days[i].sessions) for i in idx)} con sesión); FC: {hr_note}; virtuales {virtual}", flush=True)
        jobs, keys = [], []
        for code, (days, idx, virtual, _) in people.items():
            (DAY_OUT / code).mkdir(parents=True, exist_ok=True)
            for i in idx:
                path = DAY_OUT / code / f"{days[i].info['dia']}.json"
                if path.exists():
                    continue
                free = window_of(days, i, only_free=True)
                jobs.append((code, i, days[i], window_of(days, i), free if len(free) >= args.min_dias_uva else None,
                             virtual, args.n_starts))
                keys.append(path)
        print(f"{len(jobs)} días de prueba por correr", flush=True)
        with ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
            futs = {pool.submit(_job, j): k for j, k in zip(jobs, keys)}
            for n, fut in enumerate(as_completed(futs), 1):
                path = futs[fut]
                try:
                    rec = fut.result()
                except Exception as exc:  # noqa: BLE001
                    print(f"[{(time.time() - t0) / 60:5.1f} min] {path.parent.name} {path.stem}: ERROR {exc!r}", flush=True)
                    continue
                path.write_text(json.dumps(rec), encoding="utf-8")
                print(f"[{(time.time() - t0) / 60:5.1f} min] {n}/{len(jobs)} {rec['codigo']} {rec['dia']} "
                      f"({rec['segundos']:.0f} s)", flush=True)
        for code, (days, idx, virtual, info) in people.items():
            records = [json.loads((DAY_OUT / code / f"{days[i].info['dia']}.json").read_text(encoding="utf-8"))
                       for i in idx if (DAY_OUT / code / f"{days[i].info['dia']}.json").exists()]
            (OUT / f"{code}.json").write_text(json.dumps(summarize_person(code, records, info), indent=1,
                                                         ensure_ascii=False), encoding="utf-8")
    report()


if __name__ == "__main__":
    main()
