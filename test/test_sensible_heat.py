import math

import pytest

from thermoforge.calculators.sensible_heat import (
    SensibleHeatError,
    calculate_sensible_heat,
)


def test_calculate_sensible_heat_for_heating():
    result = calculate_sensible_heat(
        mass_kg=2.0,
        specific_heat_j_kg_k=500.0,
        initial_temperature_k=300.0,
        final_temperature_k=800.0,
    )

    assert result == pytest.approx(500_000.0)


def test_calculate_sensible_heat_for_cooling():
    result = calculate_sensible_heat(
        mass_kg=2.0,
        specific_heat_j_kg_k=500.0,
        initial_temperature_k=800.0,
        final_temperature_k=300.0,
    )

    assert result == pytest.approx(-500_000.0)


def test_zero_temperature_change_produces_zero_enthalpy_change():
    result = calculate_sensible_heat(
        mass_kg=2.0,
        specific_heat_j_kg_k=500.0,
        initial_temperature_k=500.0,
        final_temperature_k=500.0,
    )

    assert result == 0.0


@pytest.mark.parametrize(
    "mass_kg, specific_heat, initial_temp, final_temp",
    [
        (0.0, 500.0, 300.0, 800.0),
        (-1.0, 500.0, 300.0, 800.0),
        (2.0, 0.0, 300.0, 800.0),
        (2.0, -500.0, 300.0, 800.0),
        (2.0, 500.0, 0.0, 800.0),
        (2.0, 500.0, 300.0, 0.0),
    ],
)
def test_non_positive_inputs_are_rejected(
    mass_kg,
    specific_heat,
    initial_temp,
    final_temp,
):
    with pytest.raises(SensibleHeatError):
        calculate_sensible_heat(
            mass_kg=mass_kg,
            specific_heat_j_kg_k=specific_heat,
            initial_temperature_k=initial_temp,
            final_temperature_k=final_temp,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_non_finite_inputs_are_rejected(invalid_value):
    with pytest.raises(SensibleHeatError):
        calculate_sensible_heat(
            mass_kg=2.0,
            specific_heat_j_kg_k=500.0,
            initial_temperature_k=300.0,
            final_temperature_k=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [True, "300", None, [300]],
)
def test_invalid_input_types_are_rejected(invalid_value):
    with pytest.raises(TypeError):
        calculate_sensible_heat(
            mass_kg=2.0,
            specific_heat_j_kg_k=500.0,
            initial_temperature_k=300.0,
            final_temperature_k=invalid_value,
        )


def test_result_must_be_finite():
    with pytest.raises(SensibleHeatError):
        calculate_sensible_heat(
            mass_kg=1e308,
            specific_heat_j_kg_k=1e308,
            initial_temperature_k=1.0,
            final_temperature_k=2.0,
        )

def test_extremely_large_integer_result_is_rejected():
    with pytest.raises(SensibleHeatError):
        calculate_sensible_heat(
            mass_kg=10**200,
            specific_heat_j_kg_k=10**200,
            initial_temperature_k=1,
            final_temperature_k=2,
        )


def test_intermediate_overflow_with_finite_final_result():
    result = calculate_sensible_heat(
        mass_kg=1e200,
        specific_heat_j_kg_k=1e200,
        initial_temperature_k=1e-200,
        final_temperature_k=2e-200,
    )

    assert math.isfinite(result)
    assert result == pytest.approx(1e200, rel=1e-12, abs=0)


def test_intermediate_underflow_with_finite_final_result():
    result = calculate_sensible_heat(
        mass_kg=1e-200,
        specific_heat_j_kg_k=1e-200,
        initial_temperature_k=1.0,
        final_temperature_k=1e200,
    )

    assert math.isfinite(result)
    assert result == pytest.approx(1e-200, rel=1e-12, abs=0)


def test_zero_temperature_difference_remains_zero():
    result = calculate_sensible_heat(
        mass_kg=1e200,
        specific_heat_j_kg_k=1e200,
        initial_temperature_k=500.0,
        final_temperature_k=500.0,
    )

    assert result == 0.0


def test_log_fallback_preserves_negative_sign():
    result = calculate_sensible_heat(
        mass_kg=1e200,
        specific_heat_j_kg_k=1e200,
        initial_temperature_k=2e-200,
        final_temperature_k=1e-200,
    )

    assert result == pytest.approx(-1e200, rel=1e-12, abs=0)


def test_final_overflow_is_rejected():
    with pytest.raises(SensibleHeatError):
        calculate_sensible_heat(
            mass_kg=1e308,
            specific_heat_j_kg_k=1e308,
            initial_temperature_k=1.0,
            final_temperature_k=2.0,
        )


def test_final_underflow_to_zero_is_rejected():
    with pytest.raises(SensibleHeatError):
        calculate_sensible_heat(
            mass_kg=1e-200,
            specific_heat_j_kg_k=1e-200,
            initial_temperature_k=1.0,
            final_temperature_k=2.0,
        )
