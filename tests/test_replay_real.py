"""Pruebas del replay con datos reales en UVA/Padova y mGIPsim (mpc/replay_real.py). Sin red ni datos reales."""

import numpy as np
import pytest

from mpc import mgipsim as mg
from mpc import uva_padova as uva
from mpc.replay_real import (DayInputs, ExternalModel, fit_external, nearest_virtual, uva_cho_series,
                             uva_param_array, uva_simulate)


def _day(basal_u_min, G=120.0, meals=(), boluses=(), ac=None, n=1440):
    ins = np.full(n, basal_u_min)
    for t, u in boluses:
        ins[t] += u
    t = np.arange(0, n, 15)
    return DayInputs(n=n, cgm_t=t, cgm=np.full(t.size, G), meals=list(meals), ins_u_min=ins, basal_u_min=basal_u_min,
                     ac=np.zeros(n) if ac is None else ac)


def test_uva_rk4_igual_al_original():
    """El RK4 compilado reproduce el dopri5 minuto a minuto del mundo de prueba (< 0,05 mg/dL)."""
    p = uva.load_params("adult#003")
    n, meals = 600, [(60, 60.0), (400, 30.0)]
    basal = uva.basal_u_per_min(p)
    ins = np.full(n, basal)
    ins[55] += 6.0
    patient = uva.UVAPadovaPatient(p)
    planned = np.zeros(n)
    for t, g in meals:
        planned[t] += g
    ref = [patient.subcutaneous_glucose]
    for k in range(n):
        patient.step(planned[k], ins[k])
        ref.append(patient.subcutaneous_glucose)
    X, _ = uva_simulate(uva.initial_state(p), uva_param_array(p), uva_cho_series(meals, n), ins, np.zeros(4), 2)
    assert np.max(np.abs(np.array(ref) - X[:, 12] / p["Vg"])) < 0.05


@pytest.mark.parametrize("kind,virtual", [("uva", "adult#003"), ("mgipsim", "Patient_3")])
@pytest.mark.parametrize("Gb,factor", [(70.0, 1.0), (130.0, 0.7), (220.0, 1.6)])
def test_equilibrio_con_la_basal_real(kind, virtual, Gb, factor):
    """Sin comidas, con una basal distinta de la de la persona virtual, la glucosa se queda en Gb."""
    m = ExternalModel(kind, virtual)
    m.values["Gb"] = Gb
    base = uva.basal_u_per_min(uva.load_params(virtual)) if kind == "uva" else mg.basal_u_per_h(virtual) / 60.0
    d = _day(base * factor, G=Gb)
    r = m.replay(d)
    assert r is not None
    assert np.max(np.abs(r - Gb)) < 0.5


def test_comida_sube_y_bolo_baja():
    for kind, virtual in (("uva", "adult#001"), ("mgipsim", "Patient_1")):
        m = ExternalModel(kind, virtual)
        base = uva.basal_u_per_min(uva.load_params(virtual)) if kind == "uva" else mg.basal_u_per_h(virtual) / 60.0
        meal = m.replay(_day(base, meals=[(300, 60.0)]))
        bolus = m.replay(_day(base, boluses=[(300, 3.0)]))
        assert meal.max() > 150.0
        assert bolus.min() < 100.0


def test_ejercicio_igual_al_mgipsim_original():
    """Con los valores de la persona virtual (Gb = 6 mmol/L y su basal), el día con ejercicio es el del original."""
    name = "Patient_2"
    base = mg.basal_u_per_h(name) / 60.0
    p = mg.load_params(name)
    m = ExternalModel("mgipsim", name, {"s_ins": 1.0, "Gb": 6.0 * mg.MGDL_PER_MMOL, "s_vel": 1.0, "s_cho": 1.0})
    ac = np.zeros(900)
    ac[300:360] = 5000.0
    d = _day(base, G=6.0 * mg.MGDL_PER_MMOL, ac=ac, n=900)
    ours = m.replay(d)
    patient = mg.MGIPsimPatient(p, mg.basal_u_per_h(name))
    hr = mg.ac_to_hr(ac, p["HRrest"], p["HRmax"])
    ref = [patient.interstitial_glucose]
    for k in range(900):
        patient.step(hr=hr[k])
        ref.append(patient.interstitial_glucose)
    ref = np.array(ref)[d.cgm_t]
    assert np.ptp(ref) > 5.0                       # el ejercicio sí mueve la glucosa
    assert np.max(np.abs(ours - ref)) < 0.5


@pytest.mark.parametrize("kind,virtual", [("uva", "adult#005"), ("mgipsim", "Patient_5")])
def test_el_ajuste_recupera_parametros_conocidos(kind, virtual):
    """Días generados por el mismo modelo con valores conocidos: el ajuste los encuentra y el error es casi 0."""
    true = {"s_ins": 1.6, "Gb": 150.0, "s_vel": 0.7, "s_cho": 1.3}
    m = ExternalModel(kind, virtual, dict(true))
    base = uva.basal_u_per_min(uva.load_params(virtual)) if kind == "uva" else mg.basal_u_per_h(virtual) / 60.0
    days = []
    for k in range(3):
        d = _day(base * (0.9 + 0.1 * k), G=150.0, meals=[(420, 40.0 + 10 * k), (800, 60.0), (1200, 50.0)],
                 boluses=[(415, 3.0), (795, 5.0 + k), (1195, 4.0)])
        d.cgm = m.replay(d)
        days.append(d)
    fit = fit_external(kind, virtual, days, n_starts=2)
    assert fit.rmsd < 2.0
    assert abs(fit.model.values["Gb"] - true["Gb"]) < 10.0
    assert abs(np.log(fit.model.values["s_ins"] / true["s_ins"])) < 0.2


def test_pronostico_corrige_el_nivel():
    """Con el nivel corregido en el origen, el pronóstico de un modelo perfecto es exacto."""
    m = ExternalModel("mgipsim", "Patient_4")
    base = mg.basal_u_per_h("Patient_4") / 60.0
    d = _day(base, meals=[(420, 50.0)], boluses=[(415, 4.0)])
    d.cgm = m.replay(d)
    fc = m.forecast(d, [int(t) for t in d.cgm_t if t % 30 == 0], (30, 120))
    for h in (30, 120):
        t, pred, obs = fc[h]
        assert len(t) > 10
        assert np.max(np.abs(np.array(pred) - np.array(obs))) < 1e-6


def test_persona_virtual_mas_parecida():
    assert nearest_virtual("mgipsim", mg.basal_u_per_h("Patient_7") * 24.0) == "Patient_7"
    assert nearest_virtual("uva", uva.basal_u_per_min(uva.load_params("adult#002")) * 1440.0) == "adult#002"
