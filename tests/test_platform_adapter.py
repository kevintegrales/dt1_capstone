"""Adaptador de la plataforma (MCP) → DayData, probado con un servidor falso (sin datos reales).

El formato de las respuestas es el del servidor real (verificado): columnas por tabla,
horas ISO en UTC y en la zona del paciente, unidades explícitas.
"""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from t1dsim import default_params, update
from t1dsim.data import mcp_client
from t1dsim.data.mcp_client import MCPClient, credentials_from_env
from t1dsim.data.platform import DayRules, PlatformSource, build_days, sensor_interval_min, session_kind, valid_runs
from t1dsim.fit import FitSettings, fit_day
from t1dsim.sensor import SensorModel
from t1dsim.synthetic import synthetic_day

ZONE = "Europe/Madrid"
TZ = ZoneInfo(ZONE)


def local(y, m, d, hh=0, mm=0):
    return datetime(y, m, d, hh, mm, tzinfo=TZ)


def iso_utc(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class FakeClient:
    """Servidor falso: devuelve tablas fijas filtradas por días locales, como el real."""

    def __init__(self, glucose=(), treatments=(), activities=(), exercise=()):
        self.tables = {
            "serie_glucosa": pd.DataFrame(list(glucose), columns=["hora_utc", "glucosa_mg_dl", "observado", "interpolado"]),
            "tratamientos": pd.DataFrame(list(treatments), columns=["tipo", "hora_utc", "carbohidratos_g", "insulina_u"]),
            "actividades": pd.DataFrame(list(activities), columns=["id", "deporte", "inicio_utc", "duracion_s", "fc_prom_lpm"]),
            "ejercicio_5min": pd.DataFrame(list(exercise), columns=["actividad_id", "hora_utc", "fc_prom_lpm"]),
        }

    def call(self, name, **kwargs):
        assert name == "listar_pacientes"
        return {"pacientes": [{"codigo": "FAKE-1", "zona": ZONE, "atribucion": {"licencia": "CC BY 4.0"}}]}

    def table(self, name, codigo, desde, hasta, orden="asc", **kwargs):
        df = self.tables[name]
        if df.empty:
            return df.copy(), {}
        col = "inicio_utc" if name == "actividades" else "hora_utc"
        t = pd.to_datetime(df[col], utc=True)
        d0 = datetime.fromisoformat(str(desde)).replace(tzinfo=TZ)
        d1 = datetime.fromisoformat(str(hasta)).replace(tzinfo=TZ) + timedelta(days=1)
        return df[(t >= d0) & (t < d1)].reset_index(drop=True), {}


def grid(start, end, step_obs=15, value=lambda t: 120.0):
    """Grilla de 5 min como la de la plataforma: observada cada ``step_obs`` minutos, interpolada el resto."""
    rows, t = [], start.astimezone(timezone.utc)
    while t < end.astimezone(timezone.utc):
        observed = (t.minute % step_obs) == 0
        rows.append((iso_utc(t), value(t), observed, not observed))
        t += timedelta(minutes=5)
    return rows


def typical_treatments(day, basal=True):
    out = [("meal", iso_utc(local(*day, 8, 0)), 40.0, None), ("rapid_insulin", iso_utc(local(*day, 8, 0)), None, 3.0),
           ("meal", iso_utc(local(*day, 13, 30)), 60.0, None), ("rapid_insulin", iso_utc(local(*day, 13, 30)), None, 4.0)]
    if basal:
        out.append(("basal_insulin", iso_utc(local(*day, 22, 0)), None, 20.0))
    return out


def test_local_days_daylight_saving_and_observed_only():
    glucose = grid(local(2021, 10, 30), local(2021, 11, 2))
    treatments = sum((typical_treatments(d) for d in [(2021, 10, 30), (2021, 10, 31), (2021, 11, 1)]), [])
    days = build_days(PlatformSource(FakeClient(glucose, treatments)), "FAKE-1", "2021-10-30", "2021-11-01")
    assert [d.n_minutes for d in days] == [1440, 1500, 1440]   # el 31 de octubre tiene 25 horas
    dst = days[1]
    assert dst.info["intervalo_sensor_min"] == 15.0
    assert len(dst.cgm_t) == 100 and np.all(np.diff(dst.cgm_t) == 15)  # solo celdas observadas
    assert all(d.valid for d in days)
    # 08:00 hora local del 31 de octubre son 9 h después de la medianoche (la hora 2-3 se repite)
    assert dst.boluses[0] == (540, 3.0) and dst.meals[0] == (540, 40.0)


def test_events_units_and_meals_without_grams():
    glucose = grid(local(2021, 12, 1), local(2021, 12, 2))
    treatments = typical_treatments((2021, 12, 1)) + [
        ("meal", iso_utc(local(2021, 12, 1, 18, 0)), None, None),           # sin gramos: se ignora
        ("rescue_carbs", iso_utc(local(2021, 12, 1, 3, 15)), 15.0, None),   # rescate: es una comida
    ]
    day = build_days(PlatformSource(FakeClient(glucose, treatments)), "FAKE-1", "2021-12-01", "2021-12-01")[0]
    assert day.boluses == [(480, 3.0), (810, 4.0)]
    assert sorted(day.meals) == [(195, 15.0), (480, 40.0), (810, 60.0)]
    assert day.ub == pytest.approx(20.0 * 1e6 / 1440)
    assert day.info["basal_registrada_hoy"] and day.info["weight_assumed"] and day.weight == 70.0
    assert day.info["atribucion"]["licencia"] == "CC BY 4.0"


def test_basal_is_carried_from_recent_days_and_missing_basal_invalidates():
    glucose = grid(local(2021, 12, 1), local(2021, 12, 3))
    treatments = typical_treatments((2021, 12, 1)) + typical_treatments((2021, 12, 2), basal=False)
    days = build_days(PlatformSource(FakeClient(glucose, treatments)), "FAKE-1", "2021-12-01", "2021-12-02")
    assert days[1].info["basal_u_dia"] == 20.0 and not days[1].info["basal_registrada_hoy"]
    assert days[1].valid
    no_basal = typical_treatments((2021, 12, 1), basal=False)
    day = build_days(PlatformSource(FakeClient(glucose, no_basal)), "FAKE-1", "2021-12-01", "2021-12-01")[0]
    assert not day.valid and "sin basal" in day.info["motivo"]


def test_validity_respects_the_sensor_interval():
    treatments = typical_treatments((2021, 12, 1))
    every15 = grid(local(2021, 12, 1), local(2021, 12, 2), step_obs=15)
    assert build_days(PlatformSource(FakeClient(every15, treatments)), "FAKE-1", "2021-12-01", "2021-12-01")[0].valid
    with_gap = [r for r in every15 if not (local(2021, 12, 1, 10) <= pd.Timestamp(r[0]) < local(2021, 12, 1, 14))]
    day = build_days(PlatformSource(FakeClient(with_gap, treatments)), "FAKE-1", "2021-12-01", "2021-12-01")[0]
    assert not day.valid and "hueco" in day.info["motivo"]
    # Falta una de cada dos lecturas: con un solo día el intervalo parecería de 30 min, por eso
    # se infiere sobre todo el rango o se da explícito.
    observed = [r for r in every15 if r[2]]
    sparse = [r for r in every15 if not r[2]] + observed[::2]
    rules = DayRules(sensor_interval_min=15.0)
    day = build_days(PlatformSource(FakeClient(sparse, treatments)), "FAKE-1", "2021-12-01", "2021-12-01", rules)[0]
    assert not day.valid and "cobertura" in day.info["motivo"]
    with_loss = grid(local(2021, 12, 1), local(2021, 12, 4))
    with_loss = [r for i, r in enumerate(with_loss) if not (r[2] and 300 < i < 450 and i % 2)]
    assert sensor_interval_min(pd.to_datetime([r[0] for r in with_loss if r[2]], utc=True)) == 15.0
    t = pd.to_datetime([r[0] for r in grid(local(2021, 12, 1), local(2021, 12, 1, 6), step_obs=5)], utc=True)
    assert sensor_interval_min(t) == 5.0


def test_sensor_interval_is_inferred_day_by_day():
    """Cambio de sensor de 15 a 5 min, días mixtos del Libre (15 min + tramos de 5) y lecturas perdidas."""
    days_tr = [(2021, 12, d) for d in range(1, 6)]
    treatments = sum((typical_treatments(d) for d in days_tr), [])
    glucose = (grid(local(2021, 12, 1), local(2021, 12, 3), step_obs=15)       # días 1 y 2: cada 15 min
               + grid(local(2021, 12, 3), local(2021, 12, 4), step_obs=5))     # día 3: cada 5 min
    mixed = grid(local(2021, 12, 4), local(2021, 12, 5), step_obs=15)         # día 4: 15 min + 8 h cada 5 min
    mixed = [(t, v, o or local(2021, 12, 4, 8) <= pd.Timestamp(t) < local(2021, 12, 4, 16), i) for t, v, o, i in mixed]
    every5 = grid(local(2021, 12, 5), local(2021, 12, 6), step_obs=5)           # día 5: cada 5 min, falta el 40 %
    lossy = [(t, v, o and k % 5 not in (1, 3), i) for k, (t, v, o, i) in enumerate(every5)]
    days = build_days(PlatformSource(FakeClient(glucose + mixed + lossy, treatments)), "FAKE-1", "2021-12-01", "2021-12-05")
    assert [d.info["intervalo_sensor_min"] for d in days] == [15.0, 15.0, 5.0, 15.0, 5.0]
    assert [round(d.info["cobertura"], 2) for d in days[:4]] == [1.0, 1.0, 1.0, 1.0]  # nunca sobre 100 %
    assert all(d.valid for d in days[:4])
    assert not days[4].valid and days[4].info["cobertura"] == pytest.approx(0.6, abs=0.01) and "cobertura" in days[4].info["motivo"]
    # Con un intervalo fijo se usa ese para todos los días: el día 3 queda con cobertura 100 % a 15 min
    fixed = build_days(PlatformSource(FakeClient(glucose + mixed + lossy, treatments)), "FAKE-1", "2021-12-01",
                       "2021-12-05", DayRules(sensor_interval_min=15.0))
    assert all(d.info["intervalo_sensor_min"] == 15.0 for d in fixed) and fixed[4].valid


def test_exercise_from_heart_rate_every_5_min():
    glucose = grid(local(2021, 12, 1), local(2021, 12, 2))
    start = local(2021, 12, 1, 17, 0)
    activities = [(7, "Run", iso_utc(start), 3600, 150.0)]
    exercise = [(7, iso_utc(start + timedelta(minutes=5 * k)), 150.0) for k in range(12)]
    from t1dsim.exercise_hr import HRProfile, hr_to_ac
    prof = HRProfile(hr_rest=50, hr_max=190, vo2max=50)
    day = build_days(PlatformSource(FakeClient(glucose, typical_treatments((2021, 12, 1)), activities, exercise)),
                     "FAKE-1", "2021-12-01", "2021-12-01", hr_profile=prof)[0]
    assert day.sessions == [(1020, 1080, "aerobic")]
    np.testing.assert_allclose(day.ac[1020:1080], hr_to_ac(150.0, prof))
    assert np.all(day.ac[:1020] == 0) and np.all(day.ac[1080:] == 0) and day.valid
    assert session_kind("WeightTraining") == "strength" and session_kind("HIIT") == "intervals"


def test_adapter_feeds_the_personalization():
    """Un día sintético servido por el servidor falso a 15 min: el ajuste recupera p3."""
    true = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0, Ib=0.0)
    ub = 20.0 * 1e6 / 1440
    day0, truth = synthetic_day(true, sensor=SensorModel(noise="none", rounding=False), ub=ub, tod0=0.0)
    start = local(2021, 12, 1)
    glucose = [(iso_utc(start + timedelta(minutes=5 * k)), float(truth["Gcgm"][5 * k]), (5 * k) % 15 == 0,
                (5 * k) % 15 != 0) for k in range(288)]
    treatments = ([("rapid_insulin", iso_utc(start + timedelta(minutes=t)), None, u) for t, u in day0.boluses]
                  + [("meal", iso_utc(start + timedelta(minutes=t)), g, None) for t, g in day0.meals]
                  + [("basal_insulin", iso_utc(start + timedelta(hours=22)), None, 20.0)])
    day = build_days(PlatformSource(FakeClient(glucose, treatments)), "FAKE-1", "2021-12-01", "2021-12-01")[0]
    assert day.valid and day.ub == pytest.approx(ub)
    fit = fit_day(day, default_params(), FitSettings(n_starts=2))
    assert fit.value("p3") == pytest.approx(2.2e-5, rel=0.05)
    assert fit.rmsd < 1.0


def test_valid_runs():
    class D:
        def __init__(self, v):
            self.valid = v
    assert valid_runs([D(True), D(True), D(False), D(True), D(True), D(True)]) == [(3, 3), (0, 2)]


def test_client_joins_pages_and_reads_credentials(tmp_path, monkeypatch):
    pages = [{"columnas": {"a": [1, 2], "b": ["x", "y"]}, "siguiente_cursor": "c1", "unidades": {"a": "U"}},
             {"columnas": {"a": [3], "b": ["z"]}, "siguiente_cursor": None}]
    calls = []

    def fake_call(self, name, **kwargs):
        calls.append(kwargs)
        return pages[len(calls) - 1]

    monkeypatch.setattr(MCPClient, "call", fake_call)
    client = MCPClient(url="https://example.invalid/mcp", token="tok", cf_id="id", cf_secret="sec")
    table, meta = client.table("serie_glucosa", codigo="X", desde="2021-01-01", hasta="2021-01-02")
    assert table["a"].tolist() == [1, 2, 3] and meta["paginas"] == 2 and meta["unidades"] == {"a": "U"}
    assert calls[1] == {"codigo": "X", "cursor": "c1"}
    assert client.headers["User-Agent"] == mcp_client.USER_AGENT

    cfg = tmp_path / "mcp.txt"
    cfg.write_text('claude mcp add --transport http gemelo https://api.example.invalid/mcp --header '
                   '"Authorization: Bearer gml_FAKE123" --header "CF-Access-Client-Id: abc.access" '
                   '--header "CF-Access-Client-Secret: shh"', encoding="utf-8")
    for var in ("DM1LAB_MCP_TOKEN", "DM1LAB_CF_ID", "DM1LAB_CF_SECRET", "DM1LAB_MCP_URL"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("DM1LAB_MCP_CONFIG", str(cfg))
    assert credentials_from_env() == ("https://api.example.invalid/mcp", "gml_FAKE123", "abc.access", "shh")
