"""Resumen de las 25 personas del conjunto público HUPA-UCM (leído del disco local, no de la plataforma).

Uso (desde la carpeta del repositorio):

    python scripts/datos/hupa_personas.py
    python scripts/datos/hupa_personas.py --carpeta "datos_locales/HUPA-UCM Diabetes Dataset/Preprocessed"

Escribe ``resultados/gemelo_datos_reales/hupa_ucm/personas.csv`` con **una fila agregada por persona** (días, días válidos, basal,
bolos, comidas, frecuencia cardíaca…): sirve para decidir a quién se le puede ajustar el gemelo y para comprobar los
supuestos del lector (``t1dsim/data/hupa.py``). No copia ningún dato por fila.
"""

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from t1dsim.data import hupa  # noqa: E402

OUT = ROOT / "resultados" / "gemelo_datos_reales" / "hupa_ucm" / "personas.csv"


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", default=str(ROOT / hupa.DEFAULT_DIR))
    args = ap.parse_args()
    codes = hupa.list_codes(args.carpeta)
    if not codes:
        sys.exit(f"No hay archivos HUPA*P.csv en {args.carpeta}")
    rows = []
    for code in codes:
        try:
            s = hupa.person_summary(code, args.carpeta)
        except Exception as exc:           # una persona con formato distinto no detiene a las demás
            print(f"{code}: ERROR {exc!r}")
            continue
        rows.append(s)
        print(f"{code}: {s['dias']:4d} días, {s['validos']:4d} válidos (racha {s['racha_valida']:3d}) · basal "
              f"{s['basal_u_dia']:5.1f} U/día, bomba {s['dias_bomba_pct']:3.0f} % · {s['bolos_dia']:.1f} bolos y "
              f"{s['comidas_dia']:.1f} comidas al día · carb_input mediana {s['carb_input_mediana']:g} · "
              f"FC {s['fc_cobertura_pct']:.0f} %")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\n→ {OUT.relative_to(ROOT)} ({len(rows)} personas)")

    # Comprobación del lector: un día de HUPA-0027 que ya se conoce por la plataforma
    if "HUPA-0027" in codes:
        days = {d.info["dia"]: d for d in hupa.build_days("HUPA-0027", args.carpeta)}
        d = days.get("2020-12-25")
        if d is not None:
            hhmm = lambda m: f"{m // 60:02d}:{m % 60:02d}"   # noqa: E731
            print("\nComprobación con la plataforma (HUPA-0027, 2020-12-25):")
            print("  bolos  :", ", ".join(f"{hhmm(t)} {u:g} U" for t, u in d.boluses))
            print("  comidas:", ", ".join(f"{hhmm(t)} {g:g} g" for t, g in d.meals))
            print(f"  basal  : {d.info['basal_u_dia']:.1f} U/día · lecturas de CGM usadas: {len(d.cgm)} · válido: {d.valid}")


if __name__ == "__main__":
    main()
