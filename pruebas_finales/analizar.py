"""Análisis de las pruebas finales con las metas de ``pruebas_finales/METAS.md``, **por prueba** y por mundo.

    python pruebas_finales/analizar.py --carpeta final/fase1          # resultado preliminar de una fase
    python pruebas_finales/analizar.py --carpeta final/todo           # después de unir.py
    python pruebas_finales/analizar.py --carpeta s0/noche --semillas ajuste   # validación (S0)

Escribe ``docs/experimentos/<carpeta>/analisis.md``. Para cada prueba compara solo sus estrategias con sus
comparadores, en los días que tienen todos (no con todas las estrategias juntas: ``REVISION.md``, B2):

* **Nivel 1, seguridad**: S1 (promedio bajo 70 ≤ 4 % y bajo 54 ≤ 1 %); S2 (≥ 95 % de las personas cumplen S1, con
  la cota inferior de Wilson ≥ 90 %); S3 (noches con un evento bajo 54 ≤ 8,5 %).
* **Nivel 2, carga**: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día; ≤ 10 % de las noches con algún despertar.
* **Nivel 3, eficacia**: E1 Δ TIR contra la ★ realista (no inferior si la cota inferior > −2); E2 personas con
  TIR > 70 %; E3 Δ TIR contra la política base del MPC.

Además, S1, S2 y E1 reponderados a la composición de Chile (83 % adultos, 17 % menores de 20).
"""

import argparse
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, TUNE  # noqa: E402
from pruebas_finales.correr import EXERCISE_DAYS, REALISTIC, battery  # noqa: E402

GOALS = {"tbr70": 4.0, "tbr54": 1.0, "s2": 95.0, "s2_lo": 90.0, "ev54": 8.5, "rescates": 2.0, "bolos": 6.0,
         "colaciones": 3.0, "despertar": 10.0, "e1": -2.0}
CHILE = {"menor de 20": 0.17, "adulto": 0.83}
MAIN, BASE, SMART_A = "MPC final", "Política base del MPC (anclada)", "Calculadora inteligente anclada"


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def age_of(row):
    g = row.get("grupo", "")
    return "menor de 20" if "menor" in g or g in ("niño", "adolescente") else "adulto"


def per_person(day_rows):
    """{paciente: dict de promedios} desde {(paciente, semilla): fila}."""
    by = {}
    for (p, _), r in day_rows.items():
        by.setdefault(p, []).append(r)
    out = {}
    for p, rs in by.items():
        m = {k: float(np.nanmean([r[k] for r in rs])) for k in ("tir", "tbr70", "tbr54", "tar180", "tar250", "rescates",
                                                                "inyecciones", "ingestas")}
        m["noches_despertar"] = 100 * float(np.mean([r["alarmas_noche"] > 0 for r in rs]))
        ev = [r.get("evento54_noche", float("nan")) for r in rs]
        m["noches_ev54"] = 100 * float(np.nanmean(ev)) if not all(np.isnan(ev)) else float("nan")
        m["edad"] = age_of(rs[0])
        m["dias"] = len(rs)
        out[p] = m
    return out


def summary(day_rows):
    pp = per_person(day_rows)
    P = list(pp.values())
    n = len(P)
    ok = sum(1 for m in P if m["tbr70"] <= GOALS["tbr70"] and m["tbr54"] <= GOALS["tbr54"])
    lo, hi = wilson(ok, n)
    mean = lambda k: float(np.nanmean([m[k] for m in P]))   # noqa: E731
    s = {"personas": n, "dias": sum(m["dias"] for m in P), "tir": mean("tir"), "tbr70": mean("tbr70"),
         "tbr54": mean("tbr54"), "tar180": mean("tar180"), "tar250": mean("tar250"), "rescates": mean("rescates"),
         "bolos": mean("inyecciones"), "colaciones": mean("ingestas") - mean("rescates"),
         "despertar": mean("noches_despertar"), "ev54": mean("noches_ev54"), "s2": 100 * ok / max(n, 1),
         "s2_lo": lo, "s2_hi": hi, "tir70": 100 * float(np.mean([m["tir"] > 70 for m in P]))}
    # reponderado a Chile: cada grupo de edad pesa lo que pesa en Chile (si el mundo tiene los dos grupos)
    groups = {g: [m for m in P if m["edad"] == g] for g in CHILE}
    if all(groups.values()):
        w = lambda f: sum(CHILE[g] * float(np.mean([f(m) for m in ms])) for g, ms in groups.items())   # noqa: E731
        s["tbr70_cl"] = w(lambda m: m["tbr70"])
        s["tbr54_cl"] = w(lambda m: m["tbr54"])
        s["s2_cl"] = 100 * w(lambda m: m["tbr70"] <= GOALS["tbr70"] and m["tbr54"] <= GOALS["tbr54"])
    s["s1"] = s["tbr70"] <= GOALS["tbr70"] and s["tbr54"] <= GOALS["tbr54"]
    s["s2_ok"] = s["s2"] >= GOALS["s2"] and s["s2_lo"] >= GOALS["s2_lo"]
    s["s3"] = not (s["ev54"] > GOALS["ev54"])
    s["carga"] = (s["rescates"] <= GOALS["rescates"] and s["bolos"] <= GOALS["bolos"]
                  and s["colaciones"] <= GOALS["colaciones"])
    s["noche"] = s["despertar"] <= GOALS["despertar"]
    s["edades"] = {g: len(ms) for g, ms in groups.items()}
    return s


def weighted_diff(rows, ref):
    """Δ TIR pareado reponderado a Chile (promedio por persona; cada grupo de edad con su peso chileno)."""
    pp = {}
    for k, r in rows.items():
        if k in ref:
            pp.setdefault(k[0], [age_of(r), []])[1].append(r["tir"] - ref[k]["tir"])
    groups = {g: [np.mean(v) for a, v in pp.values() if a == g] for g in CHILE}
    if not all(groups.values()):
        return None
    return sum(CHILE[g] * float(np.mean(v)) for g, v in groups.items())


def star_realistic(table):
    names = [n for n in table if REALISTIC in n and n.count("·") == 1]
    return bench.best_calculator(table, names, require_load=True) if names else None


def mark(ok):
    return "sí" if ok else "**no**"


def table_md(table, star, title):
    lines = [f"### {title}", "", f"{len(next(iter(table.values())))} días comunes. ★ realista: **{star or '—'}**.", "",
             "| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 "
             "| Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] "
             "| Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |",
             "|" + "---|" * 20]
    for name, rows in table.items():
        s = summary(rows)
        d = bench.paired(rows, table[star]) if star and name != star else None
        b = bench.paired(rows, table[BASE]) if BASE in table and name != BASE else None
        lines.append(
            f"| {name}{' ★' if name == star else ''} | {s['personas']} | {s['tir']:.1f} % | {s['tbr70']:.2f} % | "
            f"{s['tbr54']:.2f} % | {s['s2']:.0f} % [{s['s2_lo']:.0f}; {s['s2_hi']:.0f}] | {s['ev54']:.1f} % | "
            f"{s['rescates']:.2f} | {s['bolos']:.1f} | {s['colaciones']:.1f} | {s['despertar']:.0f} % | {s['tar180']:.1f} % | "
            f"{s['tar250']:.1f} % | {bench.fmt_diff(d)} | {bench.fmt_diff(b)} | {mark(s['s1'])} | {mark(s['s2_ok'])} | "
            f"{mark(s['s3'])} | {mark(s['carga'])} | {mark(s['noche'])} |")
    return lines


def verdict(table, star, name):
    """El orden de METAS.md (1 → 2 → 3) para una estrategia contra la ★ realista."""
    s = summary(table[name])
    lines = [f"**{name}** contra la ★ realista ({star}):"]
    lvl1 = s["s1"] and s["s2_ok"] and s["s3"]
    lines.append(f"- Nivel 1 (seguridad): {'cumple' if lvl1 else '**no cumple**'} — S1 bajo 70 {s['tbr70']:.2f} % y bajo 54 "
                 f"{s['tbr54']:.2f} %; S2 {s['s2']:.0f} % de las personas [{s['s2_lo']:.0f}; {s['s2_hi']:.0f}]; S3 "
                 f"{s['ev54']:.1f} % de las noches con evento < 54.")
    if "s2_cl" in s:
        lines.append(f"  Reponderado a Chile: bajo 70 {s['tbr70_cl']:.2f} %, bajo 54 {s['tbr54_cl']:.2f} %, S2 {s['s2_cl']:.0f} %.")
    if not lvl1:
        return lines + ["- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).", ""]
    lvl2 = s["carga"] and s["noche"]
    lines.append(f"- Nivel 2 (carga): {'cumple' if lvl2 else '**no cumple**'} — {s['rescates']:.2f} rescates, "
                 f"{s['bolos']:.1f} bolos y {s['colaciones']:.1f} colaciones al día; {s['despertar']:.0f} % de las noches con "
                 f"algún despertar.")
    if not lvl2:
        return lines + ["- Nivel 3: no se juzga.", ""]
    if star and star in table:
        d = bench.paired(table[name], table[star])
        wd = weighted_diff(table[name], table[star])
        e1 = d is not None and d[1] > GOALS["e1"]
        better = d is not None and d[1] > 0
        lines.append(f"- Nivel 3 (eficacia): E1 Δ TIR {bench.fmt_diff(d)}: {'no inferior' if e1 else '**no demuestra no inferioridad**'}"
                     f"{' y mejor' if better else ''}{' (clínicamente relevante: ≥ +5)' if d and d[0] >= 5 else ''}."
                     + (f" Reponderado a Chile: {wd:+.1f}." if wd is not None else ""))
        lines.append(f"  E2: {s['tir70']:.0f} % de las personas con TIR > 70 % (★: {summary(table[star])['tir70']:.0f} %).")
    if BASE in table:
        lines.append(f"  E3: Δ TIR contra su política base {bench.fmt_diff(bench.paired(table[name], table[BASE]))}.")
    return lines + [""]


def choose_night(table, cands):
    """Regla 5 de METAS.md, sección 7: nivel 1, después nivel 2 (con noches con despertar ≤ 10 %) y el mayor TIR."""
    st = {n: summary(table[n]) for n in cands}
    safe = [n for n in cands if st[n]["s1"] and st[n]["s2_ok"] and st[n]["s3"]]
    if not safe:
        n = min(cands, key=lambda n: st[n]["tbr70"])
        return n, "ninguno cumple el nivel 1; se informa el de menos tiempo bajo 70 y se declara"
    load = [n for n in safe if st[n]["carga"] and st[n]["noche"]]
    if load:
        n = max(load, key=lambda n: st[n]["tir"])
        return n, f"cumple los niveles 1 y 2 con el mayor TIR ({st[n]['tir']:.1f} %)"
    n = min(safe, key=lambda n: st[n]["despertar"])
    return n, f"ninguno cumple el nivel 2; es el de menos noches con despertar ({st[n]['despertar']:.0f} %)"


def comparators(world_tests):
    t1 = next(vs for tid, _, _, vs in world_tests if tid == "T1")
    return [v.name for v in t1 if REALISTIC in v.name or v.name in (MAIN, BASE, SMART_A)]


def analyze(rows, world, seeds):
    tests = battery(world)
    comp = comparators(tests)
    out = [f"## {world}", ""]
    for tid, prio, exercise_only, vs in tests:
        names = [v.name for v in vs] if tid == "T1" else list(dict.fromkeys(comp + [v.name for v in vs]))
        sub = [r for r in rows if not exercise_only or r["sesion"] in EXERCISE_DAYS]
        table, n = bench.select(sub, world, seeds, names)
        table = {k: v for k, v in table.items() if v}
        if not table or n == 0:
            out += [f"### {tid}: sin datos", ""]
            continue
        star = star_realistic(table)
        out += table_md(table, star, f"{tid} (prioridad {prio}{', días con ejercicio' if exercise_only else ''})") + [""]
        if tid == "T1" and MAIN in table:
            out += verdict(table, star, MAIN)
        if tid == "T11":
            cands = [v.name for v in vs if v.name in table]
            for name in cands:
                out += verdict(table, star, name)
            if world == "cohorte" and cands:
                chosen, why = choose_night(table, cands)
                out += [f"**Elección de la noche (METAS.md, sección 7, regla 5): {chosen}** — {why}", ""]
    return out


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--carpeta", required=True, help="carpeta bajo docs/experimentos con runs.csv (o con tramos)")
    ap.add_argument("--semillas", choices=[TUNE, EVAL], default=EVAL)
    args = ap.parse_args()
    base = bench.OUT / args.carpeta
    paths = [base / "runs.csv"] if (base / "runs.csv").exists() else sorted(base.rglob("*_*-*/runs.csv"))
    rows = [r for p in paths for r in bench.load_runs(str(p.parent.relative_to(bench.OUT)))]
    if not rows:
        sys.exit(f"no hay resultados en {base}")
    lines = [f"# Análisis por prueba · {args.carpeta}", "",
             "Generado por `pruebas_finales/analizar.py` con las metas de `pruebas_finales/METAS.md`. Resultados "
             "**simulados**. Cada prueba se compara en los días que tienen todas sus estrategias.", ""]
    for world in ("cohorte", "uva", "mgipsim"):
        wrows = [r for r in rows if r["mundo"] == world]
        if wrows:
            lines += analyze(wrows, world, args.semillas)
    out = base / "analisis.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\n→ {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
