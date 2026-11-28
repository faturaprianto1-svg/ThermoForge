import pytest

from thermoforge.simulation.thermal_profile import generate_thermal_profile


def test_default_thermal_cycle_durations():
    profile = generate_thermal_profile()

    assert profile.heating_duration_min == pytest.approx(77.5)
    assert profile.holding_duration_min == pytest.approx(30.0)
    assert profile.cooling_duration_min == pytest.approx(155.0)
    assert profile.total_duration_min == pytest.approx(262.5)


def test_default_thermal_cycle_endpoints():
    profile = generate_thermal_profile()

    assert profile.time_min[0] == pytest.approx(0.0)
    assert profile.temperature_c[0] == pytest.approx(25.0)
    assert profile.temperature_c[-1] == pytest.approx(25.0)
    assert max(profile.temperature_c) == pytest.approx(800.0)


def test_profile_arrays_have_equal_lengths():
    profile = generate_thermal_profile()

    assert len(profile.time_min) == len(profile.temperature_c)
    assert len(profile.time_min) == len(profile.phase)
    assert len(profile.time_min) > 1


def test_time_is_strictly_increasing():
    profile = generate_thermal_profile()

    assert all(
        later > earlier
        for earlier, later in zip(profile.time_min, profile.time_min[1:])
    )


def test_zero_holding_time():
    profile = generate_thermal_profile(holding_time_min=0)

    assert profile.holding_duration_min == 0
    assert profile.total_duration_min == pytest.approx(232.5)
    assert "Holding" not in profile.phase


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("initial_temperature_c", -1),
        ("target_temperature_c", -1),
        ("target_temperature_c", 20),
        ("heating_rate_c_per_min", 0),
        ("heating_rate_c_per_min", -1),
        ("cooling_rate_c_per_min", 0),
        ("cooling_rate_c_per_min", -1),
        ("holding_time_min", -1),
        ("time_step_min", 0),
        ("time_step_min", -1),
    ],
)
def test_invalid_parameters_are_rejected(parameter, value):
    with pytest.raises(ValueError):
        generate_thermal_profile(**{parameter: value})


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("initial_temperature_c", float("nan")),
        ("target_temperature_c", float("inf")),
        ("heating_rate_c_per_min", float("nan")),
        ("holding_time_min", float("inf")),
        ("cooling_rate_c_per_min", float("-inf")),
        ("time_step_min", float("nan")),
    ],
)
def test_non_finite_parameters_are_rejected(parameter, value):
    with pytest.raises(ValueError):
        generate_thermal_profile(**{parameter: value})


def test_excessive_planned_steps_rejected():
    with pytest.raises(ValueError, match="too many time steps"):
        generate_thermal_profile(
            initial_temperature_c=0.0,
            target_temperature_c=2000.0,
            heating_rate_c_per_min=0.01,
            holding_time_min=1000.0,
            cooling_rate_c_per_min=0.01,
            time_step_min=0.1,
        )
