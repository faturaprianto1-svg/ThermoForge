import pytest

from thermoforge.calculators.ideal_gas import (
    GAS_CONSTANT,
    IdealGasError,
    calculate_amount,
    calculate_pressure,
    calculate_temperature,
    calculate_volume,
)


def test_calculate_pressure():
    pressure = calculate_pressure(
        amount_mol=1.0,
        temperature_k=273.15,
        volume_m3=0.022414,
    )

    assert pressure == pytest.approx(101325, rel=0.002)


def test_calculate_volume():
    volume = calculate_volume(
        amount_mol=1.0,
        temperature_k=273.15,
        pressure_pa=101325,
    )

    assert volume == pytest.approx(0.022414, rel=0.002)


def test_calculate_temperature():
    temperature = calculate_temperature(
        pressure_pa=101325,
        volume_m3=0.022414,
        amount_mol=1.0,
    )

    assert temperature == pytest.approx(273.15, rel=0.002)


def test_calculate_amount():
    amount = calculate_amount(
        pressure_pa=101325,
        volume_m3=0.022414,
        temperature_k=273.15,
    )

    assert amount == pytest.approx(1.0, rel=0.002)


def test_zero_volume_is_rejected():
    with pytest.raises(IdealGasError):
        calculate_pressure(
            amount_mol=1.0,
            temperature_k=300,
            volume_m3=0,
        )


def test_negative_pressure_is_rejected():
    with pytest.raises(IdealGasError):
        calculate_volume(
            amount_mol=1.0,
            temperature_k=300,
            pressure_pa=-100,
        )


def test_zero_temperature_is_rejected():
    with pytest.raises(IdealGasError):
        calculate_pressure(
            amount_mol=1.0,
            temperature_k=0,
            volume_m3=0.01,
        )


def test_boolean_input_is_rejected():
    with pytest.raises(TypeError):
        calculate_pressure(
            amount_mol=True,
            temperature_k=300,
            volume_m3=0.01,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_non_finite_temperature_is_rejected(invalid_value):
    with pytest.raises(IdealGasError):
        calculate_pressure(
            amount_mol=1.0,
            temperature_k=invalid_value,
            volume_m3=0.01,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_non_finite_pressure_is_rejected(invalid_value):
    with pytest.raises(IdealGasError):
        calculate_volume(
            amount_mol=1.0,
            temperature_k=300,
            pressure_pa=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value",
    ["300", None, [300]],
)
def test_invalid_temperature_type_is_rejected(invalid_value):
    with pytest.raises(TypeError):
        calculate_pressure(
            amount_mol=1.0,
            temperature_k=invalid_value,
            volume_m3=0.01,
        )


def test_pressure_result_must_be_finite():
    with pytest.raises(IdealGasError):
        calculate_pressure(
            amount_mol=1e308,
            temperature_k=1e308,
            volume_m3=1.0,
        )


def test_volume_result_must_be_finite():
    with pytest.raises(IdealGasError):
        calculate_volume(
            amount_mol=1e308,
            temperature_k=1e308,
            pressure_pa=1.0,
        )


def test_temperature_result_must_be_finite():
    with pytest.raises(IdealGasError):
        calculate_temperature(
            pressure_pa=1e308,
            volume_m3=1e308,
            amount_mol=1.0,
        )


def test_amount_result_must_be_finite():
    with pytest.raises(IdealGasError):
        calculate_amount(
            pressure_pa=1e308,
            volume_m3=1e308,
            temperature_k=1.0,
        )

def test_extremely_large_integer_input_is_rejected():
    with pytest.raises(IdealGasError):
        calculate_pressure(
            amount_mol=10**400,
            temperature_k=300,
            volume_m3=0.01,
        )


def test_integer_inputs_are_supported_and_return_float():
    results = [
        calculate_pressure(
            amount_mol=1,
            temperature_k=300,
            volume_m3=1,
        ),
        calculate_volume(
            amount_mol=1,
            temperature_k=300,
            pressure_pa=101325,
        ),
        calculate_temperature(
            pressure_pa=101325,
            volume_m3=1,
            amount_mol=1,
        ),
        calculate_amount(
            pressure_pa=101325,
            volume_m3=1,
            temperature_k=300,
        ),
    ]

    assert all(isinstance(result, float) for result in results)
