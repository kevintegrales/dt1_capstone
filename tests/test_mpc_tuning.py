"""MPC: ajuste del filtro de Kalman a cada paciente (decisión M34), con días sintéticos."""

from types import SimpleNamespace

import numpy as np
import pytest

from mpc.config import EstimatorSettings
from mpc.tuning import (ForecastCase, cases_from_validation, evaluate, split_cases, tune_estimator,
                        tune_for_patient, with_glucose_noise)
from t1dsim.fit import FitSettings
from t1dsim.params import default_params, update
from t1dsim.sensor import SensorModel
from t1dsim.synthetic import synthetic_day

PARAMS = update(default_params(), p1=0.008, p3=2.0e-5, Gb=115.0)
GRID = {"R": (4.0 ** 2, 10.0 ** 2), "q_d": (0.15, 0.8), "q_G": (1.0,), "tau_d": (15.0, 60.0)}


def _days(n=4, sample_min=15):
    """Días con una colación que no quedó registrada: el filtro tiene algo que corregir."""
    days = []
    for k in range(n):
        meals = [(60, 45.0, 0.9, 50.0), (360, 70.0, 0.8, 60.0), (540, 25.0, 1.0, 40.0), (720, 60.0, 1.0, 45.0)]
        day, _ = synthetic_day(PARAMS, meals=meals, sensor=SensorModel(sample_min=sample_min), seed=k,
                               name=f"sintético {k}")
        day.meals = [m for m in day.meals if m[0] != 540]   # la colación de las 15:00 no se registró
        days.append(day)
    return days


def _cases(days):
    return [ForecastCase(d, PARAMS, 1.0, 45.0) for d in days]


def test_tuning_picks_the_best_row_and_matches_evaluate():
    cases = _cases(_days(3))
    res = tune_estimator(cases, grid=GRID)
    assert len(res.table) == 2 * 2 * 1 * 2 and res.n_cases == 3
    assert res.score == pytest.approx(min(r["score"] for r in res.table))
    best = min(res.table, key=lambda r: r["score"])
    assert (res.settings.R, res.settings.q_d, res.tau_d) == (best["R"], best["q_d"], best["tau_d"])
    # La tabla sale de la misma función que se usa para evaluar
    again = evaluate(cases, res.settings, res.tau_d)
    assert again == pytest.approx(res.rmsd)
    default_row = next(r for r in res.table if r["R"] == 100.0 and r["q_d"] == 0.15 and r["tau_d"] == 60.0)
    assert default_row["rmsd_60"] == pytest.approx(evaluate(cases, EstimatorSettings(), 60.0)[60])
    assert res.score <= default_row["score"]


def test_glucose_noise_scaling_and_split():
    s = with_glucose_noise(EstimatorSettings(), 2.0)
    ref = EstimatorSettings()
    assert (s.q_Q1, s.q_Q2, s.q_Gcgm) == (2 * ref.q_Q1, 2 * ref.q_Q2, 2 * ref.q_Gcgm) and s.R == ref.R
    calib, test = split_cases(list(range(10)), 0.3)
    assert calib == list(range(7)) and test == [7, 8, 9]        # la prueba son los días posteriores
    with pytest.raises(ValueError):
        tune_estimator([])


def test_cases_from_validation_use_the_prediction_inputs():
    days = _days(2)
    fake = SimpleNamespace(prediction=SimpleNamespace(day_name=days[1].name, meal_f=0.7, meal_tau=55.0),
                           fit=SimpleNamespace(params=PARAMS, x_end=np.arange(3.0)))
    (case,) = cases_from_validation(days, [fake])
    assert case.day is days[1] and case.meal_f == 0.7 and case.meal_tau == 55.0
    np.testing.assert_array_equal(case.x0, np.arange(3.0))


def test_tune_for_patient_end_to_end():
    days = _days(4)
    out = tune_for_patient(days, PARAMS, FitSettings(n_starts=1), window_days=2, test_fraction=0.34, grid=GRID)
    assert len(out.calibration) == 2 and len(out.test) == 1      # 3 días predichos (el primero no)
    assert set(out.test_rmsd) == {"ajustado al paciente", "por defecto (lazo cerrado)", "PLATFORM_15MIN (HUPA-0027)",
                                  "persistencia"}
    assert all(np.isfinite(v[30]) for v in out.test_rmsd.values())
    assert out.calibration_rmsd["ajustado al paciente"] == pytest.approx(out.result.rmsd)
