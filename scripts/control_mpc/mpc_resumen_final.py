"""Resumen unificado del MPC (decisión M33): las estrategias de mpc/presets.py en los dos mundos, con los mismos criterios.

Lee las simulaciones ya hechas (no simula nada):

* mundo de Deichmann: ``resultados/diseno_mpc/runs.csv``, semillas de evaluación (6 pacientes × 5 tipos de día × 10);
* UVA/Padova: ``resultados/diseno_mpc/uva_gemelo/runs.csv`` (15 personas × 10 días, sin ejercicio).

Criterios (mpc/presets.py): metas clínicas (bajo 70 ≤ 4 % en promedio y en el peor paciente, bajo 54 ≤ 1 %), carga
realista (≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día) y diferencia pareada de TIR contra las reglas 500/1800 y la
calculadora inteligente.

Uso:  python scripts/control_mpc/mpc_resumen_final.py   → resultados/diseno_mpc/resultados_mpc_final.md y resultados/diseno_mpc/figuras/mpc_final.png
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc.config import MPCConfig  # noqa: E402
from mpc.presets import PRESETS, grid_presets  # noqa: E402

DOC = ROOT / "resultados" / "diseno_mpc" / "resultados_mpc_final.md"
FIG = ROOT / "resultados" / "diseno_mpc" / "figuras" / "mpc_final.png"
D_RUNS = ROOT / "resultados" / "diseno_mpc" / "runs.csv"
U_RUNS = ROOT / "resultados" / "diseno_mpc" / "uva_gemelo" / "runs.csv"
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
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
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


def h(minutes):
    return f"{minutes / 60:g} h".replace(".", ",")


def params_table(names):
    """Qué mira y qué tolera cada estrategia del MPC (desde mpc/presets.py y MPCConfig): lo común y lo que cambia."""
    from mpc.config import CalculatorSettings
    allp = {**PRESETS, **{g.name: g for g in grid_presets()}}
    c0 = MPCConfig()
    lines = [f"**Común a todos los MPC.** Mira **{h(c0.horizon_meal)}** hacia adelante en cada comida y en cada revisión "
             f"(cada 30 min); a la hora de dormir (22:30), **hasta las 7:00 (~8,5 h)**; en una alarma, {h(c0.horizon_alarm)}; "
             f"antes del ejercicio, hasta el fin de la sesión + {h(c0.horizon_after_exercise)} (máximo {h(c0.horizon_max)}). "
             f"**Tolera por decisión**: tiempo esperado bajo 70 ≤ {100 * c0.tbr70_max:g} % del horizonte y bajo 54 ≤ "
             f"{100 * c0.tbr54_max:g} %, con cota al {100 * c0.confidence:g} % sobre 200 escenarios, y el escenario nominal "
             f"nunca bajo {c0.severe:g} mg/dL. Elige dosis de 0 a 10 U en pasos de 1 U (en comidas, hasta la calculadora + "
             "3 U), carbohidratos extra de 0 a 45 g y, en comidas, inyectar ahora o en 15 o 30 min. Objetivo: menos tiempo "
             "sobre 180.", "", "**Lo que cambia entre ellos:**", "",
             "| MPC | Presupuesto diario bajo 70 | Rescates al día | Alarma predictiva (pronóstico < 70 en 30 min) | "
             "Regla de rescate (15 g) | Topes al día |", "|---|---|---|---|---|---|"]
    for n in names:
        p = allp.get(n)
        if p is None or p.kind != "mpc":
            continue
        c = p.mpc_config()
        calc = CalculatorSettings(**p.calc_over)
        budget = (f"{100 * c.tbr_daily_target:g} % del día (relaja el 4 % si el día va bien)" if c.tbr_daily_budget
                  else "no (siempre ≤ 4 %)")
        resc = f"≤ {c.rescue_budget:g}".replace(".", ",") if c.rescue_budget else "sin límite"
        alarm = (f"si CGM < {c.alarm_cgm_max:g}, bajando, {c.alarm_confirm} lecturas seguidas" if c.alarm_cgm_max
                 else "siempre")
        rule = ("3 lecturas bajo 70 (o 1 bajo 55), no si sube" if calc.rescue_confirm >= 3
                else "1 lectura bajo 70, no repite si sube" if calc.rescue_smart else "1 lectura bajo 70, cada 15 min")
        sf = p.safety
        caps = (f"≤ {sf.max_injections_stock} bolos, ≤ {sf.max_snacks_per_day} "
                + ("colaciones" if sf.snacks_exclude_rescues else "ingestas extra") if sf.stock else "sin topes")
        lines.append(f"| {n} | {budget} | {resc} | {alarm} | {rule} | {caps} |")
    return lines


BEST_NAME = "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"
SHORT = {"Reglas 500/1800": "Reglas 500/1800", "Reglas 500/1500": "Reglas 500/1500",
         "Calculadora calibrada + stock": "Calc. calibrada", "Calculadora inteligente": "Calc. inteligente",
         "Habitual (titulada)": "Habitual", "MPC R1 (M30)": "MPC R1", "MPC R1 realista": "MPC R1 realista",
         BEST_NAME: "MPC mejor"}
OFFS = {"Reglas 500/1500": (6, -10), "Habitual": (6, -10), "MPC mejor": (7, -11)}


def figure(D, U):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), dpi=200)
    for ax, (world, title) in zip(axes, ((D, "Mundo de Deichmann (300 días)"), (U, "UVA/Padova (15 personas, 150 días)"))):
        ax.axvspan(0, 2.0, color="#eef4fb", zorder=0)
        ax.text(0.02, 0.97, "zona ≤ 2 rescates al día", transform=ax.transAxes, fontsize=7, color="#52514e", va="top")
        for name, rows in world.items():
            if name not in SHORT:
                continue
            s = stats(rows)
            calc = name in CALCS
            best = name == BEST_NAME
            ax.scatter(s["rescates"], s["tir"], s=110 if best else 55, color="#eb6834" if calc else "#2a78d6",
                       marker="s" if calc else ("*" if best else "o"), edgecolor="#fcfcfb", linewidth=1.2, zorder=3)
            dx, dy = OFFS.get(SHORT[name], (6, 3))
            ax.annotate(SHORT[name], (s["rescates"], s["tir"]), xytext=(dx, dy), textcoords="offset points",
                        fontsize=7, fontweight="bold" if best else "normal")
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlabel("Rescates por día", fontsize=8, color="#52514e")
        ax.set_ylabel("Tiempo en rango 70–180 [%]", fontsize=8, color="#52514e")
        ax.set_xlim(0, 6.2)
        ax.grid(color="#e4e3df", lw=0.6)
        ax.tick_params(labelsize=7)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].scatter([], [], marker="s", color="#eb6834", label="Calculadora")
    axes[0].scatter([], [], marker="o", color="#2a78d6", label="MPC")
    axes[0].legend(fontsize=7, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIG)
    plt.close(fig)


def main():
    D, U = world_rows()
    D, nd = shared(D)
    U, nu = shared(U)
    lines = ["# Resultados del MPC: resumen unificado", "",
             "> Generado por `scripts/control_mpc/mpc_resumen_final.py` a partir de las simulaciones guardadas. No editar a mano.", "",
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
    lines += ["![TIR contra rescates](figuras/mpc_final.png)", "", "## Qué mira y qué tolera cada MPC", ""]
    lines += params_table(list(D)) + [""]
    lines += ["## La mejor estrategia del MPC hoy", "",
              "Entre las que cumplen metas y carga realista, la de más TIR:", "",
              f"- Mundo de Deichmann: **{best(D) or 'ninguna'}**.", f"- UVA/Padova: **{best(U) or 'ninguna'}**.", ""]
    both = [n for n in D if n in U and n.startswith("MPC") and all(stats(w[n])["metas"] and stats(w[n])["carga"]
                                                                    for w in (D, U))]
    both.sort(key=lambda n: -(stats(D[n])["tir"] + stats(U[n])["tir"]))
    lines += ["Cumplen metas y carga en **los dos mundos** (ordenadas por TIR promedio de ambos): "
              + ("; ".join(f"{n} ({stats(D[n])['tir']:.1f} % y {stats(U[n])['tir']:.1f} %)" for n in both) or "ninguna")
              + ".", ""]
    relaxed = [n for n in D if n in U and n.startswith("MPC") and all(
        stats(w[n])["carga"] and stats(w[n])["tbr70"] <= 4 and stats(w[n])["tbr54"] <= 1 for w in (D, U))]
    relaxed.sort(key=lambda n: -(stats(D[n])["tir"] + stats(U[n])["tir"]))
    pick = both or relaxed
    if pick:
        n = pick[0]
        why = ("cumple las metas de hipoglicemia y la carga realista en los dos mundos" if both else
               "cumple la carga realista y las metas en promedio en los dos mundos (en UVA/Padova, la peor persona pasa "
               "el 4 % bajo 70)")
        box = [f"> **Lo que importa para la P3.** La mejor versión del MPC hoy es **{n}**: {why}."]
        for world, label in ((D, "Mundo de Deichmann"), (U, "UVA/Padova")):
            st = stats(world[n])
            r, sm = paired(world[n], world[REF_RULES]), paired(world[n], world[REF_SMART])
            box.append(f"> - **{label}:** TIR {st['tir']:.1f} %, bajo 70 {st['tbr70']:.1f} %, {st['rescates']:.1f} "
                       f"rescates, {st['snacks']:.1f} colaciones y {st['inyecciones']:.1f} bolos al día. "
                       f"Frente a las reglas 500/1800: {fmt_d(r)} puntos de TIR; frente a la calculadora inteligente: "
                       f"{fmt_d(sm)}.")
        lines[4:4] = box + [""]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    figure(D, U)
    print(f"Listo: {DOC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
