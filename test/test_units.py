import math

import pytest

from thermoforge.core.units import UnitConversionError, convert


def test_pressure_conversion():
    assert convert(25, "MPa", "bar") == pytest.approx(250.0)


def test_mass_conversion():
    assert convert(1000, "g", "kg") == pytest.approx(1.0)


def test_length_conversion():
    assert convert(1, "km", "m") == pytest.approx(1000.0)


def test_celsius_to_kelvin():
    assert convert(25, "degC", "K") == pytest.approx(298.15)


def test_fahrenheit_to_celsius():
    assert convert(32, "degF", "degC") == pytest.approx(0.0)


def test_kelvin_to_celsius():
    assert convert(273.15, "K", "degC") == pytest.approx(0.0)


def test_incompatible_dimensions_are_rejected():
    with pytest.raises(UnitConversionError):
        convert(1, "kg", "m")


def test_unknown_unit_is_rejected():
    with pytest.raises(UnitConversionError):
        convert(1, "unknown_unit", "m")


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_non_finite_values_are_rejected(value):
    with pytest.raises(ValueError):
        convert(value, "m", "km")


def test_boolean_is_rejected():
    with pytest.raises(TypeError):
        convert(True, "m", "km")