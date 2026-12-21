"""Fase 3 del plan final: variantes del MPC y del mundo de prueba, siempre contra la mejor calculadora.

Cada **bloque** es un experimento del corredor común (``mpc/bench.py``) en el mundo de Deichmann:

* ``base``: el mundo de prueba de siempre.
* ``sensor_*``: otro sensor («otra marca»): retardo (τs de 5 a 20 min) y ruido (×0,6 a ×1,4 del de prueba).
* ``rescates``: tipo de rescate (10, 15 o 20 g fijos, o 0,3 g/kg) y lecturas de confirmación (1, 2 o 3).
* ``topes``: a lo más 0, 1, 2 o 3 rescates al día (presupuesto del MPC; tope al calibrar la calculadora).
* ``horizonte``: ventana de futuro del MPC (3 a 7 h).
* ``comidas`` y ``comidas_irregulares``: habilidad de comidas anticipadas, con las comidas de siempre y con
  comidas corridas u omitidas como en los datos reales.

En cada bloque están todas las calculadoras: la referencia es la mejor de ellas en esos mismos días, y se muestra
además la calculadora inteligente (los mismos topes de suministros que el MPC). Primero se corre en los días de
ajuste; lo elegido se confirma después en los de evaluación (``--semillas evaluacion``).

Uso:  python archivo/scripts/fase3.py [--bloques base,sensor_tau5] [--dias 10] [--semillas ajuste] [--procesos 4]
      python archivo/scripts/fase3.py --reporte
"""

import argparse
import os
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, TUNE, variant  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

MPC, SMART = "MPC mejor", "Calculadora inteligente"
IRREGULAR = {"meals": {"skip": 0.12, "shift_sd": 40.0}}
DOC = ROOT / "archivo" / "experimentos_intermedios" / "resultados_fase3.md"


def calcs(world=None, **kw):
    return [variant(n, world=world, **kw) for n in bench.CALCULATORS if n != "Habitual (titulada)"]


def sensor_block(world):
    return calcs(world) + [variant(MPC, world=world)]


def rescue_block():
    out = calcs()                                   # incluye la inteligente con 15 g y 3 lecturas (la de siempre)
    out.append(variant(MPC))
    for label, calc in (("10 g", {"rescue_grams": 10.0}), ("20 g", {"rescue_grams": 20.0}),
                        ("0,3 g/kg", {"rescue_g_per_kg": 0.3}), ("15 g, 1 lectura", {"rescue_confirm": 1}),
                        ("15 g, 2 lecturas", {"rescue_confirm": 2})):
        out.append(variant(f"{SMART} · rescate {label}", SMART, calc=calc))
        out.append(variant(f"{MPC} · rescate {label}", MPC, calc=calc))
        if "lectura" not in label:
            out.append(variant(f"{MPC} · rescate fijo {label}", MPC, calc=calc, cfg={"alarm_fixed_rescue": True}))
    out.append(variant(f"{MPC} · rescate fijo 15 g", MPC, cfg={"alarm_fixed_rescue": True}))
    return out


def fixed_block():
    """El rescate de cantidad fija combinado con el límite de 6 % por decisión."""
    six, fixed = {"tbr70_max": 0.06}, {"alarm_fixed_rescue": True}
    return calcs() + [
        variant(MPC),
        variant(f"{MPC} · rescate fijo 10 g", MPC, calc={"rescue_grams": 10.0}, cfg=fixed),
        variant(f"{MPC} · rescate fijo 15 g", MPC, cfg=fixed),
        variant(f"{MPC} · TBR ≤ 6 % por decisión", MPC, cfg=six),
        variant(f"{MPC} · TBR ≤ 6 % y rescate fijo 10 g", MPC, calc={"rescue_grams": 10.0}, cfg={**six, **fixed}),
        variant(f"{MPC} · TBR ≤ 6 % y rescate fijo 15 g", MPC, cfg={**six, **fixed}),
    ]


def night_mpc_block():
    """El MPC final sabiendo que la hora de dormir es su última decisión hasta la mañana."""
    final = "MPC final"
    loose = {"min_correction_glucose": 130.0, "min_gap_correction": 90}
    return calcs() + [
        variant(final),
        variant(f"{final} · última decisión con escudo suelto", final, cfg={"bedtime_safety": loose}),
        variant(f"{final} · ≤ 0,3 rescates nocturnos esperados", final, cfg={"rescue_limit_night": 0.3}),
        variant(f"{final} · ≤ 0,1 rescates nocturnos esperados", final, cfg={"rescue_limit_night": 0.1}),
        variant(f"{final} · escudo suelto y ≤ 0,3 rescates nocturnos", final,
                cfg={"bedtime_safety": loose, "rescue_limit_night": 0.3}),
    ]


def cap_block():
    out = calcs() + [variant(MPC)]
    for n in (0, 1, 3):                              # 2 es la calculadora inteligente de siempre
        out.append(variant(f"{SMART} · ≤ {n} rescates", SMART, rescue_max=float(n)))
    for n in (0, 1, 2, 3):                           # 1,5 es el MPC mejor
        out.append(variant(f"{MPC} · ≤ {n} rescates", MPC, cfg={"rescue_budget": float(n)}))
    return out


def horizon_block():
    out = calcs() + [variant(MPC)]
    for h in (180, 240, 420):                        # 300 (5 h) es el MPC mejor
        out.append(variant(f"{MPC} · horizonte {h // 60} h", MPC, cfg={"horizon_meal": h, "horizon_review": h}))
    out.append(variant(f"{MPC} · horizonte 3 h + cola", MPC,
                       cfg={"horizon_meal": 180, "horizon_review": 180, "terminal_minutes": 120}))
    return out


def meal_block(world=None):
    return calcs(world) + [variant(MPC, world=world),
                           variant(f"{MPC} · comidas anticipadas", MPC, cfg={"anticipate_meals": True}, world=world)]


LOOSE_SHIELD = {"min_correction_glucose": 130.0, "min_gap_correction": 90, "max_iob_fraction_of_basal": 1.0}


def bold_block():
    """Versiones menos conservadoras: el MPC mejor deja margen bajo 70 (≈ 1 % de un 4 % permitido)."""
    return calcs() + [
        variant(MPC),
        variant(f"{MPC} · TBR ≤ 6 % por decisión", MPC, cfg={"tbr70_max": 0.06}),
        variant(f"{MPC} · TBR ≤ 8 % por decisión", MPC, cfg={"tbr70_max": 0.08}),
        variant(f"{MPC} · confianza 80 %", MPC, cfg={"confidence": 0.80}),
        variant(f"{MPC} · escudo suelto", MPC, safety=LOOSE_SHIELD),
        variant(f"{MPC} · TBR ≤ 6 %, confianza 80 % y escudo suelto", MPC,
                cfg={"tbr70_max": 0.06, "confidence": 0.80}, safety=LOOSE_SHIELD),
        variant("MPC R1 realista"),
        variant(f"{MPC} · TBR ≤ 7 % por decisión", MPC, cfg={"tbr70_max": 0.07}),
        variant(f"{MPC} · TBR ≤ 10 % por decisión", MPC, cfg={"tbr70_max": 0.10}),
        variant(f"{MPC} · TBR ≤ 8 % y escudo suelto", MPC, cfg={"tbr70_max": 0.08}, safety=LOOSE_SHIELD),
        variant(f"{MPC} · TBR ≤ 6 % y horizonte 4 h", MPC,
                cfg={"tbr70_max": 0.06, "horizon_meal": 240, "horizon_review": 240}),
        variant(f"{MPC} · TBR ≤ 7 % y escudo suelto", MPC, cfg={"tbr70_max": 0.07}, safety=LOOSE_SHIELD),
    ]


def candidate_block():
    """Candidatas a versión final, para confirmar en días de evaluación."""
    keep = (MPC, f"{MPC} · TBR ≤ 6 % por decisión", f"{MPC} · TBR ≤ 6 %, confianza 80 % y escudo suelto",
            f"{MPC} · TBR ≤ 8 % por decisión")
    return calcs() + [v for v in bold_block() if v.name in keep]


QUIET = {"quiet_night": True}


def night_block():
    """Sin revisiones mientras la persona duerme (22:30 a 6:00): de noche solo actúa la alarma."""
    six = f"{MPC} · TBR ≤ 6 % por decisión"
    return calcs() + [
        variant(MPC), variant(six, MPC, cfg={"tbr70_max": 0.06}),
        variant(f"{SMART} · noche tranquila", SMART, world=QUIET),
        variant(f"{MPC} · noche tranquila", MPC, world=QUIET),
        variant(f"{six} · noche tranquila", MPC, cfg={"tbr70_max": 0.06}, world=QUIET),
    ]


BLOCKS = {
    "base": lambda: calcs() + [variant(MPC)],
    "sensor_tau5": lambda: sensor_block({"tau_s": 5.0}),
    "sensor_tau15": lambda: sensor_block({"tau_s": 15.0}),
    "sensor_tau20": lambda: sensor_block({"tau_s": 20.0}),
    "sensor_ruido_bajo": lambda: sensor_block({"sensor": {"noise_scale": 0.75}}),
    "sensor_ruido_alto": lambda: sensor_block({"sensor": {"noise_scale": 1.75}}),
    "sensor_peor": lambda: sensor_block({"tau_s": 20.0, "sensor": {"noise_scale": 1.75}}),
    "rescates": rescue_block,
    "rescate_fijo": fixed_block,
    "noche_mpc": night_mpc_block,
    "despertares_eval": lambda: [v for v in night_mpc_block()
                                 if v.name in (SMART, "MPC final", "MPC final · ≤ 0,1 rescates nocturnos esperados")],
    "despertares": lambda: [v for v in night_mpc_block() if v.kind == "mpc" or v.name == SMART],
    "topes": cap_block,
    "horizonte": horizon_block,
    "comidas": meal_block,
    "agresividad": bold_block,
    "candidatas": candidate_block,
    "noche": night_block,
    "comidas_irregulares": lambda: meal_block(IRREGULAR),
}
TITLES = {
    "base": "Mundo de prueba de siempre (τs = 10 min, ruido × 1,25)",
    "sensor_tau5": "Sensor con retardo de 5 min", "sensor_tau15": "Sensor con retardo de 15 min",
    "sensor_tau20": "Sensor con retardo de 20 min", "sensor_ruido_bajo": "Sensor con menos ruido (× 0,75)",
    "sensor_ruido_alto": "Sensor con más ruido (× 1,75)", "sensor_peor": "Sensor con retardo de 20 min y ruido × 1,75",
    "rescates": "Tipos de rescate", "rescate_fijo": "Rescate de cantidad fija con límite de 6 %",
    "noche_mpc": "El MPC sabe que la hora de dormir es su última decisión",
    "despertares_eval": "Confirmación: tope de 0,1 rescates nocturnos esperados",
    "despertares": "Cuántas veces se despierta la persona, con y sin planificación nocturna", "topes": "Tope de rescates al día", "horizonte": "Ventana de futuro del MPC",
    "comidas": "Comidas anticipadas, comidas de siempre",
    "agresividad": "Versiones menos conservadoras del MPC",
    "candidatas": "Candidatas a versión final",
    "noche": "Sin revisiones mientras la persona duerme",
    "comidas_irregulares": "Comidas anticipadas, comidas corridas (±40 min) u omitidas (12 %)",
}


QUIET_SUFFIX = "_noche"


def quiet(v):
    """La misma estrategia en el mundo sin revisiones mientras la persona duerme."""
    return replace(v, world=tuple(sorted({**dict(v.world), "quiet_night": True}.items())))


def experiment(block):
    return f"fase3/{block}"


def night_table(table, ref="MPC final"):
    """Despertares (alarmas después de las 22:30) y cuánto cambia la decisión de la hora de dormir contra ``ref``."""
    lines = ["Noche (22:30 a 6:00). Despertar: cualquier alarma, termine o no en rescate. «Decisión distinta»: noches en "
             "que la decisión de la hora de dormir (bolo o colación) difiere de la del MPC final el mismo día.", "",
             "| Estrategia | Despertares/noche | Noches con algún despertar | Δ despertares vs MPC final [IC 95 %] | "
             "Rescates nocturnos/noche | Decisión distinta | Bolo al dormir (U) | Colación al dormir (g) | Bajo 70 de noche | "
             "Glucosa mínima de noche |", "|---|---|---|---|---|---|---|---|---|---|"]
    base = table.get(ref)
    for name, rs in table.items():
        v = list(rs.values())
        mean = lambda k: sum(r[k] for r in v) / len(v)
        d = bench.paired(rs, base, "alarmas_noche") if base and name != ref else None
        diff = "—" if d is None else f"{d[0]:+.2f} [{d[1]:+.2f}; {d[2]:+.2f}]"
        changed = "—"
        if base and name != ref and "MPC" in name:
            keys = [k for k in rs if k in base]
            changed = f"{100 * sum((abs(rs[k]['dosis_dormir'] - base[k]['dosis_dormir']) > 1e-6) or (abs(rs[k]['colacion_dormir'] - base[k]['colacion_dormir']) > 1e-6) for k in keys) / len(keys):.0f} %"
        lines.append(f"| {name} | {mean('alarmas_noche'):.2f} | {100 * sum(r['alarmas_noche'] > 0 for r in v) / len(v):.0f} % "
                     f"| {diff} | {mean('rescates_noche'):.2f} | {changed} | {mean('dosis_dormir'):.2f} | "
                     f"{mean('colacion_dormir'):.1f} | {mean('tbr70_noche'):.1f} % | {mean('gmin_noche'):.0f} |")
    return lines + [""]


def report(seeds):
    lines = ["# Fase 3: variantes del MPC y del mundo de prueba", "",
             f"Generado por `archivo/scripts/fase3.py`. Resultados **simulados** en el mundo de Deichmann (6 pacientes, 5 tipos "
             f"de día), días de **{seeds}**. Cada estrategia vive los mismos días; la diferencia de tiempo en rango es "
             "pareada y su intervalo remuestrea pacientes completos. ★ es la mejor calculadora del bloque: la de más "
             "tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 % en esos mismos días.", "",
             "Metas: «sí» si además el peor paciente queda bajo 4 %; «promedio» si solo el promedio cumple. Carga "
             "realista: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día en promedio.", ""]
    for block, suffix in [(b, s) for b in BLOCKS for s in ("", QUIET_SUFFIX)]:
        rows = bench.load_runs(experiment(block + suffix))
        table, n = bench.select(rows, "deichmann", seeds)
        if not table:
            continue
        order = [v.name for v in BLOCKS[block]() if v.name in table]
        table = {name: table[name] for name in order}
        calculators = [v.name for v in BLOCKS[block]() if v.kind == "calc" and v.name in table]
        title = TITLES[block] + (" · noche tranquila" if suffix else "")
        lines += [f"## {title}", "", f"{n} días por estrategia.", ""]
        lines += bench.markdown_table(table, calculators)[0] + [""]
        night = {name: list(rs.values()) for name, rs in table.items()
                 if any(r.get("rescates_noche") == r.get("rescates_noche") for r in rs.values())}
        if night:   # rescates después de la hora de dormir: despiertan a la persona
            lines += ["| Estrategia | Rescates nocturnos/día | Días con algún rescate nocturno |", "|---|---|---|"]
            for name, rs in night.items():
                vals = [r["rescates_noche"] for r in rs]
                lines.append(f"| {name} | {sum(vals) / len(vals):.2f} | {100 * sum(v > 0 for v in vals) / len(vals):.0f} % |")
            lines.append("")
        wake = {name: rs for name, rs in table.items() if any(r.get("alarmas_noche") == r.get("alarmas_noche")
                                                                for r in rs.values())}
        if wake:
            lines += night_table(wake)
    path = DOC if seeds == TUNE else DOC.with_name("resultados_fase3_evaluacion.md")
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {path.relative_to(ROOT)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bloques", default=",".join(BLOCKS))
    ap.add_argument("--dias", type=int, default=10, help="días por paciente y por tipo de sesión")
    ap.add_argument("--semillas", choices=[TUNE, EVAL], default=TUNE)
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--reporte", action="store_true")
    ap.add_argument("--noche-tranquila", action="store_true",
                    help="sin revisiones mientras la persona duerme; los resultados van a fase3/<bloque>_noche")
    args = ap.parse_args()
    if not args.reporte:
        for block in args.bloques.split(","):
            variants, name = BLOCKS[block](), experiment(block)
            if args.noche_tranquila:
                variants, name = [quiet(v) for v in variants], experiment(block + QUIET_SUFFIX)
            bench.run_experiment(name, "deichmann", variants, args.dias, seeds=args.semillas,
                                 processes=args.procesos, log=lambda m: print(m, flush=True))
            report(args.semillas)
    report(args.semillas)


if __name__ == "__main__":
    main()
