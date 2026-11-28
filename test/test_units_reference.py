import pytest

from thermoforge.core.units import (
    UNITS,
    TEMPERATURE_DIFFERENCE_UNITS,
    convert,
    convert_temperature_difference,
)


REFERENCE_CASES = [
    # Length
    (1, "km", "m", 1000.0),
    (1, "um", "m", 1e-6),

    # Mass
    (1, "tonne", "kg", 1000.0),

    # Time
    (1, "h", "s", 3600.0),

    # Pressure
    (1, "atm", "Pa", 101325.0),
    (1, "MPa", "Pa", 1_000_000.0),
    (1, "bar", "Pa", 100000.0),

    # Energy
    (1, "kJ", "J", 1000.0),
    (1, "MJ", "J", 1_000_000.0),

    # Power
    (1, "MW", "W", 1_000_000.0),

    # Absolute temperature
    (0, "degC", "K", 273.15),
    (212, "degF", "degC", 100.0),
    (32, "degF", "degC", 0.0),
    (273.15, "K", "degC", 0.0),

    # Temperature differences
    (1, "delta_degC", "delta_degF", 1.8),
    (1, "delta_degF", "delta_K", 5.0 / 9.0),
    (100, "delta_degC", "delta_K", 100.0),
]


@pytest.mark.parametrize(
    "value, from_unit, to_unit, expected",
    REFERENCE_CASES,
)
def test_conversion_against_independent_reference_values(
    value,
    from_unit,
    to_unit,
    expected,
):
    if from_unit.startswith("delta_"):
        result = convert_temperature_difference(
            value,
            from_unit,
            to_unit,
        )
    else:
        result = convert(
            value,
            from_unit,
            to_unit,
        )

    assert result == pytest.approx(
        expected,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "value, from_unit, to_unit",
    [
        (25.0, "degC", "K"),
        (32.0, "degF", "degC"),
        (100.0, "degC", "degF"),
        (273.15, "K", "degF"),
    ],
)
def test_absolute_temperature_round_trip(
    value,
    from_unit,
    to_unit,
):
    converted = convert(value, from_unit, to_unit)
    restored = convert(converted, to_unit, from_unit)

    assert restored == pytest.approx(
        value,
        rel=1e-12,
        abs=1e-12,
    )



# Exhaustive round-trip tests for registered physical units.

UNIT_ROUND_TRIP_CASES = [
    (from_symbol, to_symbol)
    for from_symbol, source_unit in UNITS.items()
    for to_symbol, target_unit in UNITS.items()
    if source_unit.dimension == target_unit.dimension
]

TEMPERATURE_DIFFERENCE_ROUND_TRIP_CASES = [
    (from_symbol, to_symbol)
    for from_symbol in TEMPERATURE_DIFFERENCE_UNITS
    for to_symbol in TEMPERATURE_DIFFERENCE_UNITS
]


@pytest.mark.parametrize(
    "from_unit, to_unit",
    UNIT_ROUND_TRIP_CASES,
)
def test_all_registered_unit_pairs_round_trip(
    from_unit,
    to_unit,
):
    original_value = 123.456

    converted = convert(
        original_value,
        from_unit,
        to_unit,
    )

    restored = convert(
        converted,
        to_unit,
        from_unit,
    )

    assert restored == pytest.approx(
        original_value,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "from_unit, to_unit",
    TEMPERATURE_DIFFERENCE_ROUND_TRIP_CASES,
)
def test_all_temperature_difference_pairs_round_trip(
    from_unit,
    to_unit,
):
    original_value = 123.456

    converted = convert_temperature_difference(
        original_value,
        from_unit,
        to_unit,
    )

    restored = convert_temperature_difference(
        converted,
        to_unit,
        from_unit,
    )

    assert restored == pytest.approx(
        original_value,
        rel=1e-12,
        abs=1e-12,
    )
