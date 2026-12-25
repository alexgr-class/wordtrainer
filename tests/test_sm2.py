from datetime import date
from services.sm2 import SM2Calculator


def test_sm2_first_three_successes():
    today = date(2026, 12, 23)

    r1 = SM2Calculator.calculate(2.5, 0, 0, quality=5, today=today)
    assert r1.repetitions == 1
    assert r1.interval_days == 1
    assert r1.ease_factor == 2.6
    assert r1.due_date == date(2026, 12, 24)

    r2 = SM2Calculator.calculate(r1.ease_factor, r1.interval_days, r1.repetitions, quality=4, today=today)
    assert r2.repetitions == 2
    assert r2.interval_days == 6
    assert r2.ease_factor == 2.6

    r3 = SM2Calculator.calculate(r2.ease_factor, r2.interval_days, r2.repetitions, quality=3, today=today)
    assert r3.repetitions == 3
    assert r3.interval_days == round(6 * 2.6)
    assert r3.ease_factor < 2.6


def test_sm2_failure_resets_repetitions_keeps_ef():
    today = date(2026, 12, 23)
    res = SM2Calculator.calculate(2.1, 15, 4, quality=1, today=today)
    assert res.repetitions == 0
    assert res.interval_days == 1
    assert res.ease_factor == 2.1
    assert res.due_date == date(2026, 12, 24)


def test_sm2_ef_minimum_clamp():
    today = date(2026, 12, 23)
    res = SM2Calculator.calculate(1.3, 6, 2, quality=3, today=today)
    assert res.ease_factor == 1.3
