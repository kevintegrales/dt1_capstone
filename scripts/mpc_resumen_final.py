"""Resumen unificado del MPC (decisión M33): las estrategias de mpc/presets.py en los dos mundos, con los mismos criterios.

Lee las simulaciones ya hechas (no simula nada):

* mundo de Deichmann: ``docs/experimentos_mpc/runs.csv``, semillas de evaluación (6 pacientes × 5 tipos de día × 10);
* UVA/Padova: ``docs/uva_gemelo/runs.csv`` (15 personas × 10 días, sin ejercicio).

Criterios (mpc/presets.py): metas clínicas (bajo 70 ≤ 4 % en promedio y en el peor paciente, bajo 54 ≤ 1 %), carga
realista (≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día) y diferencia pareada de TIR contra las reglas 500/1800 y la
calculadora inteligente.

Uso:  python scripts/mpc_resumen_final.py   → docs/resultados_mpc_final.md y docs/figuras/mpc_final.png
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mpc.presets import PRESETS, grid_presets  # noqa: E402

DOC = ROOT / "docs" / "resultados_mpc_final.md"
FIG = ROOT / "docs" / "figuras" / "mpc_final.png"
D_RUNS = ROOT / "docs" / "experimentos_mpc" / "runs.csv"
U_RUNS = ROOT / "docs" / "uva_gemelo" / "runs.csv"
EVAL_BASE = 500_000

# Nombre unificado → (etapa, variante) en el mundo de Deichmann y estrategia en UVA/Padova
SOURCES = {
    "Reglas 500/1800": (("rescates_conf", "reglas 500/1800"), "reglas 500/1800"),
    "Reglas 500/1500": (("rescates_conf", "reglas 500/1500"), "reglas 500/1500"),
    "Calculadora calibrada + stock": (("rescates_conf", "calc + stock + regla"), "calibrada + stock + regla"),
    "Calculadora inteligente": (("realista_conf", "calc inteligente, 3 lecturas"), "calc inteligente (3 lecturas)"),
    "Habitual (titulada)": (None, "habitual (titulada)"),
    "MPC R1 (M30)": (("rescates_conf", "R1 + rescates ≤ 3"), "MPC ajuste actual"),
    "MPC R1 realista": (("realista_conf", "R1 realista, 3 lecturas"), "MPC R1 realista (3 lecturas)"),
    "MPC conservadora realista": (("realista_conf", "conservadora realista, 3 lecturas"),
                                  "MPC conservadora realista (3 lecturas)"),
}
for g in grid_presets():
    SOURCES[g.name] = (("grilla_conf", g.name), g.name)
CALCS = ("Reglas 500/1800", "Reglas 500/1500", "Calculadora calibrada + stock", "Calculadora inteligente",
         "Habitual (titulada)")
REF_RULES, REF_SMART = "Reglas 500/1800", "Calculadora inteligente"
NUM = ("tir", "tbr70", "tbr54", "tar180", "rescates", "ingestas", "inyecciones", "insulina")


def read(path):
    if not path.exists():
        return []
    rows = list(csv.DictReader(open(path, newline="")))
    for r in rows:
        for k in NUM + ("seed",):
            if k in r and r[k] != "":
                r[k] = float(r[k])
    return rows


def world_rows():
    d_all, u_all = read(D_RUNS), read(U_RUNS)
    D, U = {}, {}
    for name, (d_key, u_key) in SOURCES.items():
        if d_key:
            rows = [r for r in d_all if r["etapa"] == d_key[0] and r["variante"] == d_key[1]
                    and r["seed"] >= EVAL_BASE and r["seed"] < EVAL_BASE + 100_000]
            if rows:
                D[name] = {(r["paciente"], int(r["seed"])): r for r in rows}
        rows = [r for r in u_all if r["estrategia"] == u_key]
        if rows:
            U[name] = {(r["persona"], int(r["seed"])): r for r in rows}
    return D, U


def shared(table):
    """Solo los días que tienen todas las estrategias del mundo."""
    keys = set.intersection(*(set(v) for v in table.values())) if table else set()
    return {n: {k: v[k] for k in keys} for n, v in table.items()}, len(keys)


def stats(rows):
    rs = list(rows.values())
    a = {k: np.array([r[k] for r in rs]) for k in NUM}
    by_p = {}
    for (p, _), r in rows.items():
        by_p.setdefault(p, []).append(r)
    worst = max(np.mean([r["tbr70"] for r in v]) for v in by_p.values())
    s = {k: float(a[k].mean()) for k in NUM}
    s["worst"] = float(worst)
    s["p90"] = float(np.percentile(a["rescates"], 90))
    s["snacks"] = s["ingestas"] - s["rescates"]
    s["inj_max"] = float(a["inyecciones"].max())
    s["metas"] = s["tbr70"] <= 4 and worst <= 4 and s["tbr54"] <= 1
    s["carga"] = s["rescates"] <= 2 and s["inyecciones"] <= 6 and s["snacks"] <= 3
    return s


def paired(rows, ref):
    """Δ TIR media e IC 95 % (bootstrap por paciente)."""
    groups = {}
    for k, r in rows.items():
        if k in ref:
            groups.setdefault(k[0], []).append(r["tir"] - ref[k]["tir"])
    G = [np.array(v) for v in groups.values()]
    if not G:
        return None
    rng = np.random.default_rng(0)
    boot = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(4000)]
    return float(np.concatenate(G).mean()), *np.percentile(boot, [2.5, 97.5])


def fmt_d(d):
    return "—" if d is None else f"{d[0]:+.1f} [{d[1]:+.1f}; {d[2]:+.1f}]"


def table(world, title, n_days, unit):
    lines = [f"### {title}", "", f"{n_days} {unit}, los mismos para todas las estrategias.", "",
             "| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día (p90) | Colaciones/día | "
             "Bolos/día (máx.) | Δ TIR vs reglas 500/1800 | Δ TIR vs calc. inteligente | Metas | Carga realista |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, rows in world.items():
        s = stats(rows)
        d1 = paired(rows, world[REF_RULES]) if name != REF_RULES and REF_RULES in world else None
        d2 = paired(rows, world[REF_SMART]) if name != REF_SMART and REF_SMART in world else None
        lines.append(f"| {name} | {s['tir']:.1f} % | {s['tbr70']:.1f} % ({s['worst']:.1f}) | {s['tbr54']:.2f} % | "
                     f"{s['tar180']:.1f} % | {s['rescates']:.1f} ({s['p90']:.0f}) | {s['snacks']:.1f} | "
                     f"{s['inyecciones']:.1f} ({s['inj_max']:.0f}) | {fmt_d(d1)} | {fmt_d(d2)} | "
                     f"{'sí' if s['metas'] else 'no'} | {'sí' if s['carga'] else 'no'} |")
    return lines


def best(world):
    """La mejor estrategia del MPC: cumple metas y carga; la de más TIR."""
    cands = [(stats(rows)["tir"], n) for n, rows in world.items()
             if n.startswith("MPC") and stats(rows)["metas"] and stats(rows)["carga"]]
    return max(cands)[1] if cands else None


def figure(D, U):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2), dpi=200)
    for ax, (world, title) in zip(axes, ((D, "Mundo de Deichmann (300 días)"), (U, "UVA/Padova (15 personas, 150 días)"))):
        ax.axvspan(0, 2.0, color="#eef4fb", zorder=0)
        ax.text(0.05, 0.03, "≤ 2 rescates al día", transform=ax.transAxes, fontsize=7, color="#52514e")
        for name, rows in world.items():
            if name.startswith("MPC realista ·"):
                continue
            s = stats(rows)
            calc = name in CALCS
            ax.scatter(s["rescates"], s["tir"], s=60, color="#eb6834" if calc else "#2a78d6",
                       marker="s" if calc else "o", edgecolor="#fcfcfb", linewidth=1.5, zorder=3)
            ax.annotate(name.replace("Calculadora", "Calc.").replace("MPC ", ""), (s["rescates"], s["tir"]),
                        xytext=(5, 3), textcoords="offset points", fontsize=6.5)
        grid = [(stats(r)["rescates"], stats(r)["tir"]) for n, r in world.items() if n.startswith("MPC realista ·")]
        if grid:
            ax.scatter(*zip(*grid), s=24, color="#2a78d6", alpha=0.45, zorder=2, label="grilla del MPC realista")
            ax.legend(fontsize=6.5, frameon=False, loc="lower right")
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlabel("Rescates por día", fontsize=8, color="#52514e")
        ax.set_ylabel("Tiempo en rango 70–180 [%]", fontsize=8, color="#52514e")
        ax.grid(color="#e4e3df", lw=0.6)
        ax.tick_params(labelsize=7)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG)
    plt.close(fig)


def main():
    D, U = world_rows()
    D, nd = shared(D)
    U, nu = shared(U)
    lines = ["# Resultados del MPC: resumen unificado", "",
             "> Generado por `scripts/mpc_resumen_final.py` a partir de las simulaciones guardadas. No editar a mano.", "",
             "Mismas estrategias (configuración en `mpc/presets.py`) y mismos criterios en los dos mundos. **Metas**: "
             "bajo 70 ≤ 4 % en promedio y en el peor paciente, y bajo 54 ≤ 1 %. **Carga realista**: ≤ 2 rescates, ≤ 6 "
             "bolos y ≤ 3 colaciones al día, en promedio (literatura + 1). Δ TIR: diferencia pareada por día, con IC "
             "95 % por bootstrap sobre pacientes.", "", "## Estrategias", "",
             "| Estrategia | Qué es |", "|---|---|"]
    for name in SOURCES:
        p = PRESETS.get(name)
        if p is None and not name.startswith("MPC realista ·"):
            desc = "La calculadora de la persona, titulada semana a semana (solo UVA/Padova)"
        elif p is None:
            continue
        else:
            desc = p.description
        lines.append(f"| {name} | {desc} |")
    lines += ["| MPC realista · … | Grilla M33: presupuesto diario de TBR (ninguno, 2 % o 3 %) × rescates (≤ 1,5 o ≤ 2) "
              "× colaciones (≤ 2 o ≤ 3); 3 lecturas y topes realistas |", "", "## Resultados", ""]
    lines += table(D, "Mundo de Deichmann", nd, "días (6 pacientes × 5 tipos de día × 10)") + [""]
    lines += table(U, "UVA/Padova", nu, "días (15 personas × 10, sin ejercicio)") + [""]
    lines += ["![TIR contra rescates](figuras/mpc_final.png)", "", "## La mejor estrategia del MPC hoy", "",
              "Entre las que cumplen metas y carga realista, la de más TIR:", "",
              f"- Mundo de Deichmann: **{best(D) or 'ninguna'}**.", f"- UVA/Padova: **{best(U) or 'ninguna'}**.", ""]
    both = [n for n in D if n in U and n.startswith("MPC") and all(stats(w[n])["metas"] and stats(w[n])["carga"]
                                                                    for w in (D, U))]
    both.sort(key=lambda n: -(stats(D[n])["tir"] + stats(U[n])["tir"]))
    lines += ["Cumplen metas y carga en **los dos mundos** (ordenadas por TIR promedio de ambos): "
              + ("; ".join(f"{n} ({stats(D[n])['tir']:.1f} % y {stats(U[n])['tir']:.1f} %)" for n in both) or "ninguna")
              + ".", ""]
    DOC.write_text("\n".join(lines) + "\n")
    figure(D, U)
    print(f"Listo: {DOC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
