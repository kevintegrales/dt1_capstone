"""Fase 1: el modelo del artículo reproduce al código original (pruebas V1-V7 del plan).

La referencia está en reference/outputs/ (generada ejecutando el código original, decisión D1)
y en reference/deichmann2023/results_validation/ (trayectorias guardadas por los autores).
"""

import json

import numpy as np
import pytest
from helpers import rmsd_mard, run_fig4

from t1dsim import ModelConfig, S, U, datasets as ds, default_params, initial_state, simulate, update
from t1dsim.inputs import build_inputs
from t1dsim.layout import N_INPUTS, N_STATES
from t1dsim.model import hill, rhs
from t1dsim.params import to_matrix
from t1dsim.steady_state import ub_from_Ib

TOL_ODEINT = 1e-3   # mismo esquema numérico que el original: diferencias de redondeo
TOL_RK4 = 0.5       # meta del plan para el RK4 de paso fijo


# --------------------------------------------------------------------------- V1
@pytest.mark.parametrize("method", ["odeint", "rk4"])
def test_V1_equilibrium_48h(method):
    params = default_params()
    ub = ub_from_Ib(params["Ib"], params)
    x0 = initial_state(params)
    res = simulate(x0, params, build_inputs(2880, ub=ub), method=method)
    assert np.max(np.abs(res.G[0] - params["Gb"])) < 0.01
    assert np.max(np.abs(res.final[0, :14] - x0[:14]) / np.maximum(np.abs(x0[:14]), 1e-12)) < 1e-6


# --------------------------------------------------------------------------- V2
@pytest.mark.parametrize("study", ds.VALIDATION_STUDIES)
def test_V2_validation_fit_matches_original(study):
    case = ds.validation_case(study)
    ref = ds.load_reference_output("validation", study)
    for method, tol in (("odeint", TOL_ODEINT), ("rk4", TOL_RK4)):
        res = simulate(case.x0, case.params, case.inputs, method=method)
        assert np.max(np.abs(res.G[0] - ref["G"].to_numpy())) < tol, method
        if method == "odeint":
            for name in ("X", "Z", "rGU", "rGP", "rdepl", "th"):
                np.testing.assert_allclose(res.state(name)[0], ref[name].to_numpy(), rtol=1e-4, atol=1e-9)


@pytest.mark.parametrize("study", ds.VALIDATION_STUDIES)
def test_V2_prediction_sets_match_authors_bgpred(study):
    """Los 261 conjuntos de parámetros (intervalos de predicción) contra las trayectorias de los autores."""
    stored = np.genfromtxt(ds.ORIGINAL_DIR / "results_validation" / f"BGpred_{study}.csv", delimiter=",")
    cases = ds.validation_pred_cases(study)
    assert len(cases) == stored.shape[0] == 261
    # odeint en los primeros 5 conjuntos: misma numérica que el original
    for case, row in zip(cases[:5], stored[:5]):
        res = simulate(case.x0, case.params, case.inputs, method="odeint")
        assert np.max(np.abs(res.G[0] - row)) < TOL_ODEINT
    # RK4 en lote con los 261 conjuntos a la vez
    x0 = np.vstack([c.x0 for c in cases])
    inputs = np.stack([c.inputs for c in cases])
    res = simulate(x0, [c.params for c in cases], inputs)
    assert np.max(np.abs(res.G - stored)) < TOL_RK4


# --------------------------------------------------------------------------- V3
@pytest.mark.parametrize("scenario", ds.fig4_scenarios(), ids=lambda s: s[0])
def test_V3_fig4_full_day(scenario):
    name, start, duration, ac, _ = scenario
    ref = ds.load_reference_output("fig4", name)
    meta = json.loads((ds.OUTPUTS_DIR / "metadata.json").read_text(encoding="utf-8"))
    ref_boluses = next(s["boluses_U_at_min"] for s in meta["fig4"]["scenarios"] if s["file"] == f"fig4/{name}.csv")
    sim, boluses = run_fig4(name, start, duration, ac)
    assert np.max(np.abs(sim.G_hist[0] - ref["G"].to_numpy())) < TOL_RK4
    assert {k: v for k, v in boluses.items() if v > 0} == {int(k): v for k, v in ref_boluses.items()}


def test_V3_fig4_odeint_exact():
    name, start, duration, ac, _ = ds.fig4_scenarios()[3]  # 90 % VO2máx, 30 min, mañana
    sim, _ = run_fig4(name, start, duration, ac, method="odeint")
    ref = ds.load_reference_output("fig4", name)
    assert np.max(np.abs(sim.G_hist[0] - ref["G"].to_numpy())) < TOL_ODEINT


def test_V3_fig4_trends():
    """Tendencias del artículo: duración/intensidad, alta intensidad y hora del día."""
    G = {}
    for name, start, duration, ac, _ in ds.fig4_scenarios():
        G[name] = run_fig4(name, start, duration, ac)[0].G_hist[0]
    # Más intensidad y más duración => glucosa más baja al terminar la sesión (mañana, 10:00)
    end30, end60 = 240 + 30, 240 + 60
    assert G["pa0240_dur030_vo260"][end30] < G["pa0240_dur030_vo230"][end30] < G["rest"][end30]
    assert G["pa0240_dur060_vo230"][end60] < G["pa0240_dur030_vo230"][end60]
    # Al 90 % la glucosa sube durante la sesión...
    assert G["pa0240_dur030_vo290"][end30] > G["pa0240_dur030_vo290"][240]
    # ...y después cae por debajo de la del ejercicio moderado (60 %)
    late = slice(end30 + 120, 420)
    assert G["pa0240_dur030_vo290"][late].min() < G["pa0240_dur030_vo260"][late].min()
    # La sesión de la tarde deja la glucosa nocturna (0:00-6:00 = minutos 1080-1440) más baja en
    # promedio. (El mínimo también, salvo 180 min al 30 %: ahí el efecto de la sesión de la mañana
    # todavía está bajando a medianoche; así lo da también el código original.)
    night = slice(1080, 1441)
    for name in G:
        if name.startswith("pa0240_"):
            afternoon = name.replace("pa0240_", "pa0600_")
            assert G[afternoon][night].mean() < G[name][night].mean()


# --------------------------------------------------------------------------- V4
TABLE1_FULL_DAY = {(1, 1): (11.4, 6.7), (1, 2): (84.6, 22.0), (2, 1): (34.2, 7.8), (2, 2): (36.6, 15.7),
                   (3, 1): (9.3, 5.9), (3, 2): (15.8, 7.6), (4, 1): (11.0, 5.3), (4, 2): (16.8, 10.7),
                   (5, 1): (12.8, 10.1), (5, 2): (43.1, 15.9)}


@pytest.mark.parametrize("patient,day", sorted(TABLE1_FULL_DAY))
def test_V4_patient_replay(patient, day):
    case = ds.patient_day_case(patient, day)
    ref = ds.load_reference_output("patients", case.name)
    for method, tol in (("odeint", TOL_ODEINT), ("rk4", TOL_RK4)):
        res = simulate(case.x0, case.params, case.inputs, method=method)
        assert np.max(np.abs(res.G[0] - ref["G"].to_numpy())) < tol, method
    minutes = case.data["time"].astype(int).to_numpy()
    rmsd, mard = rmsd_mard(res.G[0, minutes], case.data["Glc"].to_numpy())
    paper_rmsd, paper_mard = TABLE1_FULL_DAY[(patient, day)]
    if (patient, day) == (5, 2):  # diferencia ya documentada en reference/README.md
        assert abs(rmsd - paper_rmsd) < 1.5 and abs(mard - paper_mard) < 0.5
    else:
        assert abs(rmsd - paper_rmsd) < 0.1 and abs(mard - paper_mard) < 0.3


# --------------------------------------------------------------------------- V5
def _steady_inputs(n, params, **kwargs):
    return build_inputs(n, ub=ub_from_Ib(params["Ib"], params), **kwargs)


def test_V5_intensity_filter_63_percent():
    params = default_params()
    ac = np.full(30, 3000.0)
    res = simulate(initial_state(params), params, _steady_inputs(30, params, ac=ac))
    assert res.state("Y")[0, 5] == pytest.approx(0.632 * 3000, rel=0.01)


def test_V5_sensitivity_decays_with_tau_Z():
    params = default_params()
    ac = np.zeros(1600)
    ac[:60] = 4317.0  # 60 min al 60 %
    Z = simulate(initial_state(params), params, _steady_inputs(1600, params, ac=ac)).state("Z")[0]
    t0 = 200  # ya sin ejercicio (fY ≈ 0)
    assert Z[t0] > 0
    assert Z[t0 + 600] / Z[t0] == pytest.approx(np.exp(-1), rel=0.01)


def test_V5_exercise_directions():
    params = default_params()
    x0 = initial_state(params)
    moderate = np.zeros(120)
    moderate[:60] = (50 - 1.7228) / 0.0135     # 60 min al 50 %
    G = simulate(x0, params, _steady_inputs(120, params, ac=moderate)).G[0]
    assert G[60] < G[0] - 5
    high = np.zeros(120)
    high[:30] = (90 - 1.7228) / 0.0135         # 30 min al 90 %
    G = simulate(x0, params, _steady_inputs(120, params, ac=high)).G[0]
    assert G[30] > G[0] + 5


# --------------------------------------------------------------------------- V6
def test_V6_rhs_is_finite_everywhere():
    rng = np.random.default_rng(0)
    base = default_params()
    flags = ModelConfig.test_world().as_array()
    for k in range(10_000):
        params = base if k % 2 else update(base, q4h=0.0, q3h=0.0, beta=0.0)  # caso q4 = 0 del plan
        p = to_matrix(params)[0]
        x = np.zeros(N_STATES)
        x[S["x1"]], x[S["x2"]] = rng.uniform(0, 2e7, 2)
        x[S["I"]] = rng.uniform(0, 300)
        x[S["X"]] = rng.uniform(0, 0.5)
        x[S["Q1"]], x[S["Q2"]] = rng.uniform(1, 900, 2)
        x[S["Y"]] = rng.uniform(0, 12000)
        x[S["Z"]] = rng.uniform(0, 1)
        x[S["rGU"]], x[S["rGP"]], x[S["rdepl"]] = rng.uniform(0, 0.2, 3)
        x[S["tPA"]] = rng.choice([0.0, rng.uniform(0, 600)])
        x[S["PAint"]] = x[S["tPA"]] * rng.uniform(0, 10000)
        x[S["th"]] = rng.uniform(0, 300)
        x[S["Gcgm"]] = rng.uniform(20, 600)
        x[S["H"]] = rng.uniform(0, 2)
        inp = np.zeros(N_INPUTS)
        inp[U["u"]] = rng.choice([0.0, rng.uniform(0, 2e7)])
        inp[U["ub"]] = rng.uniform(0, 3e4)
        inp[U["AC"]] = rng.uniform(0, 12000)
        inp[U["Ra"]] = rng.uniform(0, 1000)
        inp[U["I_in"]] = np.nan
        inp[U["tod"]] = rng.uniform(0, 1440)
        assert np.all(np.isfinite(rhs(x, p, inp, flags)))


def test_V6_hill_matches_original_formula():
    for x, p, n in [(1500.0, 1500.0, 20.0), (3000.0, 1000.0, 100.0), (0.0, 2.0, 100.0), (50.0, 2.0, 100.0),
                    (1.9, 2.0, 100.0), (120.0, 102.0, 20.0)]:
        r = (x / p) ** n
        assert hill(x, p, n) == pytest.approx(r / (1 + r), rel=1e-12, abs=1e-300)
    assert hill(5.0, 5.0, 20.0) == 0.5
    assert hill(1e9, 1.0, 100.0) == 1.0


# --------------------------------------------------------------------------- V7
def test_V7_perturbation_only_moves_Q1():
    params = default_params()
    p = to_matrix(params)[0]
    x = initial_state(params)
    inp = build_inputs(1, ub=ub_from_Ib(params["Ib"], params))[0]
    flags = ModelConfig().as_array()
    base = rhs(x, p, inp, flags)
    inp_d = inp.copy()
    inp_d[U["d"]] = 0.37
    diff = rhs(x, p, inp_d, flags) - base
    assert diff[S["Q1"]] == pytest.approx(0.37)
    assert np.all(np.delete(diff, S["Q1"]) == 0.0)
