"""Junta los resultados de las pruebas finales: todas las carpetas ``<mundo>_<desde>-<hasta>/runs.csv`` bajo
``resultados/prueba_final`` (también las de cada fase, ``prueba_final/fase<N>/…``) → ``prueba_final/todo/runs.csv``.

Antes de juntar revisa que:
* los encabezados coincidan;
* ningún día (mundo, estrategia, paciente, semilla) aparezca dos veces;
* todas las carpetas de un mismo mundo usen la misma batería y la misma población (``meta.json``);
* y avisa cuántos días fallaron (``errores.csv``).

Después, el análisis es **por prueba** (``pruebas_finales/METAS.md``), no con todas las estrategias juntas.

Uso:  python pruebas_finales/unir.py [--carpeta prueba_final]
"""

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "resultados"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", default="prueba_final")
    args = ap.parse_args()
    base = OUT / args.carpeta
    parts = sorted(p for p in base.rglob("*_*-*/runs.csv") if "todo" not in p.parts)
    if not parts:
        sys.exit(f"no hay tramos en {base}")
    header, rows, seen, metas = None, [], {}, {}
    errores = 0
    for path in parts:
        meta_path = path.parent / "meta.json"
        if meta_path.exists():
            m = json.loads(meta_path.read_text(encoding="utf-8"))
            key = (m.get("bateria"), m.get("poblacion"), m.get("dias"))
            prev = metas.setdefault(m.get("mundo"), (key, path.parent))
            if prev[0] != key:
                sys.exit(f"{path.parent} usa otra batería o población que {prev[1]}: no se juntan")
        err = path.parent / "errores.csv"
        if err.exists():
            n = sum(1 for _ in open(err, encoding="utf-8")) - 1
            errores += n
            if n:
                print(f"aviso: {n} días fallaron en {path.parent.relative_to(OUT)} (ver errores.csv)")
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if header is None:
                header = reader.fieldnames
            elif reader.fieldnames != header:
                sys.exit(f"{path}: encabezado distinto al de {parts[0]}")
            for r in reader:
                key = (r["mundo"], r["variante"], r["paciente"], r["seed"])
                if key in seen:
                    sys.exit(f"día repetido {key} en {path.parent.relative_to(OUT)} y {seen[key]}")
                seen[key] = path.parent.relative_to(OUT)
                rows.append(r)
    out = base / "todo" / "runs.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    personas = len({(r["mundo"], r["paciente"]) for r in rows})
    print(f"{len(parts)} carpetas, {personas} personas, {len(rows)} días, {errores} días con error → "
          f"{out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
