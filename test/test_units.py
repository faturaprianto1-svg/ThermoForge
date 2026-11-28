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

def test_extremely_large_integer_is_rejected():
    with pytest.raises(ValueError):
        convert(10**400, "m", "km")


def test_conversion_result_overflow_is_rejected():
    with pytest.raises(UnitConversionError):
        convert(1e308, "km", "m")


# Temperature-difference conversion tests

def test_celsius_temperature_difference_to_kelvin():
    from thermoforge.core.units import convert_temperature_difference

    assert convert_temperature_difference(
        25, "delta_degC", "delta_K"
    ) == pytest.approx(25.0)


def test_fahrenheit_temperature_difference_to_celsius():
    from thermoforge.core.units import convert_temperature_difference

    assert convert_temperature_difference(
        45, "delta_degF", "delta_degC"
    ) == pytest.approx(25.0)


def test_celsius_temperature_difference_to_fahrenheit():
    from thermoforge.core.units import convert_temperature_difference

    assert convert_temperature_difference(
        100, "delta_degC", "delta_degF"
    ) == pytest.approx(180.0)


@pytest.mark.parametrize(
    ("value", "from_unit", "to_unit"),
    [
        (25.0, "delta_degC", "delta_K"),
        (25.0, "delta_K", "delta_degC"),
        (45.0, "delta_degF", "delta_degC"),
        (25.0, "delta_degC", "delta_degF"),
    ],
)
def test_temperature_difference_round_trip(
    value, from_unit, to_unit
):
    from thermoforge.core.units import convert_temperature_difference

    converted = convert_temperature_difference(
        value, from_unit, to_unit
    )
    restored = convert_temperature_difference(
        converted, to_unit, from_unit
    )

    assert restored == pytest.approx(value)


def test_zero_temperature_difference_is_supported():
    from thermoforge.core.units import convert_temperature_difference

    assert convert_temperature_difference(
        0, "delta_degC", "delta_degF"
    ) == pytest.approx(0.0)


def test_integer_temperature_difference_returns_float():
    from thermoforge.core.units import convert_temperature_difference

    result = convert_temperature_difference(
        25, "delta_degC", "delta_K"
    )

    assert isinstance(result, float)


@pytest.mark.parametrize(
    ("from_unit", "to_unit"),
    [
        ("K", "delta_degC"),
        ("delta_degC", "degC"),
        ("degF", "delta_K"),
    ],
)
def test_absolute_temperature_units_are_rejected(
    from_unit, to_unit
):
    from thermoforge.core.units import convert_temperature_difference

    with pytest.raises(UnitConversionError):
        convert_temperature_difference(25, from_unit, to_unit)


def test_unknown_temperature_difference_unit_is_rejected():
    from thermoforge.core.units import convert_temperature_difference

    with pytest.raises(UnitConversionError):
        convert_temperature_difference(
            25, "delta_unknown", "delta_K"
        )


@pytest.mark.parametrize("value", [True, False, "25", None])
def test_invalid_temperature_difference_input_is_rejected(value):
    from thermoforge.core.units import convert_temperature_difference

    with pytest.raises(TypeError):
        convert_temperature_difference(
            value, "delta_degC", "delta_K"
        )


@pytest.mark.parametrize(
    "value", [float("nan"), float("inf"), -float("inf")]
)
def test_non_finite_temperature_difference_is_rejected(value):
    from thermoforge.core.units import convert_temperature_difference

    with pytest.raises(ValueError):
        convert_temperature_difference(
            value, "delta_degC", "delta_K"
        )


def test_extremely_large_temperature_difference_integer_is_rejected():
    from thermoforge.core.units import convert_temperature_difference

    with pytest.raises(ValueError):
        convert_temperature_difference(
            10**400, "delta_degC", "delta_K"
        )


def test_temperature_difference_conversion_overflow_is_rejected():
    from thermoforge.core.units import convert_temperature_difference

    with pytest.raises(UnitConversionError):
        convert_temperature_difference(
            1e308, "delta_K", "delta_degF"
        )
