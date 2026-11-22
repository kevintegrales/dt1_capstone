"""Población amplia de las pruebas finales (mpc/poblacion.py) y su reparto en fases (pruebas_finales/fases.py)."""

import numpy as np

from mpc import bench
from mpc.bench import EVAL, TUNE
from mpc.poblacion import (ADULT, MINOR, TDD_RANGE, cohort_patient, covariables, describe, mgipsim_person_amplia,
                           uva_person_amplia)


def test_covariables_are_reproducible_and_balanced():
    assert covariables(7) == covariables(7)
    block = [covariables(k) for k in range(90)]
    assert sum(c.grupo == MINOR for c in block) == 30            # una de cada tres en cohorte y UVA/Padova
    every = {(g, p) for g in (MINOR, ADULT) for p in ("sedentario", "moderado", "activo")}
    for start in (0, 9, 45):                                      # cada 9 personas seguidas: todas las combinaciones
        assert {(c.grupo, c.perfil) for c in block[start:start + 9]} == every
    assert all(c.grupo == ADULT for c in (covariables(k, adults_only=True) for k in range(30)))


def test_every_world_gives_plausible_people():
    for make in (cohort_patient, uva_person_amplia, mgipsim_person_amplia):
        for k in range(12):
            d = describe(make(k))
            lo, hi = TDD_RANGE[d["grupo"]]
            assert lo - 1e-9 <= d["tdd_kg_efectiva"] <= hi + 1e-9
            assert 15 <= d["peso"] <= 130 and 90 <= d["carbs"] <= 350


def test_amplia_seeds_do_not_touch_tuning_history_or_old_worlds():
    uva = bench.UVAWorld(n=300, poblacion="amplia")
    mg = bench.MGIPsimBenchWorld(n=300, poblacion="amplia")
    co = bench.CohortWorld(n=300, poblacion="amplia")

    def seeds(world, kind, ks):
        return {seed for k in ks for _, _, seed in world.days(world.subjects()[k], 30 if world is not mg else 6, kind)}

    for w in (uva, mg, co):
        ev, tu = seeds(w, EVAL, range(0, 300, 7)), seeds(w, TUNE, range(0, 300, 7))
        assert not ev & tu
        assert min(ev) >= 20_000_000 and min(tu) >= 40_000_000   # lejos de titulación e historial (≈ 0,7–7,7 M)


def test_phase_blocks_and_plan():
    from pruebas_finales.fases import FASES
    from pruebas_finales.persona import plan_persona
    blocks = [f["personas"] for f in FASES.values() if f["semillas"] == EVAL]
    assert all(a == b for (_, a), (b, _) in zip(blocks, blocks[1:]))   # bloques seguidos, sin repetir personas
    plan = plan_persona("uva", 1, EVAL)
    assert len({seed for *_, seed in plan}) == 30
    assert not any("TBR ≤" in v.name for v, *_ in plan)                # T7 solo en k % 5 == 0
    assert any("TBR ≤" in v.name for v, *_ in plan_persona("uva", 5, EVAL))
    ex = plan_persona("mgipsim", 1, EVAL)
    assert all(s != "none" for v, s, *_ in ex if "ejercicio" in v.name or "sesión" in v.name)
    assert np.isfinite(len(ex))
