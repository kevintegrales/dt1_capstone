"""Junta los tramos de las pruebas finales: docs/experimentos/final/<mundo>_<desde>-<hasta>/runs.csv → final/todo/runs.csv.

Revisa antes de juntar que los encabezados coincidan y que ningún día (mundo, estrategia, paciente, semilla) aparezca
en dos tramos. Después, el resumen se arma con:

    python scripts/bench.py --experimento final/todo --reporte

Uso:  python pruebas_finales/unir.py [--carpeta final]
"""

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "experimentos"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", default="final")
    args = ap.parse_args()
    base = OUT / args.carpeta
    parts = sorted(p for p in base.glob("*_*-*/runs.csv"))
    if not parts:
        sys.exit(f"no hay tramos en {base}")
    header, rows, seen = None, [], {}
    for path in parts:
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if header is None:
                header = reader.fieldnames
            elif reader.fieldnames != header:
                sys.exit(f"{path}: encabezado distinto al de {parts[0]}")
            for r in reader:
                key = (r["mundo"], r["variante"], r["paciente"], r["seed"])
                if key in seen:
                    sys.exit(f"día repetido {key} en {path.parent.name} y {seen[key]}")
                seen[key] = path.parent.name
                rows.append(r)
    out = base / "todo" / "runs.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(parts)} tramos, {len(rows)} días → {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
