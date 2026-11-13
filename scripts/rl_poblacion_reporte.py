"""Análisis poblacional: RL frente al MPC y las calculadoras según los atributos fisiológicos de cada paciente.

Lee ``docs/experimentos_rl/poblacion_runs.csv`` (Deichmann original y modificado) y ``uva30_runs.csv`` (UVA/Padova,
30 personas). Por mundo y estrategia: TIR, tiempo bajo 70 (promedio, peor paciente y % de pacientes que cumplen
≤ 4 %), bajo 54, carga (rescates, colaciones, bolos) y Δ TIR pareado frente al mejor MPC (IC 95 % por bootstrap
sobre pacientes). Por atributo: correlación de Spearman entre el atributo y la ventaja del RL sobre el MPC
(Δ TIR y Δ tiempo bajo 70 por paciente), y tablas por grupo (adulto/niño; niño/adolescente/adulto).

Uso:  python scripts/rl_poblacion_reporte.py [--rl "RL v2"]
Escribe ``docs/experimentos_rl/poblacion_tablas.md`` y ``docs/figuras/rl_poblacion_*.png``.
"""

import argparse
import csv
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import warnings  # noqa: E402

from scipy.stats import spearmanr  # noqa: E402

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
import sys  # noqa: E402

sys.path.insert(0, str(ROOT))
POB = ROOT / "docs" / "experimentos_rl" / "poblacion_runs.csv"
UVA = ROOT / "docs" / "experimentos_rl" / "uva30_runs.csv"
OUT = ROOT / "docs" / "experimentos_rl" / "poblacion_tablas.md"
FIG = ROOT / "docs" / "figuras"
BEST = "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"
SHORT = {BEST: "Mejor MPC (realista)"}
NUM = ("tir", "tbr70", "tbr54", "tar180", "rescates", "ingestas", "inyecciones")
ORDER = ["Reglas 500/1800", "Habitual (titulada)", "Calculadora inteligente", "Base del RL", "MPC R1 (M30)", BEST, "RL presets", "RL v1-K", "RL v3", "RL v4",
         "RL v1", "RL v2"]


def load(path, world_key, patient_key, attrs):
    if not path.exists():
        return {}
    data = {}
    for r in csv.DictReader(open(path)):
        for k in NUM + tuple(attrs):
            r[k] = float(r[k])
        if "p1" in r and "p3" in r:   # tipo de paciente de la biblioteca de presets (rl/presets.py)
            from rl.presets import NAMES, preset_of
            k_ = preset_of({"p1": float(r["p1"]), "p3": float(r["p3"])})
            r["tipo"] = f"{k_}: {NAMES[k_]}"
        w = r[world_key] if world_key else "UVA/Padova"
        data.setdefault(w, {}).setdefault(r["estrategia"], {})[(r[patient_key], int(r["seed"]))] = r
    # solo los días que tienen todas las estrategias del mundo
    for w, table in data.items():
        keys = set.intersection(*(set(v) for v in table.values()))
        data[w] = {n: {k: v[k] for k in keys} for n, v in table.items()}
    return data


def per_patient(rows):
    out = {}
    for (p, _), r in rows.items():
        out.setdefault(p, []).append(r)
    return {p: {k: float(np.mean([r[k] for r in rs])) for k in NUM} | {"_rows": rs[0]} for p, rs in out.items()}


def stats(rows):
    pp = per_patient(rows)
    tbr = np.array([v["tbr70"] for v in pp.values()])
    a = {k: float(np.mean([r[k] for r in rows.values()])) for k in NUM}
    a["worst"] = float(tbr.max())
    a["ok_pct"] = float(100 * np.mean(tbr <= 4.0))
    a["snacks"] = a["ingestas"] - a["rescates"]
    a["n_pat"] = len(pp)
    return a


def paired(rows, ref, key="tir"):
    groups = {}
    for k, r in rows.items():
        if k in ref:
            groups.setdefault(k[0], []).append(r[key] - ref[k][key])
    G = [np.array(v) for v in groups.values()]
    rng = np.random.default_rng(0)
    boot = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(3000)]
    wins = float(100 * np.mean([g.mean() > 0 for g in G]))
    return float(np.concatenate(G).mean()), *np.percentile(boot, [2.5, 97.5]), wins


def world_table(name, table):
    names = [n for n in ORDER if n in table]
    n_days = len(next(iter(table.values())))
    n_pat = stats(next(iter(table.values())))["n_pat"]
    lines = [f"### {name}", "", f"{n_days} días de {n_pat} pacientes, los mismos para todas las estrategias.", "",
             "| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | "
             "Colaciones/día | Bolos/día | Δ TIR vs mejor MPC [IC 95 %] | Pacientes donde gana al mejor MPC |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in names:
        s = stats(table[n])
        d = paired(table[n], table[BEST]) if n != BEST and BEST in table else None
        dd = "—" if d is None else f"{d[0]:+.1f} [{d[1]:+.1f}; {d[2]:+.1f}]"
        win = "—" if d is None else f"{d[3]:.0f} %"
        b = "**" if n.startswith("RL") else ""
        lines.append(f"| {b}{SHORT.get(n, n)}{b} | {s['tir']:.1f} % | {s['tbr70']:.1f} % ({s['worst']:.1f}) | "
                     f"{s['ok_pct']:.0f} % | {s['tbr54']:.2f} % | {s['tar180']:.1f} % | {s['rescates']:.1f} | "
                     f"{s['snacks']:.1f} | {s['inyecciones']:.1f} | {dd} | {win} |")
    return lines


def group_table(table, group_key, rl):
    names = [n for n in (BEST, "MPC R1 (M30)", "Calculadora inteligente", rl) if n in table]
    groups = sorted({r[group_key] for r in next(iter(table.values())).values()})
    lines = ["| Grupo | Pacientes | " + " | ".join(SHORT.get(n, n) for n in names) + " |",
             "|---|---|" + "---|" * len(names)]
    for g in groups:
        cells = []
        for n in names:
            rs = [r for r in table[n].values() if r[group_key] == g]
            cells.append(f"{np.mean([r['tir'] for r in rs]):.1f} / {np.mean([r['tbr70'] for r in rs]):.1f}")
        npat = len({r["paciente" if "paciente" in r else "persona"] for r in table[names[0]].values()
                    if r[group_key] == g})
        lines.append(f"| {g} | {npat} | " + " | ".join(cells) + " |")
    return lines


def type_table(table):
    """Por tipo de paciente: mejor MPC, política general (v1, v4) y la política especializada (presets)."""
    names = [n for n in (BEST, "MPC R1 (M30)", "RL v1", "RL v4", "RL presets") if n in table]
    tipos = sorted({r["tipo"] for r in next(iter(table.values())).values()})
    lines = ["| Tipo | Pacientes | " + " | ".join(SHORT.get(n, n) for n in names) + " | Δ TIR presets − v4 | Δ TIR presets − mejor MPC |",
             "|---|---|" + "---|" * (len(names) + 2)]
    for tp in tipos:
        cells = []
        for n in names:
            rs = [r for r in table[n].values() if r["tipo"] == tp]
            cells.append(f"{np.mean([r['tir'] for r in rs]):.1f} / {np.mean([r['tbr70'] for r in rs]):.1f}")
        keys = [k for k, r in table["RL presets"].items() if r["tipo"] == tp]
        sub = lambda n: {k: table[n][k] for k in keys}
        d1 = paired(sub("RL presets"), sub("RL v4")) if "RL v4" in table else None
        d2 = paired(sub("RL presets"), sub(BEST))
        npat = len({k[0] for k in keys})
        fmt = lambda d: "—" if d is None else f"{d[0]:+.1f} [{d[1]:+.1f}; {d[2]:+.1f}]"
        lines.append(f"| {tp} | {npat} | " + " | ".join(cells) + f" | {fmt(d1)} | {fmt(d2)} |")
    return lines


def attribute_effects(table, rl, attrs, pkey):
    """Spearman entre cada atributo y la ventaja del RL sobre el mejor MPC (por paciente)."""
    a, b = per_patient(table[rl]), per_patient(table[BEST])
    pats = sorted(set(a) & set(b))
    dtir = np.array([a[p]["tir"] - b[p]["tir"] for p in pats])
    dtbr = np.array([a[p]["tbr70"] - b[p]["tbr70"] for p in pats])
    rl_tbr = np.array([a[p]["tbr70"] for p in pats])
    lines = ["| Atributo | Rango | ρ con Δ TIR (RL − MPC) | ρ con Δ bajo 70 (RL − MPC) | ρ con bajo 70 del RL |",
             "|---|---|---|---|---|"]
    vals = {}
    for at, label in attrs:
        x = np.array([a[p]["_rows"][at] for p in pats])
        vals[at] = x
        r1, p1 = spearmanr(x, dtir)
        r2, p2 = spearmanr(x, dtbr)
        r3, p3 = spearmanr(x, rl_tbr)

        def f(r, p):
            return f"{r:+.2f}{'*' if p < 0.05 else ''}"
        lines.append(f"| {label} | {x.min():.3g}–{x.max():.3g} | {f(r1, p1)} | {f(r2, p2)} | {f(r3, p3)} |")
    lines += ["", "\\* p < 0,05 (Spearman, por paciente)."]
    return lines, pats, dtir, dtbr, vals


def scatter(fig_name, panels, title):
    fig, axes = plt.subplots(1, len(panels), figsize=(4.2 * len(panels), 3.6))
    axes = np.atleast_1d(axes)
    for ax, (x, y, xl, yl, logx, groups) in zip(axes, panels):
        if groups is not None:
            for g in sorted(set(groups)):
                m = np.array(groups) == g
                ax.scatter(x[m], y[m], s=22, alpha=0.8, label=g)
            ax.legend(fontsize=7)
        else:
            ax.scatter(x, y, s=22, alpha=0.8)
        ax.axhline(0, color="k", lw=0.8, ls=":")
        if logx:
            ax.set_xscale("log")
            ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / fig_name, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rl", default="RL v2")
    args = ap.parse_args()
    rl = args.rl
    pob_attrs = [("peso", "Peso [kg]"), ("p3", "Sensibilidad a la insulina p3"), ("p1", "Efectividad de la glucosa p1"),
                 ("Gb", "Glucosa basal Gb [mg/dL]"), ("basal_por_kg", "Basal [U/kg/día]"),
                 ("carbs_dia", "Carbohidratos [g/día]"), ("b_ejercicio", "Respuesta al ejercicio b")]
    uva_attrs = [("edad", "Edad [años]"), ("peso", "Peso [kg]"), ("tdi", "Insulina diaria total [U]"),
                 ("cr", "CR [g/U]"), ("cf", "CF [mg/dL/U]"), ("basal", "Basal [U/día]")]
    D = load(POB, "mundo", "paciente", [a for a, _ in pob_attrs])
    U = load(UVA, None, "persona", [a for a, _ in uva_attrs])
    lines = []
    for w, label in (("modificado", "Deichmann modificado (mundo de prueba)"), ("original", "Deichmann original")):
        if w not in D:
            continue
        T = D[w]
        lines += world_table(label, T) + [""]
        if rl in T and BEST in T:
            lines += ["TIR / bajo 70 [%] por origen del paciente:", ""] + group_table(T, "grupo", rl) + [""]
            if "RL presets" in T:
                lines += ["TIR / bajo 70 [%] por tipo de paciente (preset):", ""] + type_table(T) + [""]
            tab, pats, dtir, dtbr, vals = attribute_effects(T, rl, pob_attrs, "paciente")
            lines += [f"Qué explica la ventaja de {rl} sobre el mejor MPC ({len(pats)} pacientes):", ""] + tab + [""]
            grp = [per_patient(T[rl])[p]["_rows"]["grupo"] for p in pats]
            scatter(f"rl_poblacion_{w}.png",
                    [(vals["p3"], dtir, "p3 (sensibilidad)", "Δ TIR RL − MPC [puntos]", True, grp),
                     (vals["peso"], dtir, "Peso [kg]", "Δ TIR RL − MPC [puntos]", False, grp),
                     (vals["p3"], dtbr, "p3 (sensibilidad)", "Δ bajo 70 RL − MPC [puntos]", True, grp)],
                    f"{label}: ventaja de {rl} sobre el mejor MPC por paciente")
    if "UVA/Padova" in U:
        T = U["UVA/Padova"]
        lines += world_table(f"UVA/Padova ({stats(next(iter(T.values())))['n_pat']} personas preparadas de 30)", T) + [""]
        if rl in T and BEST in T:
            lines += ["TIR / bajo 70 [%] por grupo:", ""] + group_table(T, "grupo", rl) + [""]
            tab, pats, dtir, dtbr, vals = attribute_effects(T, rl, uva_attrs, "persona")
            lines += [f"Qué explica la ventaja de {rl} sobre el mejor MPC ({len(pats)} personas):", ""] + tab + [""]
            grp = [per_patient(T[rl])[p]["_rows"]["grupo"] for p in pats]
            scatter("rl_poblacion_uva.png",
                    [(vals["edad"], dtir, "Edad [años]", "Δ TIR RL − MPC [puntos]", False, grp),
                     (vals["tdi"], dtir, "Insulina diaria total [U]", "Δ TIR RL − MPC [puntos]", False, grp),
                     (vals["edad"], dtbr, "Edad [años]", "Δ bajo 70 RL − MPC [puntos]", False, grp)],
                    f"UVA/Padova: ventaja de {rl} sobre el mejor MPC por persona")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
