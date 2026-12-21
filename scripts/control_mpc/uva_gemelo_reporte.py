"""Reporte y figuras de ``scripts/control_mpc/uva_gemelo.py`` (decisión M31)."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from uva_gemelo import (DOC, FIG, FORECAST_DAYS, GROUP_LABEL, HABITUAL, HORIZONS, MPC_CURRENT, MPC_PRACTICE,
                        MPC_CONS_REAL, MPC_PRACTICE_RESCUE, MPC_PRACTICE_STOCK, MPC_R1_REAL, RULES, RULES_1500,  # noqa: E402
                        SMART_CALC_NAME,
                        STRATEGIES, TWIN_CALC, TWIN_STOCK, VERSIONS, group_of)

# Paleta de referencia validada (dataviz): una tonalidad por versión, en orden fijo.
COLORS = {"uva": "#0b0b0b", "persistencia": "#8a8984", "poblacion": "#eb6834", "ajustado": "#2a78d6",
          "p1_fijo": "#1baf7a", "glucagon": "#6250d6"}
LABEL = dict(VERSIONS)
LABEL.update({"uva": "Persona UVA/Padova", "persistencia": "Persistencia"})
MUTED, GRID = "#52514e", "#e4e3df"


def fmt(x, nd=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def by_group(prepared):
    out = {}
    for prep, extra in prepared:
        out.setdefault(group_of(prep.person), []).append((prep, extra))
    return out


def forecast_mean(items, key):
    """Promedio entre personas del RMSD por horizonte."""
    return {h: float(np.mean([extra["forecast"][key][h] for _, extra in items])) for h in HORIZONS}


def forecast_keys():
    keys = [("persistencia", "Persistencia («seguirá igual»)")]
    for k, lab in VERSIONS:
        if k != "glucagon":
            keys.append((f"{k}|solo", f"{lab} — modelo solo"))
    for k, lab in VERSIONS:
        keys.append((f"{k}|filtro", f"{lab} — con el filtro del MPC"))
    return keys


def write(prepared, resp, runs, elapsed):
    groups = by_group(prepared)
    lines = ["# El gemelo de Deichmann frente a personas UVA/Padova", "",
             f"> Generado por `scripts/control_mpc/uva_gemelo.py` ({elapsed / 60:.0f} min en esta corrida). No editar a mano. "
             "Todos los datos son simulados.", "",
             f"Personas: {len(prepared)} pacientes del simulador UVA/Padova 2008 (versión abierta *simglucose*): "
             + ", ".join(f"{len(v)} {GROUP_LABEL[g]}" for g, v in groups.items())
             + ". Sin ejercicio (ese modelo no lo tiene). Protocolo de la validación «como en la práctica» (M27–M28): "
             "terapia titulada, historial de 28 días y gemelo ajustado solo con ese historial.", ""]

    # ---- 1. ajuste
    lines += ["## 1. El gemelo ajustado", "",
              "p1: efectividad de la glucosa (cuánto baja la glucosa sola, sin insulina extra); p3: sensibilidad a la "
              "insulina; Gb: glucosa basal. RMSD del ajuste: error típico [mg/dL] del modelo contra el CGM del "
              "historial.", "",
              "| Persona | Peso [kg] | TIR del historial [%] | p1 libre | p3 libre | Gb libre | RMSD libre | "
              "p3 con p1 fijo | Gb con p1 fijo | RMSD con p1 fijo |", "|---|---|---|---|---|---|---|---|---|---|"]
    for prep, extra in prepared:
        f, g = prep.fit, extra["fit_p1"]
        lines.append(f"| {prep.person.name} | {prep.person.base.weight:.0f} | {prep.history.metrics['tir_pct']:.0f} | "
                     f"{f['p1']:.1e} | {f['p3']:.2e} | {f['Gb']:.0f} | {f['rmsd']:.1f} | {g['p3']:.2e} | "
                     f"{g['Gb']:.0f} | {g['rmsd']:.1f} |")
    n_zero = sum(prep.fit["p1"] < 1e-4 for prep, _ in prepared)
    lines += ["", f"p1 < 10⁻⁴ (prácticamente 0) en {n_zero} de {len(prepared)} personas. El valor de la población es "
              f"{prepared[0][1]['twin_p1'].params['p1']:.2e}.", ""]

    # ---- 2. pronóstico
    lines += ["## 2. ¿Cuánto se equivoca al predecir? (RMSD [mg/dL], promedio de las personas)", "",
              f"{FORECAST_DAYS} días nuevos por persona con la terapia habitual; un pronóstico "
              "cada 30 min. «Modelo solo»: el gemelo parte de la lectura de CGM y simula con lo registrado. «Con el "
              "filtro del MPC»: el filtro de Kalman corrige el estado (y la perturbación) con cada lectura, como lo usa "
              "el MPC.", ""]
    for g, items in list(groups.items()) + [("todos", prepared)]:
        title = GROUP_LABEL.get(g, "todas las personas")
        lines += [f"**{title.capitalize()}**", "", "| Pronóstico | " + " | ".join(f"{h} min" for h in HORIZONS) + " |",
                  "|---|" + "---|" * len(HORIZONS)]
        for key, lab in forecast_keys():
            vals = forecast_mean(items, key)
            lines.append(f"| {lab} | " + " | ".join(fmt(vals[h]) for h in HORIZONS) + " |")
        lines.append("")

    # ---- 3. respuestas
    if resp:
        lines += ["## 3. Respuesta a una comida y a un bolo (mediana de las personas)", "",
                  "Desde el equilibrio con la basal: una comida de 50 g sin bolo, o un bolo de 0,05 U/kg en ayunas. "
                  "Cambio máximo de la glucosa [mg/dL] y minuto en que ocurre.", "",
                  "| Versión | Comida: subida máx. | min | Bolo: bajada máx. | min |", "|---|---|---|---|---|"]
        for key in ["uva"] + [k for k, _ in VERSIONS]:
            peak, tpk, nad, tnd = [], [], [], []
            for res in resp.values():
                meal = next(v for k, v in res.items() if k.startswith("comida"))[key]
                bol = next(v for k, v in res.items() if k.startswith("bolo"))[key]
                peak.append(meal.max())
                tpk.append(int(np.argmax(meal)) - 30)
                nad.append(bol.min())
                tnd.append(int(np.argmin(bol)) - 30)
            lines.append(f"| {LABEL[key]} | +{np.median(peak):.0f} | {np.median(tpk):.0f} | {np.median(nad):.0f} | "
                         f"{np.median(tnd):.0f} |")
        lines += ["", "![Respuestas](figuras/uva_respuestas.png)", ""]

    # ---- 4. lazo cerrado
    if runs:
        lines += loop_section(runs)
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    make_figures(prepared, resp)


def per_person(runs):
    table = {}
    for r in runs:
        table.setdefault(r["estrategia"], {}).setdefault(r["persona"], []).append(r)
    return table


def mean_of(rows, key):
    return float(np.mean([r[key] for r in rows]))


def shared_days(runs):
    """Solo los (persona, día) que tienen todas las estrategias (por si la corrida se cortó)."""
    have = {}
    for r in runs:
        have.setdefault((r["persona"], int(r["dia"])), set()).add(r["estrategia"])
    keep = {k for k, v in have.items() if set(STRATEGIES) <= v}
    return [r for r in runs if (r["persona"], int(r["dia"])) in keep]


def loop_section(runs):
    runs = shared_days(runs)
    extra = [n for n in dict.fromkeys(r["estrategia"] for r in runs) if n not in STRATEGIES]
    names = list(STRATEGIES) + extra
    persons = sorted({r["persona"] for r in runs})
    days = len({(r["persona"], r["dia"]) for r in runs})
    table = per_person(runs)
    lines = ["## 4. Lazo cerrado: el ajuste actual del MPC con personas UVA/Padova", "",
             f"{len(persons)} personas, {days} días en total (los mismos para todas las estrategias). «Rescates»: "
             "carbohidratos de una alarma de glucosa baja. «Ingestas extra»: colaciones, pre-ejercicio y rescates.", "",
             "| Estrategia | TIR [%] | Bajo 70 [%] (peor persona) | Bajo 54 [%] | Sobre 180 [%] | Sobre 250 [%] | "
             "Insulina [U/día] | Rescates/día (p90) | Ingestas extra/día | Inyecciones/día (máx.) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for s in names:
        rows = [r for r in runs if r["estrategia"] == s]
        if not rows:
            continue
        worst = max(mean_of(v, "tbr70") for v in table[s].values())
        lines.append(f"| {s} | {mean_of(rows, 'tir'):.1f} | {mean_of(rows, 'tbr70'):.2f} ({worst:.1f}) | "
                     f"{mean_of(rows, 'tbr54'):.2f} | {mean_of(rows, 'tar180'):.1f} | {mean_of(rows, 'tar250'):.1f} | "
                     f"{mean_of(rows, 'insulina'):.1f} | {mean_of(rows, 'rescates'):.1f} "
                     f"({np.percentile([r['rescates'] for r in rows], 90):.0f}) | {mean_of(rows, 'ingestas'):.1f} | "
                     f"{mean_of(rows, 'inyecciones'):.1f} ({max(r['inyecciones'] for r in rows):.0f}) |")
    for mine in (MPC_CURRENT, MPC_PRACTICE_RESCUE, MPC_R1_REAL, MPC_CONS_REAL):
        lines += ["", f"**{mine} contra cada estrategia** (diferencia por persona, mismos días; media e IC 95 % por "
                  "bootstrap sobre las personas):", "",
                  "| Contra | Δ TIR [puntos] | Δ bajo 70 [puntos] | Δ rescates/día | Personas con más TIR |",
                  "|---|---|---|---|---|"]
        for other in [x for x in STRATEGIES if x != mine]:
            d = {k: [] for k in ("tir", "tbr70", "rescates")}
            for pn in persons:
                a, b = table[mine].get(pn), table.get(other, {}).get(pn)
                if a and b:
                    for k in d:
                        d[k].append(mean_of(a, k) - mean_of(b, k))
            rng = np.random.default_rng(0)
            cells = []
            for k in ("tir", "tbr70", "rescates"):
                x = np.array(d[k])
                boot = [rng.choice(x, len(x)).mean() for _ in range(5000)]
                lo, hi = np.percentile(boot, [2.5, 97.5])
                cells.append(f"{x.mean():+.1f} ({lo:+.1f} a {hi:+.1f})")
            wins = sum(v > 0 for v in d["tir"])
            lines.append(f"| {other} | " + " | ".join(cells) + f" | {wins} de {len(d['tir'])} |")
    lines += ["", "**TIR por grupo** [%] (bajo 70 entre paréntesis):", "",
              "| Estrategia | " + " | ".join(GROUP_LABEL[g] for g in GROUP_LABEL if any(r["grupo"] == g for r in runs)) + " |",
              "|---|" + "---|" * sum(any(r["grupo"] == g for r in runs) for g in GROUP_LABEL)]
    for s in STRATEGIES:
        cells = []
        for g in GROUP_LABEL:
            rows = [r for r in runs if r["estrategia"] == s and r["grupo"] == g]
            if rows:
                cells.append(f"{mean_of(rows, 'tir'):.1f} ({mean_of(rows, 'tbr70'):.1f})")
        lines.append(f"| {s} | " + " | ".join(cells) + " |")
    lines += ["", "**Criterio del Informe 5.4 por persona** (bajo 70 ≤ 4 %, bajo 54 ≤ 1 %, sobre 180 ≤ 25 %, y más TIR "
              "que la calculadora sin más tiempo bajo 70):", ""]
    for ref in (RULES, RULES_1500, HABITUAL, TWIN_STOCK, SMART_CALC_NAME):
        for s in (MPC_PRACTICE, MPC_CURRENT, MPC_PRACTICE_STOCK, MPC_PRACTICE_RESCUE, MPC_R1_REAL, MPC_CONS_REAL):
            ok = 0
            for pn in persons:
                a, b = table[s].get(pn), table[ref].get(pn)
                m = {k: mean_of(a, k) for k in ("tir", "tbr70", "tbr54", "tar180")}
                ok += (m["tbr70"] <= 4 and m["tbr54"] <= 1 and m["tar180"] <= 25 and m["tir"] > mean_of(b, "tir")
                       and m["tbr70"] <= mean_of(b, "tbr70"))
            lines.append(f"- {s} contra {ref}: {ok} de {len(persons)} personas.")
    lines.append("")
    return lines


def make_figures(prepared, resp):
    FIG.mkdir(parents=True, exist_ok=True)
    # Pronóstico: RMSD contra horizonte, con el filtro del MPC, por grupo (small multiples)
    groups = by_group(prepared)
    fig, axes = plt.subplots(1, len(groups), figsize=(3.2 * len(groups), 3.0), dpi=200, sharey=True)
    axes = np.atleast_1d(axes)
    for ax, (g, items) in zip(axes, groups.items()):
        for key in ["persistencia", "poblacion|filtro", "ajustado|filtro", "p1_fijo|filtro", "glucagon|filtro"]:
            base = key.split("|")[0]
            vals = forecast_mean(items, key)
            ax.plot(HORIZONS, [vals[h] for h in HORIZONS], marker="o", ms=4, lw=2, color=COLORS[base],
                    label=LABEL[base].replace(" (gemelo del MPC)", ""), ls="--" if base == "persistencia" else "-")
        ax.set_title(GROUP_LABEL[g].capitalize(), fontsize=9, loc="left")
        ax.set_xticks(HORIZONS)
        ax.set_xlabel("Horizonte [min]", fontsize=8, color=MUTED)
        ax.grid(color=GRID, lw=0.6)
        ax.tick_params(labelsize=7, colors=MUTED)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Error del pronóstico, RMSD [mg/dL]", fontsize=8, color=MUTED)
    axes[-1].legend(fontsize=6.5, frameon=False, loc="upper left")
    fig.suptitle("Pronóstico con el filtro del MPC: cuánto se equivoca cada versión del gemelo (la azul queda bajo la "
                 "morada: coinciden)", fontsize=8.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "uva_pronostico.png")
    plt.close(fig)
    if not resp:
        return
    # Respuestas: una persona por grupo, comida y bolo
    chosen = []
    for g, items in groups.items():
        chosen.append(items[0][0].person.name)
    fig, axes = plt.subplots(2, len(chosen), figsize=(3.2 * len(chosen), 5.0), dpi=200, sharex=True)
    axes = np.atleast_2d(axes).reshape(2, len(chosen))
    for j, name in enumerate(chosen):
        for i, (exp, curves) in enumerate(sorted(resp[name].items(), key=lambda kv: not kv[0].startswith("comida"))):
            ax = axes[i, j]
            t = np.arange(len(curves["uva"])) - 30
            for key in ["uva", "poblacion", "ajustado", "p1_fijo", "glucagon"]:
                ax.plot(t, curves[key], lw=2.4 if key == "uva" else 1.6, color=COLORS[key], label=LABEL[key])
            ax.axhline(0, color=GRID, lw=0.8)
            ax.set_title(f"{name.replace(' (UVA/Padova)', '')}: {exp}", fontsize=8, loc="left")
            ax.grid(color=GRID, lw=0.5)
            ax.tick_params(labelsize=7, colors=MUTED)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            if j == 0:
                ax.set_ylabel("Cambio de glucosa [mg/dL]", fontsize=7.5, color=MUTED)
            if i == 1:
                ax.set_xlabel("Minutos desde la comida o el bolo", fontsize=7.5, color=MUTED)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, fontsize=7, frameon=False, loc="lower center", ncol=3)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIG / "uva_respuestas.png")
    plt.close(fig)
