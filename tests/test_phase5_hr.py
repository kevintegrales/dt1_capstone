"""Fase 5: ejercicio desde la frecuencia cardíaca (pruebas E del plan)."""

import numpy as np
import pytest

from t1dsim.exercise_hr import (HRProfile, ac_to_vo2pct, detect_sessions, estimate_hr_profile, hr_to_ac,
                                hr_to_minute_grid, hr_to_vo2pct, session_from_hr, vo2pct_to_ac)

PROFILE = HRProfile(hr_rest=50.0, hr_max=190.0, vo2max=60.0)


def test_numeric_example_from_plan():
    assert hr_to_vo2pct(155.0, PROFILE) == pytest.approx(76.4583, abs=1e-3)
    assert hr_to_ac(155.0, PROFILE) == pytest.approx(5536.2, abs=0.5)
    # 5 latidos menos de FC máxima cambian el régimen: cruza el umbral de alta intensidad (5600)
    assert hr_to_ac(155.0, HRProfile(50.0, 185.0, 60.0)) == pytest.approx(5729.6, abs=0.5)


def test_extremes():
    assert hr_to_ac(PROFILE.hr_rest, PROFILE) == pytest.approx(304.4, abs=0.5)  # bajo aAC = 1000
    assert hr_to_vo2pct(PROFILE.hr_max, PROFILE) == pytest.approx(100.0)
    assert hr_to_ac(PROFILE.hr_max, PROFILE) == pytest.approx(7279.8, abs=0.5)
    assert hr_to_ac(30.0, PROFILE) == hr_to_ac(PROFILE.hr_rest, PROFILE)   # bajo el reposo => HRR = 0
    assert hr_to_ac(230.0, PROFILE) == hr_to_ac(PROFILE.hr_max, PROFILE)   # sobre el máximo => HRR = 1


def test_monotone_and_round_trip():
    hr = np.linspace(40, 200, 500)
    ac = hr_to_ac(hr, PROFILE)
    assert np.all(np.diff(ac) >= 0)
    pct = np.linspace(5, 100, 50)
    np.testing.assert_allclose(ac_to_vo2pct(vo2pct_to_ac(pct)), pct, atol=1e-9)


def test_minute_grid_from_seconds_and_from_5_min_aggregates():
    # Cada segundo durante 10 min, a 120 lpm, con un hueco de 1 min y una lectura imposible
    t = np.arange(0, 600) / 60.0
    hr = np.full(t.size, 120.0)
    hr[120:180] = np.nan
    hr[300] = 400.0
    from t1dsim.exercise_hr import clean_hr
    grid, missing = hr_to_minute_grid(t, clean_hr(hr, PROFILE), 0, 10)
    assert missing == 0 and np.allclose(grid, 120.0)
    # Agregado cada 5 min (plataforma): cada valor cubre su intervalo
    grid, missing = hr_to_minute_grid([0, 5, 10, 15], [100, 140, 160, 120], 0, 20)
    np.testing.assert_allclose(grid, np.repeat([100, 140, 160, 120], 5))
    assert missing == 0


def test_session_from_hr_flags_long_gaps():
    t = np.arange(0, 60, 1.0)
    hr = np.full(t.size, 150.0)
    hr[20:40] = np.nan  # 20 min sin dato
    sess = session_from_hr(t, hr, 0, 60, PROFILE, kind="intervals")
    assert not sess.complete and sess.missing_minutes == 20
    assert np.all(sess.ac[20:40] == 0.0) and np.all(sess.ac[:20] > 3000)
    ok = session_from_hr(t, np.full(t.size, 150.0), 0, 60, PROFILE)
    assert ok.complete and ok.ac.shape == (60,)


def test_detect_sessions_in_continuous_hr():
    t = np.arange(0, 600, 1.0)
    hr = np.full(t.size, 65.0)
    hr[100:160] = 150.0          # sesión de 60 min
    hr[125:128] = 80.0           # pausa corta: misma sesión
    hr[300:306] = 160.0          # 6 min: muy corto
    hr[400:430] = 140.0          # sesión de 30 min
    assert detect_sessions(t, hr, PROFILE) == [(100, 160), (400, 430)]


def test_estimate_profile():
    rng = np.random.default_rng(0)
    rest = rng.normal(60, 5, 5000)
    sessions = rng.normal(150, 10, 2000)
    prof = estimate_hr_profile(np.r_[rest, sessions], sessions)
    assert 45 < prof.hr_rest < 60 and 170 < prof.hr_max < 190
    assert estimate_hr_profile(rest, age=40).hr_max == pytest.approx(180.0)
