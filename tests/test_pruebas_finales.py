"""Pruebas finales (archivo/planes_y_bitacoras/pruebas_finales/PLAN.md): cohortes reproducibles, anclaje y batería."""

import sys
from pathlib import Path

import numpy as np

from mpc import bench
from mpc.config import CalculatorSettings
from mpc.practice import UVA_ORDER, uva_person, uva_sampled_params

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pruebas_finales"))


def test_uva_cohort_is_reproducible_and_keeps_the_originals():
    a, b = uva_sampled_params(UVA_ORDER[5], 35), uva_sampled_params(UVA_ORDER[5], 35)
    assert a == b
    assert uva_person(3).name == bench.get_world("uva", n=40).label(UVA_ORDER[3])[0]
    p = uva_person(31)
    assert p.index == 3031 and p.uva["kmin"] <= p.uva["kmax"]
    world = bench.get_world("uva", n=40)
    assert world.subjects()[:30] == list(UVA_ORDER) and world.subjects()[30] == "uva#0030"


def test_anchor_clips_icr_and_cf_around_the_titrated_therapy():
    ref = CalculatorSettings(icr=15.0, cf=50.0)
    out = bench.anchored(CalculatorSettings(icr=3.0, cf=200.0), ref, (0.8, 1.25))
    assert np.isclose(out.icr, 12.0) and np.isclose(out.cf, 62.5)
    inside = bench.anchored(CalculatorSettings(icr=14.0, cf=55.0), ref, (0.8, 1.25))
    assert inside.icr == 14.0 and inside.cf == 55.0


def test_battery_names_are_unique_and_every_world_has_the_priority_a_tests():
    import correr
    for world in ("cohorte", "uva", "mgipsim"):
        tests = correr.battery(world)
        names = [v.name for _, _, _, vs in tests for v in vs]
        assert len(names) == len(set(names)), world
        assert {"T1", "T2", "T3"} <= {t[0] for t in tests if t[1] == "A"}
        for _, _, _, vs in tests:
            assert all(dict(v.world).get("quiet_night") for v in vs)
