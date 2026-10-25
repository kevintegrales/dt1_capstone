"""Validación del gemelo con datos de la plataforma (servidor MCP del equipo).

Requiere red y credenciales en el entorno (ver t1dsim/data/mcp_client.py), por ejemplo:

    DM1LAB_MCP_CONFIG=/ruta/al/archivo_del_equipo.txt python scripts/platform_validation.py --codigo HUPA-0027

Los datos descargados se guardan solo en una caché local (``datos_locales/``, fuera de git).
Al repositorio llegan únicamente resultados agregados: docs/resultados_plataforma.md y
docs/figuras/plataforma.png.
"""

import argparse
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from mpc.config import MPCConfig  # noqa: E402
from mpc.forecast import ukf_forecast  # noqa: E402
from t1dsim.data.mcp_client import MCPClient  # noqa: E402
from t1dsim.data.platform import PlatformSource, build_days  # noqa: E402
from t1dsim.fit import PAPER_SETTINGS, RECOMMENDED_SETTINGS, RECOMMENDED_WINDOW_DAYS, FitSettings, fit_day  # noqa: E402
from t1dsim.metrics import glycemic_metrics  # noqa: E402
from t1dsim.params import load_original  # noqa: E402
from t1dsim.validation import STRATUM_LABELS, horizon_forecast, rolling_validation, stratified_report  # noqa: E402

HORIZONS = (30, 60, 120, 240)
UKF_LABEL = "modelo + filtro de Kalman del MPC"


def best_window(days, length):
    """Ventana de ``length`` días seguidos con más días válidos (la más reciente si empatan)."""
    valid = np.array([d.valid for d in days], dtype=int)
    if len(days) <= length:
        return 0, len(days)
    sums = np.convolve(valid, np.ones(length, dtype=int), mode="valid")
    start = int(np.flatnonzero(sums == sums.max())[-1])
    return start, start + length


def persistence(day, origins):
    at = dict(zip(day.cgm_t, day.cgm))
    out = {}
    for h in HORIZONS:
        m, o = [], []
        for t0 in origins:
            if t0 + h in at:
                m.append(at[t0])
                o.append(at[t0 + h])
        out[h] = (m, o)
    return out


def summarize(values):
    v = np.asarray([x for x in values if np.isfinite(x)], dtype=float)
    if v.size == 0:
        return "—"
    return f"{np.median(v):.1f} (p25–p75: {np.percentile(v, 25):.1f}–{np.percentile(v, 75):.1f}; n = {v.size})"


def lag1(x):
    x = np.asarray(x, dtype=float)
    return float(np.corrcoef(x[:-1], x[1:])[0, 1]) if x.size > 3 and np.std(x) > 0 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigo", default="HUPA-0027")
    ap.add_argument("--dias", type=int, default=90)
    ap.add_argument("--cache", default=str(ROOT / "datos_locales"))
    ap.add_argument("--n-starts", type=int, default=3)
    args = ap.parse_args()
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
    a, b = best_window(all_days, args.dias)
    days = all_days[a:b]
    window_valid = sum(d.valid for d in days)
    interval = all_days[0].info["intervalo_sensor_min"]
    print(f"{len(all_days)} días, {n_valid} válidos; ventana de {len(days)} días con {window_valid} válidos "
          f"({time.time() - t_start:.0f} s)")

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

    # 2. Día siguiente: modo artículo y modo predicción (ventana de 1 y de 3 días)
    paper = rolling_validation(days, base, FitSettings(n_starts=args.n_starts), mode="paper")
    pred1 = rolling_validation(days, base, FitSettings(n_starts=args.n_starts), mode="prediction")
    rec = FitSettings(**{**RECOMMENDED_SETTINGS.__dict__, "n_starts": args.n_starts})
    pred3 = rolling_validation(days, base, rec, mode="prediction", window_days=RECOMMENDED_WINDOW_DAYS)
    print(f"validación día siguiente lista ({time.time() - t_start:.0f} s)")

    # 3. Pronóstico desde la lectura actual (con los parámetros de la ventana de 3 días)
    by_name = {d.name: d for d in days}
    horizon = {"modelo (ventana 3 días)": {h: ([], []) for h in HORIZONS},
               "modelo (1 día)": {h: ([], []) for h in HORIZONS},
               UKF_LABEL: {h: ([], []) for h in HORIZONS},
               "persistencia": {h: ([], []) for h in HORIZONS}}
    second_half = {UKF_LABEL: {h: ([], []) for h in HORIZONS}, "persistencia": {h: ([], []) for h in HORIZONS}}
    half = len(pred3) // 2   # el UKF se ajustó con la primera mitad (docs/plan_mpc.md, M3)
    for label, results in (("modelo (ventana 3 días)", pred3), ("modelo (1 día)", pred1)):
        for k, out in enumerate(results):
            day = by_name[out.prediction.day_name]
            f = float(np.atleast_1d(out.prediction.meal_f)[0]) if len(day.meals) else 1.0
            tau = float(np.atleast_1d(out.prediction.meal_tau)[0]) if len(day.meals) else 40.0
            fc = horizon_forecast(day, out.fit.params, f, tau, horizons=HORIZONS, x0=out.fit.x_end)
            # suma de errores al cuadrado y número de puntos, para juntar todos los días
            for h in HORIZONS:
                horizon[label][h][0].append(fc.rmsd[h] ** 2 * fc.n[h] if fc.n[h] else 0.0)
                horizon[label][h][1].append(fc.n[h])
            if label == "modelo (ventana 3 días)":
                targets = [horizon] + ([second_half] if k >= half else [])
                for h, (m, o) in persistence(day, fc.origins).items():
                    if m:
                        for tgt in targets:
                            tgt["persistencia"][h][0].append(float(np.sum((np.array(m) - np.array(o)) ** 2)))
                            tgt["persistencia"][h][1].append(len(m))
                ukf = ukf_forecast(day, out.fit.params, f, tau, horizons=HORIZONS, x0=out.fit.x_end,
                                   tau_d=MPCConfig().tau_d)
                for h in HORIZONS:
                    for tgt in targets:
                        tgt[UKF_LABEL][h][0].append(ukf.rmsd[h] ** 2 * ukf.n[h] if ukf.n[h] else 0.0)
                        tgt[UKF_LABEL][h][1].append(ukf.n[h])
    horizon_rmsd = {lab: {h: float(np.sqrt(np.sum(s) / max(1, np.sum(n)))) for h, (s, n) in v.items()}
                    for lab, v in horizon.items()}
    horizon_test = {lab: {h: float(np.sqrt(np.sum(s) / max(1, np.sum(n)))) for h, (s, n) in v.items()}
                    for lab, v in second_half.items()}

    # 4. Estabilidad de p3 y Gb
    p3_day = np.array([f.value("p3") for f in fits_sensor])
    p3_win = np.array([o.fit.params["p3"] for o in pred3])
    gb_day = np.array([f.value("Gb") for f in fits_sensor])
    p1_day = np.array([f.value("p1") for f in fits_sensor])
    jump = lambda x: np.median(np.abs(np.diff(np.log(x)))) if len(x) > 2 else float("nan")  # noqa: E731
    suspicious = sum(len(f.suspicious_meals) for f in fits_sensor)
    n_meals = sum(len(d.meals) for d in valid_days)

    # 5. Estratos
    report = stratified_report([(by_name[o.prediction.day_name], o.prediction) for o in pred3])

    # 6. Métricas clínicas de los datos (solo agregadas)
    cgm_all = np.concatenate([d.cgm for d in valid_days])
    clinical = glycemic_metrics(cgm_all)

    write_report(args, patient, all_days, n_valid, reasons, days, window_valid, interval, fits_paper, fits_sensor,
                 paper, pred1, pred3, horizon_rmsd, p3_day, p3_win, gb_day, p1_day, jump, suspicious, n_meals, resid,
                 lag_by_day, report, clinical, time.time() - t_start, horizon_test)
    make_figure(horizon_rmsd, p3_day, p3_win)
    print(f"Listo en {time.time() - t_start:.0f} s")


def write_report(args, patient, all_days, n_valid, reasons, days, window_valid, interval, fits_paper, fits_sensor,
                 paper, pred1, pred3, horizon_rmsd, p3_day, p3_win, gb_day, p1_day, jump, suspicious, n_meals, resid,
                 lag_by_day, report, clinical, elapsed, horizon_test=None):
    att = patient.get("atribucion") or {}
    out = [
        "# Resultados con datos de la plataforma\n",
        f"> Generado por `scripts/platform_validation.py` el {date.today().isoformat()} ({elapsed / 60:.0f} min). "
        "No editar a mano. Solo resultados agregados: ningún dato crudo del paciente está en el repositorio.\n",
        f"**Paciente:** `{args.codigo}` (único autorizado para IA en la plataforma a la fecha). "
        f"**Datos:** {att.get('cita', 'HUPA-UCM Diabetes Dataset')} Licencia {att.get('licencia', 'CC BY 4.0')}.\n",
        "## 1. Datos y días válidos\n",
        f"- Días con datos: {len(all_days)}; **válidos con el criterio adaptado al sensor: {n_valid}** "
        f"(la plataforma marca 0 porque mide cobertura sobre celdas de 5 min).",
        f"- Intervalo del sensor inferido: **{interval:.0f} min**.",
        "- Motivos de días no válidos (un día puede tener varios): "
        + "; ".join(f"{k}: {v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])) + ".",
        f"- Ventana analizada: **{len(days)} días seguidos con {window_valid} válidos** "
        f"(la de más días válidos; la más reciente si empatan).",
        f"- Basal: {sum(d.info['basal_registrada_hoy'] for d in days)} de {len(days)} días con la basal anotada ese día; "
        f"el resto usa la estimación de los días previos (dosis diaria mediana {np.nanmedian([d.info['basal_u_dia'] or np.nan for d in days]):.0f} U).",
        f"- Ejercicio: {sum(len(d.sessions) for d in days)} sesiones (la plataforma no trae actividades de este paciente).",
        "- Peso: no disponible; se usa 70 kg (supuesto).",
        f"- Métricas de los datos en la ventana (días válidos): TIR {clinical['tir_pct']:.0f} %, "
        f"TBR<70 {clinical['tbr70_pct']:.1f} %, TAR>180 {clinical['tar180_pct']:.0f} %, CV {clinical['cv_pct']:.0f} %.\n",
        "## 2. Ajuste de cada día\n",
        "Mediana (rango intercuartil; n días) del RMSD y MARD sobre las lecturas medidas.\n",
        "| Configuración | RMSD [mg/dL] | MARD [%] |",
        "|---|---|---|",
        f"| Como el artículo (sin retardo del sensor) | {summarize([f.rmsd for f in fits_paper])} | {summarize([f.mard for f in fits_paper])} |",
        f"| Con el sensor (retardo de 10 min) | {summarize([f.rmsd for f in fits_sensor])} | {summarize([f.mard for f in fits_sensor])} |",
        "",
        f"- Comidas sospechosas (f > 2 o en la cota): {suspicious} de {n_meals} ({100 * suspicious / max(1, n_meals):.0f} %).",
        f"- Residuos del ajuste (insumo para calibrar el ruido del sensor, D8): desviación estándar "
        f"{np.std(resid):.1f} mg/dL; autocorrelación entre lecturas seguidas (mediana por día) "
        f"{np.nanmedian(lag_by_day):.2f}.\n",
        "## 3. Predecir el día siguiente\n",
        "| Modo | RMSD [mg/dL] | MARD [%] | Pares de días |",
        "|---|---|---|---|",
        f"| Modo artículo (reajusta Gb y comidas del día predicho) | {summarize([o.prediction.rmsd for o in paper])} | "
        f"{summarize([o.prediction.mard for o in paper])} | {len(paper)} |",
        f"| Modo predicción, ajuste con 1 día | {summarize([o.prediction.rmsd for o in pred1])} | "
        f"{summarize([o.prediction.mard for o in pred1])} | {len(pred1)} |",
        f"| Modo predicción, ventana de 3 días + resorte (recomendado) | {summarize([o.prediction.rmsd for o in pred3])} | "
        f"{summarize([o.prediction.mard for o in pred3])} | {len(pred3)} |",
        "",
        f"Fracción de días bajo la meta RMSD < 25 mg/dL: modo artículo "
        f"{100 * np.mean([o.prediction.rmsd < 25 for o in paper]):.0f} %; predicción (3 días) "
        f"{100 * np.mean([o.prediction.rmsd < 25 for o in pred3]):.0f} %.\n",
        "## 4. Pronóstico desde la lectura actual\n",
        "RMSD [mg/dL] juntando todos los días predichos; orígenes cada 30 min.\n",
        "| Horizonte [min] | " + " | ".join(horizon_rmsd) + " |",
        "|---|" + "---|" * len(horizon_rmsd),
    ]
    for h in HORIZONS:
        out.append(f"| {h} | " + " | ".join(f"{horizon_rmsd[lab][h]:.1f}" for lab in horizon_rmsd) + " |")
    if horizon_test:
        out += [
            "",
            f"La columna «{UKF_LABEL}» parte del estado que estima el filtro de Kalman del MPC (`mpc/estimation.py`), "
            "con los mismos parámetros y entradas que «modelo (ventana 3 días)». Su ruido de proceso, el ruido del "
            "sensor y el decaimiento de la perturbación se eligieron con la **primera mitad** de los días; en la "
            "**segunda mitad** (no usada para elegirlos):",
            "",
            "| Horizonte [min] | " + " | ".join(horizon_test) + " |",
            "|---|" + "---|" * len(horizon_test),
        ]
        for h in HORIZONS:
            out.append(f"| {h} | " + " | ".join(f"{horizon_test[lab][h]:.1f}" for lab in horizon_test) + " |")
    out += [
        "\n## 5. Estabilidad de los parámetros\n",
        f"- p3 con ajuste de 1 día: mediana {np.median(p3_day):.2e}; cambio típico de un día al siguiente "
        f"{100 * (np.exp(jump(p3_day)) - 1):.0f} %.",
        f"- p3 con ventana de 3 días + resorte: mediana {np.median(p3_win):.2e}; cambio típico de un día al siguiente "
        f"{100 * (np.exp(jump(p3_win)) - 1):.0f} %.",
        f"- p1 (1 día): mediana {np.median(p1_day):.2e}; {100 * np.mean(p1_day < 1e-4):.0f} % de los días ≈ 0.",
        f"- Gb (1 día): mediana {np.median(gb_day):.0f} mg/dL (p25–p75: {np.percentile(gb_day, 25):.0f}–{np.percentile(gb_day, 75):.0f}).\n",
        "## 6. Por tipo de sesión (modo predicción, ventana de 3 días)\n",
        "| Estrato | Ventanas | Lecturas | RMSD [mg/dL] | ¿Regla de respaldo? |",
        "|---|---|---|---|---|",
    ]
    for s, row in report.table.items():
        rm = f"{row['rmsd']:.1f}" if np.isfinite(row["rmsd"]) else "—"
        fb = "sí" if row["fallback"] else ("no" if row["n_sessions"] else "—")
        out.append(f"| {STRATUM_LABELS[s]} | {row['n_sessions']} | {row['n_points']} | {rm} | {fb} |")
    path = ROOT / "docs" / "resultados_plataforma.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"  {path.relative_to(ROOT)}")


def make_figure(horizon_rmsd, p3_day, p3_win):
    from _style import AQUA, BLUE, ORANGE, REF, save, setup

    import matplotlib.pyplot as plt

    setup()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.4))
    colors = {"modelo (ventana 3 días)": BLUE, "modelo (1 día)": ORANGE, UKF_LABEL: AQUA, "persistencia": REF}
    for lab, vals in horizon_rmsd.items():
        ax1.plot(list(vals), list(vals.values()), "-o", color=colors[lab], lw=2, ms=6, label=lab)
    ax1.axhline(25, color="#6f6e69", lw=0.8)
    ax1.set_xticks(HORIZONS)
    ax1.set_xlabel("horizonte [min]")
    ax1.set_ylabel("RMSD [mg/dL]")
    ax1.legend(loc="upper left")
    ax1.set_title("Pronóstico desde la lectura actual")
    ax2.plot(np.arange(len(p3_day)), p3_day * 1e5, "o", ms=3.5, color=ORANGE, label="ajuste de 1 día")
    ax2.plot(np.arange(len(p3_win)) + 1, p3_win * 1e5, "-", color=BLUE, lw=2, label="ventana de 3 días + resorte")
    ax2.set_xlabel("día de la ventana")
    ax2.set_ylabel("p3 [×10⁻⁵ mL/(μU·min²)]")
    ax2.legend(loc="upper right")
    ax2.set_title("Sensibilidad a la insulina estimada día a día")
    fig.suptitle("Datos de la plataforma (HUPA-0027, CC BY 4.0)", fontsize=10, y=1.02)
    fig.tight_layout()
    save(fig, "plataforma.png")


if __name__ == "__main__":
    main()
