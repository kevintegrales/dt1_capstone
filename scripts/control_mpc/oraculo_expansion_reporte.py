"""Resumen de ``scripts/control_mpc/oraculo_expansion.py``: tablas, fronteras TIR–hipoglicemia y la figura.

Escribe resultados/oraculo/resultados_oraculo_expansion.md, resultados/oraculo/figuras/oraculo_fronteras.png y
resultados/oraculo/resumen.json (los números que cita el informe en LaTeX).
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import mpc_experiments as mx  # noqa: E402
import oraculo_expansion as oe  # noqa: E402

DOC = oe.ROOT / "resultados" / "oraculo" / "resultados_oraculo_expansion.md"
SUMMARY = oe.OUT / "resumen.json"
N_BOOT = 2000
TBR_TARGET = 4.0          # % del tiempo bajo 70 al que se comparan las fronteras (consenso)
METRICS = ("tir", "tbr70", "tbr54", "tar180", "rescates", "inyecciones", "ingestas")

CURVES = {   # nombre de la curva -> [(variante, parámetro)]
    "MPC final · gemelo (O0)": [("MPC final-O0" if t == 0.04 else f"MPC final-O0 · TBR {round(100 * t)} %", t)
                               for t in oe.TBR_LEVELS],
    "MPC final · oráculo (O1)": [("MPC final-O1" if t == 0.04 else f"MPC final-O1 · TBR {round(100 * t)} %", t)
                                for t in oe.TBR_LEVELS],
    "Calculadora · gemelo (calc-O0)": [(f"calc-O0 · dosis ×{k:g}", k) for k in oe.DOSE_FACTORS],
    "Calculadora · paciente real (calc-O1)": [(f"calc-O1 · dosis ×{k:g}", k) for k in oe.DOSE_FACTORS],
}


def by_variant(rows):
    out = {}
    for r in rows:
        out.setdefault(r["variante"], {})[int(r["seed"])] = r
    return out


def patients_of(seed):
    return (int(seed) - mx.EVAL_BASE) // 10_000 - 1


def mean_by(table, name, seeds, metric):
    return float(np.mean([table[name][s][metric] for s in seeds]))


def paired(table, a, b, seeds, metric, rng):
    """Diferencia media (a − b) e IC del 95 % remuestreando pacientes completos."""
    groups = {}
    for s in seeds:
        groups.setdefault(patients_of(s), []).append(table[a][s][metric] - table[b][s][metric])
    G = [np.array(v) for v in groups.values()]
    d = float(np.concatenate(G).mean())
    boot = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(N_BOOT)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return d, float(lo), float(hi)


def tir_at(points, target=TBR_TARGET):
    """TIR de la frontera a un tiempo bajo 70 dado: interpolación lineal entre los puntos ordenados por TBR.

    Fuera del rango probado devuelve NaN (no se extrapola)."""
    pts = sorted(points)
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    # envolvente creciente: si un punto más agresivo tiene menos TIR, no mejora la frontera
    y = np.maximum.accumulate(y)
    if target < x[0] or target > x[-1]:
        return float("nan")
    return float(np.interp(target, x, y))


def frontier_points(table, curve, seeds):
    return [(mean_by(table, n, seeds, "tbr70"), mean_by(table, n, seeds, "tir")) for n, _ in CURVES[curve]]


def frontier_compare(table, a, b, seeds, rng, target=TBR_TARGET):
    """TIR a 4 % bajo 70 de dos fronteras y su diferencia, con IC por bootstrap de pacientes."""
    groups = {}
    for s in seeds:
        groups.setdefault(patients_of(s), []).append(s)
    P = list(groups.values())
    base = (tir_at(frontier_points(table, a, seeds), target), tir_at(frontier_points(table, b, seeds), target))
    boot = []
    for _ in range(500):
        ss = [s for i in rng.integers(len(P), size=len(P)) for s in P[i]]
        boot.append(tir_at(frontier_points(table, a, ss), target) - tir_at(frontier_points(table, b, ss), target))
    boot = np.array(boot)
    boot = boot[np.isfinite(boot)]
    lo, hi = (np.percentile(boot, [2.5, 97.5]) if len(boot) > 50 else (np.nan, np.nan))
    return base[0], base[1], base[0] - base[1], float(lo), float(hi), len(boot)


def figure(table, seeds):
    import _style as st
    st.FIG_DIR = oe.ROOT / "resultados" / "oraculo" / "figuras"
    import matplotlib.pyplot as plt
    st.setup()
    style = {"MPC final · gemelo (O0)": (st.BLUE, "-", "o"), "MPC final · oráculo (O1)": (st.BLUE, "--", "s"),
             "Calculadora · gemelo (calc-O0)": (st.ORANGE, "-", "o"),
             "Calculadora · paciente real (calc-O1)": (st.ORANGE, "--", "s")}
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.axvspan(0, TBR_TARGET, color=st.SHADE, lw=0, zorder=0)
    ax.text(TBR_TARGET - 0.1, 0.02, "meta: ≤ 4 % bajo 70", transform=ax.get_xaxis_transform(), ha="right",
            fontsize=7, color=st.INK2)
    for curve, (color, ls, mk) in style.items():
        pts = [(mean_by(table, n, seeds, "tbr70"), mean_by(table, n, seeds, "tir"), par) for n, par in CURVES[curve]
               if n in table and all(s in table[n] for s in seeds)]
        if not pts:
            continue
        pts.sort()
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, ls=ls, marker=mk, ms=5.5, mec=st.SURFACE,
                mew=1.2, label=curve, zorder=3)
        for x, y, par in pts:
            lab = f"{round(100 * par)} %" if curve.startswith("MPC") else f"×{par:g}"
            ax.annotate(lab, (x, y), xytext=(4, -9 if curve.startswith("Calc") else 5), textcoords="offset points",
                        fontsize=6.5, color=st.INK2)
    for o, mk in ((2, "^"), (3, "D")):
        n = f"MPC final-O{o}"
        if n in table:
            x, y = mean_by(table, n, seeds, "tbr70"), mean_by(table, n, seeds, "tir")
            ax.plot([x], [y], marker=mk, ms=6.5, color=st.INK, ls="none", mec=st.SURFACE, mew=1.2,
                    label=f"MPC final · O{o}", zorder=4)
    ax.set_xlabel("Tiempo bajo 70 mg/dL [%]")
    ax.set_ylabel("Tiempo en rango 70–180 [%]")
    ax.set_xlim(left=0)
    ax.legend(loc="lower right", fontsize=7)
    ax.set_title("Fronteras TIR – hipoglicemia: gemelo contra oráculo")
    fig.text(0.01, -0.03, "Cada punto: promedio de 90 días (6 pacientes × 5 tipos de día × 3). MPC: límite de tiempo "
             "bajo 70 por decisión; calculadora: dosis × k.", fontsize=7, color=st.INK2)
    return st.save(fig, "oraculo_fronteras.png")


def fmt(x, nd=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}".replace(".", ",")


def report():
    rows = oe.load_runs()
    if not rows:
        print("sin resultados")
        return
    table = by_variant(rows)
    old = by_variant([r for r in mx.load_runs() if r["etapa"] == "oraculo"])
    rng = np.random.default_rng(830_000)
    all_seeds = sorted({int(r["seed"]) for r in rows})
    complete = [n for n in table if set(table[n]) >= set(all_seeds)]
    seeds = all_seeds
    day0 = sorted(s for s in seeds if (s - mx.EVAL_BASE) % 100 == 0)
    out = {"n_dias": len(seeds), "n_dias0": len(day0)}
    L = ["# Expansión del oráculo: MPC actual y fronteras", "",
         "Generado por `scripts/control_mpc/oraculo_expansion.py`. Resultados **simulados** en el mundo de prueba (6 pacientes × "
         f"5 tipos de día × 3 días = {len(seeds)} días, semillas de evaluación). Diferencias pareadas con IC del 95 % "
         "remuestreando pacientes.", ""]
    if len(complete) < len(table):
        L += [f"Incompletas: {sorted(set(table) - set(complete))}", ""]

    # --- 1. Oráculo con el MPC actual
    names = [f"MPC final-O{o}" for o in range(4)]
    if all(n in complete for n in names) and "calc-O0 · dosis ×1" in complete:
        L += ["## 1. Oráculo con el MPC actual", "",
              "| Estrategia | TIR | Bajo 70 | Bajo 54 | Sobre 180 | Rescates/día | Δ TIR vs O0 [IC 95 %] |",
              "|---|---|---|---|---|---|---|"]
        ref = "MPC final-O0"
        rows1 = [("calc-O0 · dosis ×1", "Calculadora en el gemelo (calc-O0)"),
                 ("calc-O1 · dosis ×1", "Calculadora en el paciente real (calc-O1)")] + [(n, n) for n in names]
        out["exp1"] = {}
        for n, lab in rows1:
            m = {k: mean_by(table, n, seeds, k) for k in METRICS}
            d = paired(table, n, ref, seeds, "tir", rng) if n != ref else (0, 0, 0)
            out["exp1"][n] = {**m, "d_tir": d}
            L.append(f"| {lab} | {fmt(m['tir'])} | {fmt(m['tbr70'])} | {fmt(m['tbr54'], 2)} | {fmt(m['tar180'])} | "
                     f"{fmt(m['rescates'])} | " + ("—" if n == ref else f"{fmt(d[0])} [{fmt(d[1])}; {fmt(d[2])}]") + " |")
        # contra la calculadora
        out["exp1_vs_calc"] = {n: paired(table, n, "calc-O0 · dosis ×1", seeds, "tir", rng) for n in names}
        out["exp1_vs_calc_tbr"] = {n: paired(table, n, "calc-O0 · dosis ×1", seeds, "tbr70", rng) for n in names}
        L += ["", "Δ TIR contra la calculadora en el gemelo: " + "; ".join(
            f"{n}: {fmt(v[0])} [{fmt(v[1])}; {fmt(v[2])}]" for n, v in out["exp1_vs_calc"].items()), ""]
        # comparación con el oráculo original en los 30 días compartidos
        oldn = [f"MPC-O{o}" for o in range(4)]
        if all(n in old for n in oldn):
            L += ["### Mismos 30 días que el oráculo original", "",
                  "| Nivel | MPC de M26 (original): TIR / bajo 70 | MPC final: TIR / bajo 70 |", "|---|---|---|"]
            out["exp1_day0"] = {}
            for o in range(4):
                a = [old[f"MPC-O{o}"][s] for s in day0]
                b = [table[f"MPC final-O{o}"][s] for s in day0]
                va = (np.mean([r["tir"] for r in a]), np.mean([r["tbr70"] for r in a]))
                vb = (np.mean([r["tir"] for r in b]), np.mean([r["tbr70"] for r in b]))
                out["exp1_day0"][f"O{o}"] = {"m26": va, "final": vb}
                L.append(f"| O{o} | {fmt(va[0])} / {fmt(va[1])} | {fmt(vb[0])} / {fmt(vb[1])} |")
            ca = np.mean([old["calc-O0"][s]["tir"] for s in day0])
            cb = np.mean([table["calc-O0 · dosis ×1"][s]["tir"] for s in day0])
            out["calc_day0_check"] = (float(ca), float(cb))
            L += ["", f"Control: calc-O0 original {fmt(ca)} % y aquí {fmt(cb)} % de TIR en esos 30 días "
                  "(deben coincidir: mismas semillas y calculadora).", ""]

    # --- 2. Fronteras
    if all(n in complete for c in CURVES.values() for n, _ in c):
        L += ["## 2. Fronteras TIR – tiempo bajo 70", "",
              "| Curva | Parámetro | TIR | Bajo 70 | Bajo 54 | Rescates/día |", "|---|---|---|---|---|---|"]
        out["curves"] = {}
        for curve, pts in CURVES.items():
            out["curves"][curve] = []
            for n, par in pts:
                m = {k: mean_by(table, n, seeds, k) for k in METRICS}
                out["curves"][curve].append({"par": par, **m})
                lab = f"TBR ≤ {round(100 * par)} %" if curve.startswith("MPC") else f"dosis ×{par:g}"
                L.append(f"| {curve} | {lab} | {fmt(m['tir'])} | {fmt(m['tbr70'])} | {fmt(m['tbr54'], 2)} | "
                         f"{fmt(m['rescates'])} |")
        L += ["", "### Fronteras al mismo riesgo", "",
              "TIR que logra cada frontera con un tiempo bajo 70 dado: interpolación lineal entre sus puntos (envolvente "
              "creciente, sin extrapolar). IC del 95 % por bootstrap de pacientes (se recalcula la curva completa en cada "
              "réplica; «réplicas» cuenta las que quedan dentro del rango de las dos curvas). Las curvas del MPC llegan "
              "hasta ≈ 2,8 % bajo 70 y las de la calculadora parten en ≈ 3,4 %: no se solapan.", "",
              "| Comparación | Bajo 70 | TIR A | TIR B | A − B [IC 95 %] | Réplicas |", "|---|---|---|---|---|---|"]
        out["frontier"] = {}
        for a, b, targets in (("MPC final · oráculo (O1)", "MPC final · gemelo (O0)", (1.5, 2.0, 2.5)),
                              ("Calculadora · paciente real (calc-O1)", "Calculadora · gemelo (calc-O0)", (4.0, 4.5))):
            for tg in targets:
                ta, tb, d, lo, hi, nb = frontier_compare(table, a, b, seeds, rng, tg)
                out["frontier"][f"{a} | {b} | {tg}"] = (ta, tb, d, lo, hi, nb)
                L.append(f"| {a} − {b} | {fmt(tg)} % | {fmt(ta)} | {fmt(tb)} | {fmt(d)} [{fmt(lo)}; {fmt(hi)}] | {nb} |")
        L += ["", "### MPC contra la calculadora, punto a punto", "",
              "Diferencias pareadas (MPC − calculadora) en los mismos 90 días.", "",
              "| MPC | Calculadora | Δ TIR [IC 95 %] | Δ bajo 70 [IC 95 %] | Δ rescates/día [IC 95 %] |", "|---|---|---|---|---|"]
        out["dominance"] = {}
        for a, b in (("MPC final-O0 · TBR 12 %", "calc-O0 · dosis ×1"), ("MPC final-O0 · TBR 12 %", "calc-O0 · dosis ×0.8"),
                     ("MPC final-O0", "calc-O0 · dosis ×0.8"), ("MPC final-O1 · TBR 12 %", "calc-O1 · dosis ×1"),
                     ("MPC final-O1 · TBR 8 %", "calc-O1 · dosis ×1")):
            r = {m: paired(table, a, b, seeds, m, rng) for m in ("tir", "tbr70", "rescates")}
            out["dominance"][f"{a} | {b}"] = r
            L.append(f"| {a} | {b} | " + " | ".join(f"{fmt(r[m][0])} [{fmt(r[m][1])}; {fmt(r[m][2])}]"
                                                   for m in ("tir", "tbr70", "rescates")) + " |")
        L.append("")
        figure(table, seeds)
        L += ["![Fronteras](figuras/oraculo_fronteras.png)", ""]
    DOC.write_text("\n".join(L), encoding="utf-8")
    SUMMARY.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(f"→ {DOC.relative_to(oe.ROOT)}")


if __name__ == "__main__":
    report()
