import math

import pytest

from thermoforge.simulation.heat_transfer import (
    simulate_lumped_heat_transfer,
)


def test_default_time_constant():
    result = simulate_lumped_heat_transfer()

    assert result.time_constant_s == pytest.approx(200.0)


def test_initial_temperature():
    result = simulate_lumped_heat_transfer()

    assert result.temperature_c[0] == pytest.approx(25.0)


def test_heating_approaches_ambient_temperature():
    result = simulate_lumped_heat_transfer()

    assert result.temperature_c[-1] > result.temperature_c[0]
    assert result.temperature_c[-1] < 200.0


def test_cooling_approaches_ambient_temperature():
    result = simulate_lumped_heat_transfer(
        initial_temperature_c=800.0,
        ambient_temperature_c=25.0,
    )

    assert result.temperature_c[-1] < 800.0
    assert result.temperature_c[-1] > 25.0


def test_matches_analytical_solution():
    result = simulate_lumped_heat_transfer(
        duration_s=200.0,
        time_step_s=1.0,
    )

    expected = 200.0 + (25.0 - 200.0) * math.exp(-1.0)

    assert result.temperature_c[-1] == pytest.approx(expected)


def test_temperature_moves_monotonically_during_heating():
    result = simulate_lumped_heat_transfer()

    assert all(
        later >= earlier
        for earlier, later in zip(
            result.temperature_c,
            result.temperature_c[1:],
        )
    )


def test_zero_duration():
    result = simulate_lumped_heat_transfer(duration_s=0.0)

    assert result.time_s == [0.0]
    assert result.temperature_c == [25.0]


def test_duration_is_exact_endpoint():
    result = simulate_lumped_heat_transfer(
        duration_s=10.5,
        time_step_s=2.0,
    )

    assert result.time_s[-1] == pytest.approx(10.5)


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("mass_kg", 0),
        ("mass_kg", -1),
        ("specific_heat_j_per_kg_k", 0),
        ("heat_transfer_coefficient_w_per_m2_k", 0),
        ("surface_area_m2", -1),
        ("duration_s", -1),
        ("time_step_s", 0),
    ],
)
def test_invalid_parameters_are_rejected(parameter, value):
    with pytest.raises(ValueError):
        simulate_lumped_heat_transfer(**{parameter: value})


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("initial_temperature_c", float("nan")),
        ("ambient_temperature_c", float("inf")),
        ("mass_kg", float("nan")),
        ("duration_s", float("-inf")),
    ],
)
def test_non_finite_parameters_are_rejected(parameter, value):
    with pytest.raises(ValueError):
        simulate_lumped_heat_transfer(**{parameter: value})
