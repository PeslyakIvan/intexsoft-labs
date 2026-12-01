import math

import pytest

from src.alert_rule import AlertRule


def test_value_below_threshold_does_not_trigger_alert():
    rule = AlertRule(threshold=85)
    assert rule.evaluate(84.9) is False


def test_value_equal_to_threshold_does_not_trigger_alert():
    rule = AlertRule(threshold=85)
    assert rule.evaluate(85) is False


def test_value_above_threshold_triggers_alert():
    rule = AlertRule(threshold=85)
    assert rule.evaluate(85.1) is True


def test_series_values_follow_rule():
    rule = AlertRule(threshold=85)
    values = [80, 85, 86, 90, 85, 84]
    assert rule.evaluate_series(values) == [False, False, True, True, False, False]


def test_hysteresis_prevents_flapping():
    rule = AlertRule(threshold=85, hysteresis=5)
    values = [86, 84, 83, 81, 80, 79]
    assert rule.evaluate_series(values) == [True, True, True, True, False, False]


def test_hysteresis_reset_and_retrigger():
    rule = AlertRule(threshold=85, hysteresis=5)
    assert rule.evaluate(90) is True
    assert rule.evaluate(82) is True
    assert rule.evaluate(80) is False
    assert rule.evaluate(85) is False
    assert rule.evaluate(86) is True


def test_reset_clears_state():
    rule = AlertRule(threshold=85, hysteresis=5)
    rule.evaluate(90)
    assert rule.is_active is True
    rule.reset()
    assert rule.is_active is False
    assert rule.evaluate(84) is False


def test_nan_value_raises_error():
    rule = AlertRule(threshold=85)
    with pytest.raises(ValueError):
        rule.evaluate(math.nan)


def test_nan_threshold_raises_error():
    with pytest.raises(ValueError):
        AlertRule(threshold=math.nan)


def test_negative_hysteresis_raises_error():
    with pytest.raises(ValueError):
        AlertRule(threshold=85, hysteresis=-1)


def test_nan_hysteresis_raises_error():
    with pytest.raises(ValueError):
        AlertRule(threshold=85, hysteresis=math.nan)
