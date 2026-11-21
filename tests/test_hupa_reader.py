"""Lector del conjunto público HUPA-UCM (t1dsim/data/hupa.py), con un archivo sintético del mismo formato."""

import numpy as np
import pandas as pd
import pytest

from t1dsim.data import hupa


@pytest.fixture
def folder(tmp_path):
    t = pd.date_range("2020-06-26T22:15:00", periods=288 * 4, freq="5min")
    rng = np.random.default_rng(0)
    knots = np.arange(0, len(t) + 3, 3)
    g = np.interp(np.arange(len(t)), knots, 130 + np.cumsum(rng.normal(0, 5, len(knots))))
    df = pd.DataFrame({"time": t.strftime("%Y-%m-%dT%H:%M:%S"), "glucose": g, "calories": 10.0, "heart_rate": 70.0,
                       "steps": 0.0, "basal_rate": 0.066, "bolus_volume_delivered": 0.0, "carb_input": 0.0})
    for day in range(3):
        for hour, units, servings in ((9, 4.0, 3.0), (14, 6.0, 5.0)):
            i = int(np.argmin(np.abs((t - (pd.Timestamp("2020-06-27") + pd.Timedelta(days=day, hours=hour))).total_seconds())))
            df.loc[i, ["bolus_volume_delivered", "carb_input"]] = units, servings
    i0 = int(np.argmin(np.abs((t - pd.Timestamp("2020-06-28T17:00:00")).total_seconds())))
    df.loc[i0:i0 + 5, "heart_rate"] = 150.0                      # 30 min de ejercicio
    j0 = int(np.argmin(np.abs((t - pd.Timestamp("2020-06-29T02:00:00")).total_seconds())))
    df.loc[j0:j0 + 60, "glucose"] = np.linspace(100, 160, 61)     # 5 h en línea recta: hueco interpolado
    df.to_csv(tmp_path / "HUPA0099P.csv", sep=";", index=False)
    return tmp_path


def test_lists_codes_and_builds_days(folder):
    assert hupa.list_codes(folder) == ["HUPA-0099"]
    days = hupa.build_days("HUPA-0099", folder)
    assert [d.info["dia"] for d in days] == ["2020-06-26", "2020-06-27", "2020-06-28", "2020-06-29", "2020-06-30"]
    d = days[1]
    assert d.valid and d.n_minutes == 1440
    assert d.boluses == [(540, 4.0), (840, 6.0)]
    assert d.meals == [(540, 30.0), (840, 50.0)]                 # raciones de 10 g
    assert len(d.cgm) == 96 and set(np.diff(d.cgm_t)) == {15}    # una lectura cada 15 min
    assert d.info["basal_u_dia"] == pytest.approx(19.0, abs=0.05) and not d.info["bomba"]
    assert d.ub.mean() * 1440 / 1e6 == pytest.approx(19.0, abs=0.05)


def test_heart_rate_gives_exercise_sessions(folder):
    d = hupa.build_days("HUPA-0099", folder, hupa.HupaOptions(exercise=True))[2]
    assert d.sessions == [(1020, 1050, "aerobic")]
    assert d.ac[1020:1050].min() > 0 and d.ac[:1020].max() == 0
    assert hupa.build_days("HUPA-0099", folder)[2].sessions == []            # apagado por defecto


def test_long_straight_stretch_is_not_used_as_readings(folder):
    d = hupa.build_days("HUPA-0099", folder)[3]
    assert not np.any((d.cgm_t > 130) & (d.cgm_t < 410))         # el hueco interpolado no se usa
    assert not d.valid and "hueco" in d.info["motivo"]


def test_summary_is_aggregated(folder):
    s = hupa.person_summary("HUPA-0099", folder)
    assert s["dias"] == 5 and s["validos"] == 2 and s["carb_input_mediana"] == 4.0 and s["basal_u_dia"] == 19.0


def test_carb_units_are_detected_per_person():
    def table(values):
        return pd.DataFrame({"carb_input": values})
    assert hupa.carb_units(table([0, 3, 0.5, 6, 4, 2, 0]))[0] == 10.0        # raciones
    assert hupa.carb_units(table([0, 55, 80, 30, 100, 60]))[0] == 1.0        # gramos
    assert hupa.carb_units(table([1, 1, 1, 1, 1, 0, 1]))[0] is None          # solo marcas
    assert hupa.carb_units(table([0, 0]))[0] is None


def test_day_without_basal_uses_previous_days(folder):
    df = hupa.read_table("HUPA-0099", folder)
    df.loc[df["time"].dt.date.astype(str) == "2020-06-28", "basal_rate"] = 0.0
    d = hupa.build_days("HUPA-0099", folder, table=df)[2]
    assert d.info["basal_u_dia"] == pytest.approx(19.0, abs=0.1) and not d.info["basal_registrada_hoy"] and d.valid
