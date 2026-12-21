"""Resumen del análisis de sensibilidad del gemelo (grupo A): tablas, índices de Morris y figuras.

Lo llama ``scripts/gemelo/sensibilidad_gemelo.py`` al terminar (o con ``--reporte``). Lee
resultados/sensibilidad_gemelo/runs.csv y escribe resultados/sensibilidad_gemelo/resultados_sensibilidad_gemelo.md.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import sensibilidad_gemelo as sg  # noqa: E402

N_BOOT = 2000
BOOT_SEED = 820_000
SHOW = ("e_cf", "e_p3", "rmse_60", "rmse_120", "rmse_240", "rmsd_fit")
MORRIS_METRICS = ("e_cf", "e_p3", "rmse_120", "rmse_240")
LOG_METRICS = {"e_cf", "e_p3"}       # |ln(cociente)|: se muestran como % (exp − 1)
METRIC_LABELS = {
    "e_cf": "error de la caída por 1 U",
    "e_p3": "error de p3",
    "rmse_30": "pronóstico a 30 min",
    "rmse_60": "pronóstico a 60 min",
    "rmse_120": "pronóstico a 120 min",
    "rmse_240": "pronóstico a 240 min",
    "rmsd_fit": "error del ajuste",
    "bias_p3": "sesgo de p3",
}


def fmt_level(factor, level):
    if level is None:
        return "sin resorte"
    if level == "off":
        return "sin resorte (comidas)"
    if isinstance(level, bool):
        return "sí" if level else "no"
    if factor in ("window", "n_starts", "train_days"):
        return str(int(level))
    return f"{level:g}"


def pct(x):
    """Error medio en escala logarítmica, expresado como % (exp − 1)."""
    return 100.0 * (np.exp(x) - 1.0)


def show(metric, x):
    return f"{pct(x):.0f} %" if metric in LOG_METRICS else f"{x:.1f}"


def show_delta(metric, d, lo, hi):
    # Δ de |ln| en puntos porcentuales aproximados (×100): para errores chicos es la diferencia en %
    k = 100.0 if metric in LOG_METRICS else 1.0
    unit = " pp" if metric in LOG_METRICS else ""
    star = " *" if (lo > 0 or hi < 0) else ""
    return f"{k * d:+.1f}{unit} [{k * lo:+.1f}; {k * hi:+.1f}]{star}"


# ------------------------------------------------------------------ datos
def matrix(rows, keys, persons, metric):
    """(configuraciones × personas) de una métrica; NaN si falta."""
    index = {(r["config"], r["persona"]): float(r[metric]) for r in rows}
    return np.array([[index.get((k, p), np.nan) for p in persons] for k in keys])


def paired_delta(m_cfg, m_base, rng):
    """Diferencia media pareada (config − base) e intervalo bootstrap del 95 % remuestreando personas."""
    d = m_cfg - m_base
    d = d[np.isfinite(d)]
    if len(d) == 0:
        return np.nan, np.nan, np.nan
    idx = rng.integers(0, len(d), size=(N_BOOT, len(d)))
    boot = d[idx].mean(axis=1)
    return float(d.mean()), float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))


def morris_indices(rows, persons, trajectories, metric, rng):
    """μ*, μ y σ de los efectos elementales por factor, con IC bootstrap de μ* (remuestreando personas)."""
    steps = []   # (factor, signo, clave_a, clave_b)
    for traj in trajectories:
        for (_, idx_a, cfg_a), (factor, idx_b, cfg_b) in zip(traj[:-1], traj[1:]):
            j = list(sg.MORRIS_LEVELS).index(factor)
            sign = 1.0 if idx_b[j] > idx_a[j] else -1.0
            steps.append((factor, sign, sg.config_key(cfg_a), sg.config_key(cfg_b)))
    keys = sorted({k for _, _, a, b in steps for k in (a, b)})
    pos = {k: i for i, k in enumerate(keys)}
    M = matrix(rows, keys, persons, metric)
    ok = np.all(np.isfinite(M), axis=0)
    M = M[:, ok]

    def indices(cols):
        Y = M[:, cols].mean(axis=1)
        out = {}
        for f in sg.MORRIS_LEVELS:
            ee = np.array([s * (Y[pos[b]] - Y[pos[a]]) for g, s, a, b in steps if g == f])
            out[f] = (np.abs(ee).mean(), ee.mean(), ee.std(ddof=1) if len(ee) > 1 else 0.0)
        return out

    base = indices(np.arange(M.shape[1]))
    boot = [indices(rng.integers(0, M.shape[1], M.shape[1])) for _ in range(300)]
    res = {}
    for f, (mu_star, mu, sigma) in base.items():
        b = np.array([x[f][0] for x in boot])
        res[f] = {"mu_star": mu_star, "mu": mu, "sigma": sigma,
                  "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)),
                  "n": sum(1 for g, *_ in steps if g == f)}
    return res, int(ok.sum())


# ------------------------------------------------------------------ figuras
def oat_figure(per_factor, metric, name, title, ylabel):
    import _style as st
    st.FIG_DIR = sg.ROOT / "resultados" / "sensibilidad_gemelo" / "figuras"
    import matplotlib.pyplot as plt
    st.setup()
    factors = [f for f in sg.OAT_LEVELS if f in per_factor]
    ncol = 5
    nrow = int(np.ceil(len(factors) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(11.5, 2.5 * nrow), sharey=True)
    axes = np.atleast_1d(axes).ravel()
    k = 100.0 if metric in LOG_METRICS else 1.0
    for ax, f in zip(axes, factors):
        pts = per_factor[f]
        x = np.arange(len(pts))
        d = np.array([p[metric][0] for p in pts]) * k
        lo = np.array([p[metric][1] for p in pts]) * k
        hi = np.array([p[metric][2] for p in pts]) * k
        ax.axhline(0, color=st.REF_DARK, lw=0.8, zorder=1)
        ax.fill_between(x, lo, hi, color=st.SEQ[1], lw=0, zorder=2)
        ax.plot(x, d, color=st.BLUE, marker="o", ms=4.5, zorder=3, mec=st.SURFACE, mew=1.2)
        for i, p in enumerate(pts):
            if p["base"]:
                ax.plot([i], [0], marker="o", ms=7, color=st.INK, zorder=4, mec=st.SURFACE, mew=1.5)
        ax.set_xticks(x, [p["label"] for p in pts], fontsize=7, rotation=30 if len(pts) > 4 else 0, ha="right"
                      if len(pts) > 4 else "center")
        ax.set_title(sg.FACTOR_LABELS[f], fontsize=8)
    for ax in axes[len(factors):]:
        ax.axis("off")
    for ax in axes[::ncol]:
        ax.set_ylabel(ylabel)
    fig.suptitle(title, fontsize=10, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.02, "Punto negro: configuración actual. Banda: IC del 95 % (bootstrap por persona) de la "
             "diferencia pareada con la actual. Arriba de 0 = peor.", fontsize=7, color=st.INK2)
    fig.tight_layout()
    return st.save(fig, name)


def morris_figure(morris, name):
    import _style as st
    st.FIG_DIR = sg.ROOT / "resultados" / "sensibilidad_gemelo" / "figuras"
    import matplotlib.pyplot as plt
    st.setup()
    metrics = [m for m in ("e_cf", "rmse_120") if m in morris]
    fig, axes = plt.subplots(1, len(metrics), figsize=(5.2 * len(metrics), 3.9))
    axes = np.atleast_1d(axes)
    for ax, m in zip(axes, metrics):
        k = 100.0 if m in LOG_METRICS else 1.0
        res = morris[m]
        xs = np.array([res[f]["mu_star"] for f in res]) * k
        ys = np.array([res[f]["sigma"] for f in res]) * k
        top = max(xs.max(), ys.max()) * 1.15 or 1.0
        ax.plot([0, top], [0, top], color=st.REF, lw=0.8, zorder=1)
        ax.scatter(xs, ys, s=42, color=st.BLUE, edgecolor=st.SURFACE, linewidth=1.5, zorder=3)
        order = np.argsort(-xs)
        for rank, i in enumerate(order):
            f = list(res)[i]
            if rank < 5 or xs[i] > 0.25 * xs.max():
                ax.annotate(sg.FACTOR_LABELS[f], (xs[i], ys[i]), xytext=(5, 3), textcoords="offset points",
                            fontsize=7, color=st.INK2)
        ax.set_xlim(0, top)
        ax.set_ylim(0, top)
        unit = "pp" if m in LOG_METRICS else "mg/dL"
        ax.set_xlabel(f"μ*: efecto medio absoluto [{unit}]")
        ax.set_ylabel(f"σ: dispersión del efecto [{unit}]")
        ax.set_title(f"Morris · {METRIC_LABELS[m]}")
    fig.text(0.01, -0.03, "Sobre la diagonal (σ > μ*): efecto no lineal o con interacciones. Un efecto = cambio de la "
             "métrica (promedio de las personas) al mover el factor 2 de sus 4 niveles.", fontsize=7, color=st.INK2)
    fig.tight_layout()
    return st.save(fig, name)


# ------------------------------------------------------------------ reporte
def report(n_traj=10):
    rows = sg.load_rows()
    if not rows:
        print("sin resultados todavía")
        return
    persons = sorted({r["persona"] for r in rows})
    rng = np.random.default_rng(BOOT_SEED)
    base_key = sg.config_key(sg.BASELINE)
    have = {r["config"] for r in rows}
    lines = ["# Sensibilidad de la personalización del gemelo (grupo A)", "",
             "Generado por `scripts/gemelo/sensibilidad_gemelo.py`. Resultados **simulados**: 12 personas del modelo de "
             "Deichmann con los efectos ocultos del mundo de prueba (glucagón, sensibilidad que cambia en el día y de "
             "un día a otro, absorción acelerada por el ejercicio, colaciones sin anunciar y sensor ruidoso), con su "
             "terapia titulada y 28 días de historial. El gemelo se ajusta con los días 1–21 y se prueba en los "
             "días 22–28. Las personas se sortearon con semillas propias, distintas de las de evaluación.", "",
             "Métricas (más bajo es mejor):", "",
             "- **Error de la caída por 1 U** (`e_cf`): |ln(caída del gemelo / caída verdadera)|, la caída máxima de "
             "glucosa en 6 h tras 1 U desde el equilibrio. Es el «factor de corrección» del modelo y lo que importa "
             "para dosificar. Se muestra como % (e^x − 1); las diferencias, en puntos porcentuales (pp, ×100).",
             "- **Error de p3** (`e_p3`): |ln(p3 ajustado / p3 verdadero)|, en %.",
             "- **Pronóstico a h min** (`rmse_h`): RMSE [mg/dL] del pronóstico en los días de prueba, corrigiendo el "
             "nivel con el CGM en cada origen (cada 30 min), como lo usaría el MPC.",
             "- **Error del ajuste** (`rmsd_fit`): RMSD [mg/dL] dentro de la muestra (mediana de las ventanas).", "",
             "Las diferencias son **pareadas** (mismas personas y días) contra la configuración actual, con un "
             "intervalo del 95 % que remuestrea personas; * marca los intervalos que no incluyen el 0.", ""]

    # --- configuración actual
    if base_key in have:
        lines += ["## 1. Configuración actual", "",
                  "`RECOMMENDED_SETTINGS` (resorte de comidas σ_f = 0,3 y σ_ln τ = 0,4; f = 1, τ_m = 45 min), "
                  "ventanas de 3 días, p1 ajustado, retardo del sensor, 3 arranques, sin resorte sobre p3.", "",
                  "| Métrica | Media | Mediana | Peor persona |", "|---|---|---|---|"]
        for m in SHOW:
            v = matrix(rows, [base_key], persons, m)[0]
            v = v[np.isfinite(v)]
            lines.append(f"| {METRIC_LABELS[m]} | {show(m, v.mean())} | {show(m, np.median(v))} | {show(m, v.max())} |")
        b = matrix(rows, [base_key], persons, "bias_p3")[0]
        lines += ["", f"Sesgo de p3 (media de ln(ajustado/verdadero)): {pct(np.nanmean(b)):+.0f} %.", ""]

    # --- un factor a la vez
    oat = [c for c in sg.oat_configs() if c[0] == "oat"]
    per_factor = {}
    if base_key in have and any(sg.config_key(c) in have for *_, c in oat):
        mb = {m: matrix(rows, [base_key], persons, m)[0] for m in SHOW}
        lines += ["## 2. Un factor a la vez", "",
                  "Cada fila cambia **un** factor; el resto queda en la configuración actual. Diferencia media "
                  "(configuración − actual) e IC del 95 %. Positivo = peor.", ""]
        for factor, levels in sg.OAT_LEVELS.items():
            pts = []
            for level in levels:
                cfg = dict(sg.BASELINE, **{factor: level})
                key = sg.config_key(cfg)
                if key not in have:
                    continue
                entry = {"label": fmt_level(factor, level), "base": cfg == sg.BASELINE}
                for m in SHOW:
                    mc = matrix(rows, [key], persons, m)[0]
                    entry[m] = (0.0, 0.0, 0.0) if entry["base"] else paired_delta(mc, mb[m], rng)
                    entry[m + "_abs"] = float(np.nanmean(mc))
                pts.append(entry)
            if len(pts) < 2:
                continue
            per_factor[factor] = pts
            lines += [f"### {sg.FACTOR_LABELS[factor]}", "",
                      "| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |",
                      "|---|---|---|---|---|---|---|---|---|---|"]
            for p in pts:
                cells = [p["label"] + (" (actual)" if p["base"] else "")]
                for m in ("e_cf", "e_p3", "rmse_120", "rmse_240"):
                    cells.append(show(m, p[m + "_abs"]))
                    cells.append("—" if p["base"] else show_delta(m, *p[m]))
                cells.append(show("rmsd_fit", p["rmsd_fit_abs"]))
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("")
        # resumen: rango de efectos por factor
        lines += ["### Resumen: cuánto puede empeorar o mejorar cada factor", "",
                  "Peor y mejor diferencia media dentro de los niveles probados.", "",
                  "| Factor | Caída por 1 U: peor / mejor | Pronóstico 120 min: peor / mejor |", "|---|---|---|"]
        for f, pts in per_factor.items():
            dc = [100 * p["e_cf"][0] for p in pts]
            dr = [p["rmse_120"][0] for p in pts]
            lines.append(f"| {sg.FACTOR_LABELS[f]} | {max(dc):+.1f} / {min(dc):+.1f} pp | "
                         f"{max(dr):+.1f} / {min(dr):+.1f} mg/dL |")
        lines.append("")
        oat_figure(per_factor, "e_cf", "sensibilidad_gemelo_oat_dosis.png",
                   "Un factor a la vez: error de la caída por 1 U (dosificación)", "Δ error [pp]")
        oat_figure(per_factor, "rmse_120", "sensibilidad_gemelo_oat_pronostico.png",
                   "Un factor a la vez: error del pronóstico a 120 min", "Δ RMSE [mg/dL]")
        lines += ["![Un factor a la vez, dosificación](figuras/sensibilidad_gemelo_oat_dosis.png)", "",
                  "![Un factor a la vez, pronóstico](figuras/sensibilidad_gemelo_oat_pronostico.png)", ""]

    # --- Morris
    trajectories = sg.morris_trajectories(n_traj)
    keys = {sg.config_key(c) for t in trajectories for *_, c in t}
    if keys <= have:
        morris = {}
        lines += ["## 3. Cribado de Morris", "",
                  f"{n_traj} trayectorias, 4 niveles por factor, salto de 2 niveles; los factores se mueven todos a la "
                  "vez dentro de sus rangos, así que aquí aparecen las interacciones. Niveles:", ""]
        for f, lv in sg.MORRIS_LEVELS.items():
            shown = sorted(set(lv), key=lv.index)
            lines.append(f"- {sg.FACTOR_LABELS[f]}: {', '.join(fmt_level(f, v) for v in shown)}")
        lines += ["", "μ*: efecto medio absoluto de mover el factor (cambio de la métrica promedio de las personas); "
                  "μ: efecto medio con signo (positivo = subir el factor empeora); σ: dispersión del efecto "
                  "(alto = depende de los demás factores). Ordenado por μ*.", ""]
        for m in MORRIS_METRICS:
            res, n_ok = morris_indices(rows, persons, trajectories, m, rng)
            morris[m] = res
            k = 100.0 if m in LOG_METRICS else 1.0
            unit = "pp" if m in LOG_METRICS else "mg/dL"
            lines += [f"### {METRIC_LABELS[m]} [{unit}]", "", "| Factor | μ* [IC 95 %] | μ | σ |", "|---|---|---|---|"]
            for f in sorted(res, key=lambda f: -res[f]["mu_star"]):
                r = res[f]
                lines.append(f"| {sg.FACTOR_LABELS[f]} | {k * r['mu_star']:.1f} [{k * r['lo']:.1f}; {k * r['hi']:.1f}] "
                             f"| {k * r['mu']:+.1f} | {k * r['sigma']:.1f} |")
            lines.append("")
        morris_figure(morris, "sensibilidad_gemelo_morris.png")
        lines += ["![Morris](figuras/sensibilidad_gemelo_morris.png)", ""]

    sg.DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {sg.DOC.relative_to(sg.ROOT)}")


if __name__ == "__main__":
    report(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
