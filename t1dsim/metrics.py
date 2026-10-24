"""Métricas de ajuste y métricas clínicas de glucosa.

* Ajuste del modelo a los datos: RMSD [mg/dL] y MARD [%] (artículo; metas < 25 y < 10 %).
* Clínicas (consenso internacional de tiempo en rango, Battelino et al., 2019): TIR 70-180,
  TBR < 70 y < 54, TAR > 180 y > 250 (en % del tiempo), CV [%], y los índices de riesgo
  LBGI y HBGI de Kovatchev et al. (1997).
"""

import numpy as np


def rmsd(model, observed):
    err = np.asarray(model, float) - np.asarray(observed, float)
    ok = np.isfinite(err)
    return float(np.sqrt(np.mean(err[ok] ** 2)))


def mard(model, observed):
    model, observed = np.asarray(model, float), np.asarray(observed, float)
    ok = np.isfinite(model) & np.isfinite(observed)
    return float(100.0 * np.mean(np.abs(model[ok] - observed[ok]) / observed[ok]))


def kovatchev_risk(glucose):
    """Riesgo de Kovatchev: 10·f(G)², con f(G) = 1.509·((ln G)^1.084 − 5.381). Vale ~0 cerca de 112 mg/dL."""
    g = np.clip(np.asarray(glucose, float), 1.0, None)
    f = 1.509 * (np.log(g) ** 1.084 - 5.381)
    return 10.0 * f ** 2, f


def glycemic_metrics(glucose):
    """Métricas clínicas de una serie de glucosa (muestras equiespaciadas)."""
    g = np.asarray(glucose, float)
    g = g[np.isfinite(g)]
    if g.size == 0:
        return {}
    risk, f = kovatchev_risk(g)
    return {
        "mean": float(g.mean()),
        "cv_pct": float(100 * g.std() / g.mean()),
        "tir_pct": float(100 * np.mean((g >= 70) & (g <= 180))),
        "tbr70_pct": float(100 * np.mean(g < 70)),
        "tbr54_pct": float(100 * np.mean(g < 54)),
        "tar180_pct": float(100 * np.mean(g > 180)),
        "tar250_pct": float(100 * np.mean(g > 250)),
        "lbgi": float(np.mean(np.where(f < 0, risk, 0.0))),
        "hbgi": float(np.mean(np.where(f > 0, risk, 0.0))),
    }


def meets_project_goal(glucose):
    """Criterio de éxito del proyecto (Informe, secc. 2 y 5.4): TBR<70 ≤ 4 %, TBR<54 ≤ 1 %, TAR>180 ≤ 25 %."""
    m = glycemic_metrics(glucose)
    return m["tbr70_pct"] <= 4.0 and m["tbr54_pct"] <= 1.0 and m["tar180_pct"] <= 25.0
