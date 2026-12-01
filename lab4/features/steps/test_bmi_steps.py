import pytest
from main import bmi, bmi_category
from pytest_bdd import given, parsers, scenarios, then, when


@pytest.fixture
def context():
    return {}


@given(parsers.parse("вес {weight} кг и рост {height} м"), target_fixture="context")
def given_weight_height(weight, height):
    return {"weight": float(weight), "height": float(height)}


@when("я рассчитываю BMI")
def when_calc_bmi(context):
    try:
        context["result"] = bmi(context["weight"], context["height"])
        context["error"] = None
    except ValueError as e:
        context["error"] = e


@when("я запрашиваю категорию BMI")
def when_calc_category(context):
    try:
        context["category"] = bmi_category(context["weight"], context["height"])
        context["error"] = None
    except ValueError as e:
        context["error"] = e


@then(parsers.parse("результат примерно равен {expected}"))
def then_result_approx(context, expected):
    assert context["result"] == pytest.approx(float(expected), rel=1e-2)


@then(parsers.parse('категория равна "{expected}"'))
def then_category(context, expected):
    assert context["category"] == expected


@then("возникает ошибка ValueError")
def then_value_error(context):
    assert isinstance(context["error"], ValueError)


scenarios("../bmi.feature")
