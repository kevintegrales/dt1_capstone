"""Ajusta el filtro de Kalman del MPC a un paciente de la plataforma (decisión M34).

Requiere red y credenciales en el entorno (ver t1dsim/data/mcp_client.py), o los datos ya en la
caché local. Ejemplo:

    DM1LAB_MCP_CONFIG=/ruta/al/archivo_del_equipo.txt python scripts/gemelo/tune_estimator.py \\
        --codigo P001 --desde 2026-07-01 --hasta 2026-10-10 --out resultados_kalman_P001.md

Pasos: personalización D11 con ventana deslizante de 14 días, ajuste del filtro con los primeros
días predichos (calibración) y comparación en los últimos (prueba) contra los valores por
defecto, ``PLATFORM_15MIN`` y la persistencia. El reporte solo trae resultados agregados.
"""

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc.tuning import HORIZONS, tune_for_patient  # noqa: E402
from t1dsim.data.mcp_client import MCPClient  # noqa: E402
from t1dsim.data.platform import PlatformSource, build_days  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, FitSettings  # noqa: E402
from t1dsim.params import load_original  # noqa: E402


def table(rows, horizons):
    out = ["| Configuración | " + " | ".join(f"{h} min" for h in horizons) + " | Media |",
           "|---|" + "---|" * (len(horizons) + 1)]
    for name, r in rows.items():
        out.append(f"| {name} | " + " | ".join(f"{r[h]:.1f}" for h in horizons)
                   + f" | {sum(r[h] for h in horizons) / len(horizons):.1f} |")
    return out


def report(args, tuning, days, elapsed):
    res = tuning.result
    first = lambda cs: cs[0].day.info.get("dia", cs[0].day.name) if cs else "—"  # noqa: E731
    last = lambda cs: cs[-1].day.info.get("dia", cs[-1].day.name) if cs else "—"  # noqa: E731
    best = sorted(res.table, key=lambda r: r["score"])[:5]
    lines = [f"# Filtro de Kalman del MPC ajustado a {args.codigo}\n",
             f"> Generado por `scripts/gemelo/tune_estimator.py` ({elapsed / 60:.0f} min). Solo resultados agregados.\n",
             f"- Días pedidos: {args.desde} a {args.hasta} ({len(days)} días, {sum(d.valid for d in days)} válidos).",
             f"- Días predichos con D11 (ventana de 14 días): {len(tuning.calibration) + len(tuning.test)}.",
             f"- Calibración: {len(tuning.calibration)} días ({first(tuning.calibration)} a {last(tuning.calibration)}). "
             f"Prueba: {len(tuning.test)} días ({first(tuning.test)} a {last(tuning.test)}).",
             f"- **Configuración elegida:** {res.describe()} (RMSD medio en calibración {res.score:.1f} mg/dL; "
             f"{len(res.table)} combinaciones probadas).\n",
             "## RMSD en los días de prueba [mg/dL]\n", *table(tuning.test_rmsd, HORIZONS), "",
             "## RMSD en los días de calibración [mg/dL]\n", *table(tuning.calibration_rmsd, HORIZONS), "",
             "## Las 5 mejores combinaciones (calibración)\n",
             "| R | q_d | q_G | tau_d | " + " | ".join(f"{h} min" for h in HORIZONS) + " | Media |",
             "|---|---|---|---|" + "---|" * (len(HORIZONS) + 1)]
    for r in best:
        lines.append(f"| {r['R'] ** 0.5:.0f}² | {r['q_d']:g} | {r['q_G']:g} | {r['tau_d']:g} | "
                     + " | ".join(f"{r[f'rmsd_{h}']:.1f}" for h in HORIZONS) + f" | {r['score']:.1f} |")
    lines += ["", "Para usarla: `EstimatorSettings(R=..., q_d=..., q_Q1=..., q_Q2=..., q_Gcgm=...)` con "
              "`tau_d` al predecir (`ukf_forecast(..., tau_d=...)`; en el MPC, `MPCConfig(tau_d=...)`)."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigo", required=True)
    ap.add_argument("--desde", required=True)
    ap.add_argument("--hasta", required=True)
    ap.add_argument("--cache", default=str(ROOT / "datos_locales"))
    ap.add_argument("--prueba", type=float, default=0.3, help="fracción final de días predichos para la prueba")
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--out", help="archivo .md para el reporte (por omisión, se imprime)")
    args = ap.parse_args()
    t0 = time.time()

    client = MCPClient()
    client.initialize()
    days = build_days(PlatformSource(client, cache_dir=args.cache), args.codigo, args.desde, args.hasta)
    settings = FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": args.n_starts})
    tuning = tune_for_patient(days, load_original("T1D-V1"), settings, test_fraction=args.prueba, n_jobs=args.procesos)
    text = report(args, tuning, days, time.time() - t0)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Reporte en {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
