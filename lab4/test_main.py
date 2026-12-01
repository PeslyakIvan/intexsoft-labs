import pytest
from main import bmi, bmi_category


def test_bmi_normal_value():
    assert bmi(70, 1.75) == pytest.approx(22.857, rel=1e-2)


def test_bmi_returns_float():
    assert isinstance(bmi(60, 1.6), float)


def test_bmi_negative_weight_raises():
    with pytest.raises(ValueError):
        bmi(-1, 1.7)


def test_bmi_zero_height_raises():
    with pytest.raises(ValueError):
        bmi(70, 0)


def test_bmi_negative_height_raises():
    with pytest.raises(ValueError):
        bmi(70, -1.5)


def test_category_underweight():
    assert bmi_category(45, 1.7) == "underweight"


def test_category_normal():
    assert bmi_category(70, 1.75) == "normal"


def test_category_overweight():
    assert bmi_category(85, 1.75) == "overweight"


def test_category_obesity():
    assert bmi_category(110, 1.75) == "obesity"


def test_category_boundary_normal_to_overweight():
    assert bmi_category(76.57, 1.75) == "overweight"


def test_category_invalid_input():
    with pytest.raises(ValueError):
        bmi_category(0, 1.7)
