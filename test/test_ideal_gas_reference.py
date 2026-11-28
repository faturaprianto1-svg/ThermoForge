import pytest

from thermoforge.calculators.ideal_gas import (
    calculate_amount,
    calculate_pressure,
    calculate_temperature,
    calculate_volume,
)


REFERENCE_CASES = [
    (
        calculate_pressure,
        {
            "amount_mol": 1.0,
            "temperature_k": 300.0,
            "volume_m3": 0.024,
        },
        103930.78272691550,
    ),
    (
        calculate_volume,
        {
            "amount_mol": 1.0,
            "temperature_k": 300.0,
            "pressure_pa": 100000.0,
        },
        0.02494338785445972,
    ),
    (
        calculate_temperature,
        {
            "pressure_pa": 200000.0,
            "volume_m3": 0.012,
            "amount_mol": 1.0,
        },
        288.6536521025425,
    ),
    (
        calculate_amount,
        {
            "pressure_pa": 150000.0,
            "volume_m3": 0.01,
            "temperature_k": 350.0,
        },
        0.5154529501831116,
    ),
    (
        calculate_volume,
        {
            "amount_mol": 1.0,
            "temperature_k": 273.15,
            "pressure_pa": 101325.0,
        },
        0.02241396954501414,
    ),
]


@pytest.mark.parametrize(
    "calculation, parameters, expected",
    REFERENCE_CASES,
)
def test_ideal_gas_against_numerical_reference_values(
    calculation,
    parameters,
    expected,
):
    result = calculation(**parameters)

    assert result == pytest.approx(
        expected,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "amount_mol, temperature_k, volume_m3",
    [
        (1.0, 300.0, 0.024),
        (2.5, 450.0, 0.05),
        (0.75, 800.0, 0.012),
        (10.0, 1200.0, 0.5),
    ],
)
def test_pressure_volume_inverse_consistency(
    amount_mol,
    temperature_k,
    volume_m3,
):
    pressure_pa = calculate_pressure(
        amount_mol,
        temperature_k,
        volume_m3,
    )

    restored_volume = calculate_volume(
        amount_mol,
        temperature_k,
        pressure_pa,
    )

    assert restored_volume == pytest.approx(
        volume_m3,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "pressure_pa, volume_m3, amount_mol",
    [
        (101325.0, 0.022414, 1.0),
        (200000.0, 0.012, 1.0),
        (150000.0, 0.01, 0.5),
        (500000.0, 0.025, 2.0),
    ],
)
def test_temperature_amount_inverse_consistency(
    pressure_pa,
    volume_m3,
    amount_mol,
):
    temperature_k = calculate_temperature(
        pressure_pa,
        volume_m3,
        amount_mol,
    )

    restored_amount = calculate_amount(
        pressure_pa,
        volume_m3,
        temperature_k,
    )

    assert restored_amount == pytest.approx(
        amount_mol,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "amount_mol, temperature_k, volume_m3",
    [
        (1.0, 300.0, 0.024),
        (2.5, 450.0, 0.05),
        (0.75, 800.0, 0.012),
        (10.0, 1200.0, 0.5),
    ],
)
def test_pressure_temperature_inverse_consistency(
    amount_mol,
    temperature_k,
    volume_m3,
):
    pressure_pa = calculate_pressure(
        amount_mol,
        temperature_k,
        volume_m3,
    )

    restored_temperature = calculate_temperature(
        pressure_pa,
        volume_m3,
        amount_mol,
    )

    assert restored_temperature == pytest.approx(
        temperature_k,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "pressure_pa, temperature_k, amount_mol",
    [
        (101325.0, 273.15, 1.0),
        (200000.0, 450.0, 1.0),
        (150000.0, 350.0, 0.5),
        (500000.0, 1200.0, 2.0),
    ],
)
def test_volume_amount_inverse_consistency(
    pressure_pa,
    temperature_k,
    amount_mol,
):
    volume_m3 = calculate_volume(
        amount_mol,
        temperature_k,
        pressure_pa,
    )

    restored_amount = calculate_amount(
        pressure_pa,
        volume_m3,
        temperature_k,
    )

    assert restored_amount == pytest.approx(
        amount_mol,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "calculation, parameters, expected",
    [
        (
            calculate_pressure,
            {
                "amount_mol": 1e308,
                "temperature_k": 1e-308,
                "volume_m3": 1e308,
            },
            8.314462618152908e-308,
        ),
        (
            calculate_volume,
            {
                "amount_mol": 1e308,
                "temperature_k": 1e-308,
                "pressure_pa": 1e308,
            },
            8.314462618152908e-308,
        ),
        (
            calculate_temperature,
            {
                "pressure_pa": 1e308,
                "volume_m3": 1e308,
                "amount_mol": 1e308,
            },
            1.202723550427274e307,
        ),
        (
            calculate_amount,
            {
                "pressure_pa": 1e308,
                "volume_m3": 1e308,
                "temperature_k": 1e308,
            },
            1.202723550427274e307,
        ),
    ],
)
def test_ideal_gas_log_fallback_handles_extreme_finite_inputs(
    calculation,
    parameters,
    expected,
):
    import math

    result = calculation(**parameters)

    assert math.isfinite(result)
    assert result > 0
    assert result == pytest.approx(expected, rel=1e-12, abs=0)
