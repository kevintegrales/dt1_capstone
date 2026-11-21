"""Patrón de comidas de una persona (mpc/meal_pattern.py)."""

import numpy as np

from mpc.meal_pattern import learn_meal_pattern, pattern_score


def history(n_days, rng, skip=0.0, snack=True):
    days = []
    for _ in range(n_days):
        meals = []
        for center, grams in ((480, 30.0), (810, 60.0), (1230, 50.0)):
            if rng.random() >= skip:
                meals.append((center + rng.normal(0, 20), grams * float(np.exp(rng.normal(0, 0.2)))))
        if snack:
            meals.append((rng.uniform(600, 1100), 8.0))            # colación chica: no es comida principal
        days.append(meals)
    return days


def test_learns_three_slots_with_times_and_grams():
    slots = learn_meal_pattern(history(60, np.random.default_rng(0)))
    assert len(slots) == 3
    for s, (center, grams) in zip(slots, ((480, 30.0), (810, 60.0), (1230, 50.0))):
        assert abs(s.tod_median - center) < 15 and abs(s.grams - grams) / grams < 0.15
        assert s.contains(center) and not s.contains(center + 180) and s.prob > 0.75


def test_probability_reflects_skipped_meals():
    slots = learn_meal_pattern(history(200, np.random.default_rng(1), skip=0.3))
    assert all(0.55 < s.prob < 0.8 for s in slots)


def test_not_enough_history_gives_no_pattern():
    assert learn_meal_pattern(history(3, np.random.default_rng(2))) == []
    assert learn_meal_pattern([[] for _ in range(30)]) == []


def test_score_on_new_days():
    rng = np.random.default_rng(3)
    slots = learn_meal_pattern(history(60, rng, snack=False))
    score = pattern_score(slots, history(30, rng, snack=False))
    assert min(score["acierto"]) > 0.7 and score["cobertura"] > 0.75 and score["error_gramos_log"] < 0.3
