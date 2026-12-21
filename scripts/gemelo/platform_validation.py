"""Validación del gemelo con datos de la plataforma (servidor MCP del equipo).

Requiere red y credenciales en el entorno (ver t1dsim/data/mcp_client.py), por ejemplo:

    DM1LAB_MCP_CONFIG=/ruta/al/archivo_del_equipo.txt python scripts/gemelo/platform_validation.py --codigo HUPA-0027

Los datos descargados se guardan solo en una caché local (``datos_locales/``, fuera de git).
Al repositorio llegan únicamente resultados agregados: resultados/gemelo_datos_reales/resultados_plataforma.md y
resultados/gemelo_datos_reales/figuras/plataforma.png.

``--ventana 2`` repite todo en otra ventana de 90 días que no se cruza con la primera (la
segunda con más días válidos). Sirve de prueba independiente: las decisiones (D11) se
tomaron mirando la primera ventana. Escribe resultados/gemelo_datos_reales/resultados_plataforma_ventana2.md.
"""

import argparse
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

from mpc.config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D  # noqa: E402
from mpc.forecast import ukf_forecast  # noqa: E402
from t1dsim.baselines import damped_trend, flat_line, linear_reference, persistence  # noqa: E402
from t1dsim.data.mcp_client import MCPClient  # noqa: E402
from t1dsim.data.platform import PlatformSource, build_days  # noqa: E402
from t1dsim.fit import (PAPER_SETTINGS, PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, RECOMMENDED_SETTINGS,  # noqa: E402
                        RECOMMENDED_WINDOW_DAYS, FitSettings, fit_day)
from t1dsim.metrics import glycemic_metrics, rmsd  # noqa: E402
from t1dsim.params import load_original  # noqa: E402
from t1dsim.validation import STRATUM_LABELS, horizon_forecast, rolling_validation, stratified_report  # noqa: E402

HORIZONS = (30, 60, 120, 240)
UKF_LABEL = "modelo D11 + filtro de Kalman del MPC"
FLAT_DAYS = 7      # días previos para la línea plana
LINEAR_DAYS = 14   # días previos para la regresión lineal (como la ventana de D11)


def best_windows(days, length, k=1):
    """La k-ésima ventana de ``length`` días seguidos con más días válidos, sin cruzarse con las anteriores.

    Entre empates, la más reciente. Devuelve (inicio, fin).
    """
    valid = np.array([d.valid for d in days], dtype=int)
    if len(days) <= length:
        return 0, len(days)
    sums = np.convolve(valid, np.ones(length, dtype=int), mode="valid").astype(float)
    for _ in range(k):
        start = int(np.flatnonzero(sums == sums.max())[-1])
        sums[max(0, start - length + 1):start + length] = -1  # ventanas que se cruzan con esta
    return start, start + length


def summarize(values):
    v = np.asarray([x for x in values if np.isfinite(x)], dtype=float)
    if v.size == 0:
        return "—"
    return f"{np.median(v):.1f} (p25–p75: {np.percentile(v, 25):.1f}–{np.percentile(v, 75):.1f}; n = {v.size})"


def lag1(x):
    x = np.asarray(x, dtype=float)
    return float(np.corrcoef(x[:-1], x[1:])[0, 1]) if x.size > 3 and np.std(x) > 0 else float("nan")


def pooled(pairs_by_day):
    """RMSD juntando todos los días: {H: [(predicho, observado) por día]} → {H: RMSD}."""
    out = {}
    for h, items in pairs_by_day.items():
        m = np.concatenate([np.asarray(a, float) for a, _ in items]) if items else np.zeros(0)
        o = np.concatenate([np.asarray(b, float) for _, b in items]) if items else np.zeros(0)
        out[h] = float(np.sqrt(np.mean((m - o) ** 2))) if m.size else float("nan")
    return out


def bolus_timing(days):
    """Bolos de 4 U o más según dónde quedó anotada la comida (para revisar la alineación de los tiempos).

    Devuelve {grupo: (número de bolos, cambio medio de la glucosa 60 min después del bolo)}. Si
    la comida anotada después del bolo se hubiera comido en realidad junto al bolo (tiempos
    corridos), la glucosa subiría tras el bolo; si baja, el prebolo es real.
    """
    groups = {"con comida a ±15 min": [], "comida anotada 15–180 min después": [],
              "comida anotada 15–180 min antes": [], "sin comida cerca": []}
    for d in days:
        tm = np.array([t for t, _ in d.meals], dtype=float)
        ts = np.asarray(d.cgm_t, dtype=float)
        for t, u in d.boluses:
            if u < 4:
                continue
            dt = tm - t
            if dt.size and np.min(np.abs(dt)) <= 15:
                key = "con comida a ±15 min"
            elif dt.size and np.any((dt > 15) & (dt <= 180)):
                key = "comida anotada 15–180 min después"
            elif dt.size and np.any((dt < -15) & (dt >= -180)):
                key = "comida anotada 15–180 min antes"
            else:
                key = "sin comida cerca"
            i, j = np.argmin(np.abs(ts - t)), np.argmin(np.abs(ts - (t + 60)))
            ok = abs(ts[i] - t) <= 8 and abs(ts[j] - (t + 60)) <= 8
            groups[key].append(d.cgm[j] - d.cgm[i] if ok else np.nan)
    return {k: (len(v), float(np.nanmean(v)) if np.isfinite(v).any() else float("nan")) for k, v in groups.items()}


def next_day_references(days):
    """RMSD por par de días válidos (d, d+1) de la línea plana y de la regresión lineal."""
    flat, linear = [], []
    for d in range(len(days) - 1):
        if not (days[d].valid and days[d + 1].valid):
            continue
        prev = [x for x in days[max(0, d - FLAT_DAYS + 1):d + 1] if x.valid]
        flat.append(rmsd(flat_line(prev, days[d + 1]), days[d + 1].cgm))
        train = [(days[k], days[k - 1] if k > 0 and days[k - 1].valid else None)
                 for k in range(max(0, d - LINEAR_DAYS + 1), d + 1) if days[k].valid]
        linear.append(rmsd(linear_reference(train, days[d + 1], days[d]), days[d + 1].cgm))
    return flat, linear


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigo", default="HUPA-0027")
    ap.add_argument("--dias", type=int, default=90)
    ap.add_argument("--ventana", type=int, default=1, help="1: la ventana con más días válidos; 2: la siguiente sin cruzarse")
    ap.add_argument("--cache", default=str(ROOT / "datos_locales"))
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    args = ap.parse_args()
    suffix = "" if args.ventana == 1 else f"_ventana{args.ventana}"
    t_start = time.time()

    client = MCPClient()
    client.initialize()
    source = PlatformSource(client, cache_dir=args.cache)
    patient = source.patient(args.codigo)
    first = date.fromisoformat(patient["primer_dia"])
    last = date.fromisoformat(patient["ultimo_dia"])
    print(f"{args.codigo}: {first} a {last}; descargando (con caché)…")
    all_days = build_days(source, args.codigo, first, last)
    n_valid = sum(d.valid for d in all_days)
    reasons = {}
    for d in all_days:
        for r in filter(None, d.info["motivo"].split("; ")):
            key = r.split(" ")[0] if not r[0].isdigit() else " ".join(r.split(" ")[1:])
            reasons[key] = reasons.get(key, 0) + 1
    a, b = best_windows(all_days, args.dias, args.ventana)
    days = all_days[a:b]
    window_valid = sum(d.valid for d in days)
    intervals = [d.info["intervalo_sensor_min"] for d in all_days]
    interval = {v: intervals.count(v) for v in sorted(set(intervals))}
    treatments = source.treatments(args.codigo, first - timedelta(days=14), last)
    in_window = treatments[(treatments["hora_local"].str[:10] >= days[0].info["dia"])
                           & (treatments["hora_local"].str[:10] <= days[-1].info["dia"])]
    meal_rows = in_window[in_window["tipo"].isin(("meal", "rescue_carbs"))]
    meals_without_grams = int((meal_rows["carbohidratos_g"].fillna(0) <= 0).sum())
    print(f"{len(all_days)} días, {n_valid} válidos; ventana {args.ventana}: {days[0].info['dia']} a "
          f"{days[-1].info['dia']} con {window_valid} válidos ({time.time() - t_start:.0f} s)")

    base = load_original("T1D-V1")
    valid_days = [d for d in days if d.valid]

    # 1. Ajuste de cada día (como el artículo y con el sensor)
    fits_paper, fits_sensor = [], []
    for d in valid_days:
        fits_paper.append(fit_day(d, base, FitSettings(**{**PAPER_SETTINGS.__dict__, "n_starts": args.n_starts})))
        fits_sensor.append(fit_day(d, base, FitSettings(n_starts=args.n_starts)))
    print(f"ajustes diarios listos ({time.time() - t_start:.0f} s)")
    resid = np.concatenate([f.residuals for f in fits_sensor])
    lag_by_day = [lag1(f.residuals) for f in fits_sensor]

    # 2. Día siguiente: referencias, modo artículo y modo predicción (anteriores y D11)
    flat, linear = next_day_references(days)
    paper = rolling_validation(days, base, FitSettings(n_starts=args.n_starts), mode="paper")
    pred1 = rolling_validation(days, base, FitSettings(n_starts=args.n_starts), mode="prediction")
    rec = FitSettings(**{**RECOMMENDED_SETTINGS.__dict__, "n_starts": args.n_starts})
    pred3 = rolling_validation(days, base, rec, mode="prediction", window_days=RECOMMENDED_WINDOW_DAYS)
    print(f"validación anterior lista ({time.time() - t_start:.0f} s)")
    d11 = FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": args.n_starts})
    pred14 = rolling_validation(days, base, d11, mode="prediction", window_days=PREDICTION_WINDOW_DAYS,
                                share_unknowns=True, n_jobs=args.procesos)
    print(f"validación D11 lista ({time.time() - t_start:.0f} s)")

    # 3. Pronóstico desde la lectura actual
    by_name = {d.name: d for d in days}
    labels = ("modelo D11 (nivel + tendencia)", UKF_LABEL, "modelo D11 (solo nivel)",
              "modelo anterior (3 días, solo nivel)", "persistencia", "tendencia de las lecturas")
    horizon = {lab: {h: [] for h in HORIZONS} for lab in labels}
    # El filtro del MPC se ajustó con la primera mitad de la ventana 1 (archivo/planes_y_bitacoras/plan_mpc.md, M19):
    # en esa ventana se reporta aparte la segunda mitad. La ventana 2 es independiente entera.
    second_half = {lab: {h: [] for h in HORIZONS} for lab in (labels[0], UKF_LABEL, "persistencia")}
    half = len(pred14) // 2 if args.ventana == 1 else None

    def add(label, fc_pairs, k=None):
        for h in HORIZONS:
            horizon[label][h].append(fc_pairs[h])
            if half is not None and k is not None and k >= half and label in second_half:
                second_half[label][h].append(fc_pairs[h])

    def model_pairs(day, params, f, tau, x0, **kw):
        fc = horizon_forecast(day, params, f, tau, horizons=HORIZONS, x0=x0, **kw)
        return fc.pairs

    for k, out in enumerate(pred14):
        day = by_name[out.prediction.day_name]
        f, tau = out.prediction.meal_f, out.prediction.meal_tau
        add(labels[0], model_pairs(day, out.fit.params, f, tau, out.fit.x_end), k)
        add(UKF_LABEL, ukf_forecast(day, out.fit.params, f, tau, settings=PLATFORM_15MIN, horizons=HORIZONS,
                                    x0=out.fit.x_end, tau_d=PLATFORM_15MIN_TAU_D).pairs, k)
        add(labels[2], model_pairs(day, out.fit.params, f, tau, out.fit.x_end, trend_decay=None))
        add(labels[4], persistence(day, HORIZONS), k)
        add(labels[5], damped_trend(day, HORIZONS))
    for out in pred3:
        day = by_name[out.prediction.day_name]
        add(labels[3], model_pairs(day, out.fit.params, out.prediction.meal_f, out.prediction.meal_tau, out.fit.x_end,
                                   trend_decay=None))
    horizon_rmsd = {lab: pooled(v) for lab, v in horizon.items()}
    horizon_test = {lab: pooled(v) for lab, v in second_half.items()} if half is not None else None

    # 4. Estabilidad de p3 y Gb
    p3_day = np.array([f.value("p3") for f in fits_sensor])
    p3_win = np.array([o.fit.params["p3"] for o in pred3])
    p3_d11 = np.array([o.fit.params["p3"] for o in pred14])
    gb_day = np.array([f.value("Gb") for f in fits_sensor])
    gb_d11 = np.array([o.fit.params["Gb"] for o in pred14])
    p1_day = np.array([f.value("p1") for f in fits_sensor])
    p1_d11 = np.array([o.fit.params["p1"] for o in pred14])
    f_d11 = np.array([float(np.atleast_1d(o.prediction.meal_f)[0]) for o in pred14 if len(o.prediction.meal_f)])
    tau_d11 = np.array([float(np.atleast_1d(o.prediction.meal_tau)[0]) for o in pred14 if len(o.prediction.meal_tau)])
    suspicious = sum(len(f.suspicious_meals) for f in fits_sensor)
    n_meals = sum(len(d.meals) for d in valid_days)

    # 5. Estratos (modo predicción D11)
    report = stratified_report([(by_name[o.prediction.day_name], o.prediction) for o in pred14])

    # 6. Métricas clínicas de los datos (solo agregadas)
    cgm_all = np.concatenate([d.cgm for d in valid_days])
    clinical = glycemic_metrics(cgm_all)

    ctx = dict(args=args, patient=patient, all_days=all_days, n_valid=n_valid, reasons=reasons, days=days,
               window_valid=window_valid, interval=interval, meals_without_grams=meals_without_grams,
               n_meal_rows=len(meal_rows), timing=bolus_timing(valid_days), fits_paper=fits_paper,
               fits_sensor=fits_sensor, flat=flat, linear=linear, paper=paper, pred1=pred1, pred3=pred3,
               pred14=pred14, horizon_rmsd=horizon_rmsd, horizon_test=horizon_test, p3_day=p3_day, p3_win=p3_win, p3_d11=p3_d11, gb_day=gb_day,
               gb_d11=gb_d11, p1_day=p1_day, p1_d11=p1_d11, f_d11=f_d11, tau_d11=tau_d11, suspicious=suspicious,
               n_meals=n_meals, resid=resid, lag_by_day=lag_by_day, report=report, clinical=clinical,
               cgm_sd=float(np.std(cgm_all)), elapsed=time.time() - t_start, suffix=suffix)
    write_report(ctx)
    make_figure(ctx)
    print(f"Listo en {time.time() - t_start:.0f} s")


def jump(x):
    """Cambio típico [%] de un día al siguiente (mediana de |Δ ln x|)."""
    return 100 * (np.exp(np.median(np.abs(np.diff(np.log(x))))) - 1) if len(x) > 2 else float("nan")


def write_report(c):
    args, att = c["args"], c["patient"].get("atribucion") or {}
    days, pred14 = c["days"], c["pred14"]
    rm = lambda outs: [o.prediction.rmsd for o in outs]  # noqa: E731
    md = lambda outs: [o.prediction.mard for o in outs]  # noqa: E731
    share = lambda v: 100 * np.mean(np.asarray(v) < 25)  # noqa: E731
    timing = "; ".join(f"{k}: {n}" + (f" (glucosa a los 60 min: {dg:+.0f} mg/dL)" if np.isfinite(dg) else "")
                       for k, (n, dg) in c["timing"].items())
    title = "# Resultados con datos de la plataforma" + ("" if args.ventana == 1 else f" (ventana {args.ventana})")
    out = [
        title + "\n",
        f"> Generado por `scripts/gemelo/platform_validation.py{'' if args.ventana == 1 else f' --ventana {args.ventana}'}` "
        f"el {date.today().isoformat()} ({c['elapsed'] / 60:.0f} min). No editar a mano. Solo resultados agregados: "
        "ningún dato crudo del paciente está en el repositorio.\n",
        f"**Paciente:** `{args.codigo}` (único autorizado para IA en la plataforma a la fecha). "
        f"**Datos:** {att.get('cita', 'HUPA-UCM Diabetes Dataset')} Licencia {att.get('licencia', 'CC BY 4.0')}.\n",
        "## 1. Datos y días válidos\n",
        f"- Días con datos: {len(c['all_days'])}; **válidos con el criterio adaptado al sensor: {c['n_valid']}** "
        f"(la plataforma marca 0 porque mide cobertura sobre celdas de 5 min).",
        "- Intervalo del sensor inferido (por día): "
        + ", ".join(f"**{k:.0f} min** en {v} días" for k, v in c["interval"].items()) + ".",
        "- Motivos de días no válidos (un día puede tener varios): "
        + "; ".join(f"{k}: {v}" for k, v in sorted(c["reasons"].items(), key=lambda kv: -kv[1])) + ".",
        f"- Ventana analizada ({'la de más días válidos' if args.ventana == 1 else f'la número {args.ventana} sin cruzarse con las anteriores'}; "
        f"la más reciente si empatan): **{len(days)} días seguidos, del {days[0].info['dia']} al {days[-1].info['dia']}, "
        f"con {c['window_valid']} válidos**.",
        f"- Comidas registradas en la ventana: {c['n_meal_rows']}; sin gramos: **{c['meals_without_grams']}** "
        "(no hay comidas sin gramos que imputar).",
        f"- Bolos de 4 U o más en los días válidos, según dónde quedó anotada la comida, y cambio medio de la glucosa "
        f"60 min después del bolo: {timing}. Si la glucosa baja cuando la comida se anotó después, el prebolo es "
        "real y los tiempos de bolos y comidas son coherentes (no están corridos).",
        f"- Basal: {sum(d.info['basal_registrada_hoy'] for d in days)} de {len(days)} días con la basal anotada ese día; "
        f"el resto usa la estimación de los días previos (dosis diaria mediana "
        f"{np.nanmedian([d.info['basal_u_dia'] or np.nan for d in days]):.0f} U).",
        f"- Ejercicio: {sum(len(d.sessions) for d in days)} sesiones (la plataforma no trae actividades de este paciente).",
        "- Peso: no disponible; se usa 70 kg (supuesto).",
        f"- Métricas de los datos en la ventana (días válidos): TIR {c['clinical']['tir_pct']:.0f} %, "
        f"TBR<70 {c['clinical']['tbr70_pct']:.1f} %, TAR>180 {c['clinical']['tar180_pct']:.0f} %, "
        f"CV {c['clinical']['cv_pct']:.0f} %, desviación estándar {c['cgm_sd']:.0f} mg/dL.\n",
        "## 2. Ajuste de cada día\n",
        "Mediana (rango intercuartil; n días) del RMSD y MARD sobre las lecturas medidas. Cada comida con su f y "
        "su tau_m, y cada día con su Gb (describe el día, no lo predice).\n",
        "| Configuración | RMSD [mg/dL] | MARD [%] |",
        "|---|---|---|",
        f"| Como el artículo (sin retardo del sensor) | {summarize([f.rmsd for f in c['fits_paper']])} | "
        f"{summarize([f.mard for f in c['fits_paper']])} |",
        f"| Con el sensor (retardo de 10 min) | {summarize([f.rmsd for f in c['fits_sensor']])} | "
        f"{summarize([f.mard for f in c['fits_sensor']])} |",
        "",
        f"- Comidas sospechosas (f > 2 o en la cota): {c['suspicious']} de {c['n_meals']} "
        f"({100 * c['suspicious'] / max(1, c['n_meals']):.0f} %).",
        f"- Residuos del ajuste (insumo para calibrar el ruido del sensor, D8): desviación estándar "
        f"{np.std(c['resid']):.1f} mg/dL; autocorrelación entre lecturas seguidas (mediana por día) "
        f"{np.nanmedian(c['lag_by_day']):.2f}.\n",
        "## 3. Predecir el día siguiente\n",
        "Día d+1 completo sin mirar su CGM; sí se conocen sus comidas (hora y gramos), bolos y basal. "
        "Las dos primeras filas no usan el modelo y sirven de referencia.\n",
        "| Predictor | RMSD [mg/dL] | MARD [%] | Pares de días |",
        "|---|---|---|---|",
        f"| Referencia: línea plana en la media de los {FLAT_DAYS} días previos | {summarize(c['flat'])} | — | {len(c['flat'])} |",
        f"| Referencia: regresión lineal sobre los registros ({LINEAR_DAYS} días previos) | {summarize(c['linear'])} | — | "
        f"{len(c['linear'])} |",
        f"| Modo artículo (reajusta Gb y comidas del día predicho; no es una predicción) | {summarize(rm(c['paper']))} | "
        f"{summarize(md(c['paper']))} | {len(c['paper'])} |",
        f"| Modo predicción, ajuste con 1 día | {summarize(rm(c['pred1']))} | {summarize(md(c['pred1']))} | {len(c['pred1'])} |",
        f"| Modo predicción, ventana de 3 días + resorte (recomendado hasta D11) | {summarize(rm(c['pred3']))} | "
        f"{summarize(md(c['pred3']))} | {len(c['pred3'])} |",
        f"| **Modo predicción D11: ventana de {PREDICTION_WINDOW_DAYS} días, comidas y Gb comunes (recomendado)** | "
        f"**{summarize(rm(pred14))}** | {summarize(md(pred14))} | {len(pred14)} |",
        "",
        f"Fracción de días bajo la meta RMSD < 25 mg/dL: modo artículo {share(rm(c['paper'])):.0f} %; "
        f"predicción con 3 días {share(rm(c['pred3'])):.0f} %; predicción D11 {share(rm(pred14)):.0f} %; "
        f"línea plana {share(c['flat']):.0f} %.\n",
        "## 4. Pronóstico desde la lectura actual\n",
        "RMSD [mg/dL] juntando todos los días predichos; orígenes cada 30 min. Las dos últimas columnas no usan el modelo.\n",
        "| Horizonte [min] | " + " | ".join(c["horizon_rmsd"]) + " |",
        "|---|" + "---|" * len(c["horizon_rmsd"]),
    ]
    for h in HORIZONS:
        out.append(f"| {h} | " + " | ".join(f"{c['horizon_rmsd'][lab][h]:.1f}" for lab in c["horizon_rmsd"]) + " |")
    out += [
        "",
        f"«{UKF_LABEL}» parte del estado que estima el filtro de Kalman del MPC (`mpc/estimation.py`: nivel, "
        "tendencia por la perturbación d y sensibilidad), con los mismos parámetros y entradas que el modelo D11 y "
        "la configuración para lecturas cada 15 min (`mpc.config.PLATFORM_15MIN`: R = 4², ruido de d de 0.8 "
        "mg/kg/min por √min y d que se apaga en 15 min).",
    ]
    if c.get("horizon_test"):
        t = c["horizon_test"]
        out += [
            "",
            "Su ruido de proceso, el ruido del sensor y el decaimiento de d se eligieron con la **primera mitad** de "
            "esta ventana; en la **segunda mitad** (no usada para elegirlos):",
            "",
            "| Horizonte [min] | " + " | ".join(t) + " |",
            "|---|" + "---|" * len(t),
        ]
        for h in HORIZONS:
            out.append(f"| {h} | " + " | ".join(f"{t[lab][h]:.1f}" for lab in t) + " |")
    out += [
        "\n## 5. Parámetros\n",
        f"- p3 con ajuste de 1 día: mediana {np.median(c['p3_day']):.2e}; cambio típico de un día al siguiente "
        f"{jump(c['p3_day']):.0f} %.",
        f"- p3 con ventana de 3 días + resorte: mediana {np.median(c['p3_win']):.2e}; cambio típico {jump(c['p3_win']):.0f} %.",
        f"- p3 con D11 ({PREDICTION_WINDOW_DAYS} días, comunes): mediana {np.median(c['p3_d11']):.2e}; "
        f"cambio típico {jump(c['p3_d11']):.0f} %; **en la cota inferior ({PREDICTION_SETTINGS.p3_bounds[0]:.0e}) en "
        f"{100 * np.mean(c['p3_d11'] <= PREDICTION_SETTINGS.p3_bounds[0] * 1.001):.0f} % de las ventanas**. Un p3 "
        "tan bajo sirve para pronosticar, pero no para dosificar (ver documento explicativo, Hallazgo 4).",
        f"- p1 (1 día): mediana {np.median(c['p1_day']):.2e}; {100 * np.mean(c['p1_day'] < 1e-4):.0f} % de los días ≈ 0. "
        f"Con D11: mediana {np.median(c['p1_d11']):.2e}; {100 * np.mean(c['p1_d11'] < 1e-4):.0f} % ≈ 0.",
        f"- Gb (1 día): mediana {np.median(c['gb_day']):.0f} mg/dL (p25–p75: {np.percentile(c['gb_day'], 25):.0f}–"
        f"{np.percentile(c['gb_day'], 75):.0f}). Con D11: {np.median(c['gb_d11']):.0f} "
        f"({np.percentile(c['gb_d11'], 25):.0f}–{np.percentile(c['gb_d11'], 75):.0f}).",
        f"- Comidas con D11 (comunes): f mediana {np.median(c['f_d11']):.2f} "
        f"({np.percentile(c['f_d11'], 25):.2f}–{np.percentile(c['f_d11'], 75):.2f}); tau_m mediana "
        f"{np.median(c['tau_d11']):.0f} min ({100 * np.mean(c['tau_d11'] >= 149.9):.0f} % de las ventanas en la cota de 150).\n",
        "## 6. Por tipo de sesión (modo predicción D11)\n",
        "| Estrato | Ventanas | Lecturas | RMSD [mg/dL] | ¿Regla de respaldo? |",
        "|---|---|---|---|---|",
    ]
    for s, row in c["report"].table.items():
        r = f"{row['rmsd']:.1f}" if np.isfinite(row["rmsd"]) else "—"
        fb = "sí" if row["fallback"] else ("no" if row["n_sessions"] else "—")
        out.append(f"| {STRATUM_LABELS[s]} | {row['n_sessions']} | {row['n_points']} | {r} | {fb} |")
    path = ROOT / "resultados" / "gemelo_datos_reales" / f"resultados_plataforma{c['suffix']}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"  {path.relative_to(ROOT)}")


def make_figure(c):
    import _style
    _style.FIG_DIR = ROOT / "resultados" / "gemelo_datos_reales" / "figuras"
    from _style import AQUA, BLUE, INK2, ORANGE, REF, REF_DARK, save, setup

    import matplotlib.pyplot as plt

    setup()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1.1, 1]})
    groups = [("línea plana", c["flat"], REF), ("regresión\nlineal", c["linear"], REF),
              ("3 días +\nresorte", [o.prediction.rmsd for o in c["pred3"]], ORANGE),
              ("D11: 14 días,\ncomunes", [o.prediction.rmsd for o in c["pred14"]], BLUE)]
    bp = ax1.boxplot([g[1] for g in groups], widths=0.55, patch_artist=True, showfliers=False,
                     medianprops=dict(color="white", lw=2))
    for patch, (_, _, color) in zip(bp["boxes"], groups):
        patch.set(facecolor=color, edgecolor=color)
    for key in ("whiskers", "caps"):
        for line in bp[key]:
            line.set(color=INK2, lw=0.8)
    ax1.set_xticks(range(1, len(groups) + 1), [g[0] for g in groups])
    ax1.axhline(25, color=REF_DARK, lw=0.8)
    ax1.text(0.6, 26, "meta 25 mg/dL", fontsize=7, color=INK2, va="bottom")
    ax1.set_ylabel("RMSD del día siguiente [mg/dL]")
    ax1.set_title("Predecir el día siguiente sin mirar su CGM")
    colors = {"modelo D11 (nivel + tendencia)": BLUE, UKF_LABEL: "#184f95", "modelo D11 (solo nivel)": AQUA,
              "modelo anterior (3 días, solo nivel)": ORANGE, "persistencia": REF, "tendencia de las lecturas": REF_DARK}
    for lab, vals in c["horizon_rmsd"].items():
        style = "--" if lab == "tendencia de las lecturas" else ("-." if lab == UKF_LABEL else "-")
        ax2.plot(list(vals), list(vals.values()), style, marker="o", color=colors[lab], lw=2, ms=5, label=lab)
    ax2.axhline(25, color=REF_DARK, lw=0.8)
    ax2.set_xticks(HORIZONS)
    ax2.set_xlabel("horizonte [min]")
    ax2.set_ylabel("RMSD [mg/dL]")
    ax2.legend(loc="lower right", fontsize=7)
    ax2.set_title("Pronóstico desde la lectura actual")
    fig.suptitle(f"Datos de la plataforma ({c['args'].codigo}, CC BY 4.0)"
                 + ("" if c["args"].ventana == 1 else f", ventana {c['args'].ventana}"), fontsize=10, y=1.02)
    fig.tight_layout()
    save(fig, f"plataforma{c['suffix']}.png")


if __name__ == "__main__":
    main()
