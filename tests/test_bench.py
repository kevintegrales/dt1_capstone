"""Corredor común de experimentos (mpc/bench.py): reproduce las simulaciones anteriores y resume bien."""

import csv
from pathlib import Path

import pytest

from mpc import bench
from mpc.bench import EVAL, DeichmannWorld, best_calculator, paired, resolve, select, stats, variant

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "docs" / "experimentos_mpc" / "runs.csv"


def old_row(etapa, variante, seed):
    for r in csv.DictReader(open(OLD, newline="", encoding="utf-8")):
        if r["etapa"] == etapa and r["variante"] == variante and int(float(r["seed"])) == seed:
            return r
    raise KeyError((etapa, variante, seed))


def _row(world, name, patient, seed, tir, tbr70, tbr54=0.0, rescates=1.0):
    return {"mundo": world, "variante": name, "paciente": patient, "seed": seed, "semillas": EVAL, "tir": tir,
            "tbr70": tbr70, "tbr54": tbr54, "tar180": 100 - tir - tbr70, "tar250": 0.0, "insulina": 20.0, "carbs": 15.0,
            "inyecciones": 4.0, "ingestas": rescates + 1.0, "rescates": rescates}


def test_variant_resolves_preset_and_overrides():
    v = variant("horizonte 3 h", "MPC mejor", cfg={"horizon_meal": 180}, calc={"rescue_grams": 10.0})
    kind, cfg, safety, calc_over, source = resolve(v)
    assert kind == "mpc" and source == "calibrada"
    assert cfg.horizon_meal == 180 and cfg.rescue_budget == 1.5 and cfg.constraint == "tbr"
    assert safety.max_snacks_per_day == 2 and safety.max_injections_stock == 6
    assert calc_over["rescue_grams"] == 10.0 and calc_over["rescue_confirm"] == 3
    assert hash(v) == hash(variant("horizonte 3 h", "MPC mejor", cfg={"horizon_meal": 180}, calc={"rescue_grams": 10.0}))


def test_calibration_keys_separate_what_changes_the_calculator():
    w = DeichmannWorld()
    smart = variant("Calculadora inteligente")
    assert w.calc_key(0, smart) == w.calc_key(0, variant("otra", "Calculadora inteligente"))
    assert w.calc_key(0, smart) != w.calc_key(0, variant("10 g", "Calculadora inteligente", calc={"rescue_grams": 10.0}))
    assert w.calc_key(0, smart) != w.calc_key(1, smart)
    assert w.calc_key(0, variant("Reglas 500/1800")) is None
    # el MPC usa siempre la calibrada sin stock: entre variantes del MPC solo cambia lo que se prueba
    assert w.calc_key(0, variant("MPC mejor")) == w.calc_key(0, variant("MPC R1 (M30)"))
    assert all(w.has_calc(k, smart) for k in w.subjects())      # las de los scripts anteriores se reutilizan


@pytest.mark.parametrize("name,etapa,variante", [
    ("Calculadora inteligente", "realista_conf", "calc inteligente, 3 lecturas"),
    ("Reglas 500/1800", "rescates_conf", "reglas 500/1800"),
    ("MPC mejor", "grilla_conf", "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"),
])
def test_reproduces_previous_simulations(name, etapa, variante):
    w = DeichmannWorld()
    session, day, seed = w.days(5, 1, EVAL)[1]            # HUPA-0027, aeróbico suave, primer día de evaluación
    row = bench._day_task(("deichmann", {}, 5, variant(name), session, day, EVAL, seed, None))
    old = old_row(etapa, variante, seed)
    for k in ("tir", "tbr70", "insulina", "rescates", "ingestas", "inyecciones"):
        assert row[k] == pytest.approx(float(old[k]), abs=1e-9), k


def test_select_keeps_only_shared_days():
    rows = [_row("deichmann", "A", "p1", 1, 70, 2), _row("deichmann", "A", "p1", 2, 60, 2),
            _row("deichmann", "B", "p1", 1, 75, 1), _row("uva", "A", "p1", 1, 99, 0)]
    table, n = select(rows, "deichmann")
    assert n == 1 and set(table) == {"A", "B"} and table["A"][("p1", 1)]["tir"] == 70


def test_stats_goals_and_load():
    rows = {("p1", 1): _row("d", "A", "p1", 1, 70, 2.0), ("p2", 2): _row("d", "A", "p2", 2, 60, 5.0)}
    s = stats(rows)
    assert s["tir"] == 65 and s["tbr70_peor"] == 5.0 and s["metas"] and not s["metas_todos"]
    assert s["colaciones"] == 1.0 and s["carga"] and s["pac_metas"] == 50.0
    assert not stats({("p1", 1): _row("d", "A", "p1", 1, 70, 2.0, rescates=3.0)})["carga"]


def test_paired_difference_uses_same_days():
    a = {("p1", 1): _row("d", "A", "p1", 1, 70, 2), ("p2", 2): _row("d", "A", "p2", 2, 80, 2),
         ("p3", 9): _row("d", "A", "p3", 9, 10, 2)}
    b = {("p1", 1): _row("d", "B", "p1", 1, 65, 2), ("p2", 2): _row("d", "B", "p2", 2, 79, 2)}
    d, lo, hi = paired(a, b)
    assert d == pytest.approx(3.0) and lo <= d <= hi


def test_best_calculator_needs_hypoglycemia_goals():
    table = {"Calculadora calibrada + stock": {("p", 1): _row("d", "c", "p", 1, 75, 4.6)},
             "Calculadora inteligente": {("p", 1): _row("d", "c", "p", 1, 70, 3.5)},
             "Reglas 500/1800": {("p", 1): _row("d", "c", "p", 1, 66, 3.1)},
             "MPC mejor": {("p", 1): _row("d", "c", "p", 1, 90, 1.0)}}
    assert best_calculator(table) == "Calculadora inteligente"      # la de más TIR pasa el 4 %; el MPC no cuenta
    table.pop("Calculadora inteligente"), table.pop("Reglas 500/1800")
    assert best_calculator(table) == "Calculadora calibrada + stock"  # si ninguna cumple, la de menos hipoglicemia


def test_runs_are_resumable(tmp_path, monkeypatch):
    monkeypatch.setattr(bench, "OUT", tmp_path)
    kw = dict(n_days=1, subjects=[5], sessions=("none",), processes=1, log=lambda m: None)
    rows = bench.run_experiment("x", "deichmann", [variant("Reglas 500/1800")], **kw)
    assert len(rows) == 1
    again = bench.run_experiment("x", "deichmann", [variant("Reglas 500/1800"), variant("Reglas 500/1500")], **kw)
    assert len(again) == 2 and len(bench.load_runs("x")) == 2      # solo se simuló la estrategia que faltaba
