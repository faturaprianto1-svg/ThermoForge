import pytest

from thermoforge.simulation.models.thermal_profile_model import (
    ThermalProfileModel,
)
from thermoforge.simulation.result import SimulationResult


def test_thermal_profile_model_identity():
    model = ThermalProfileModel()

    assert model.model_id == "thermal_profile"
    assert model.model_name == (
        "Heating-Holding-Cooling Thermal Profile"
    )


def test_thermal_profile_model_returns_standardized_result():
    model = ThermalProfileModel()

    result = model.run()

    assert isinstance(result, SimulationResult)
    assert result.simulation_id == "thermal_profile"
    assert "time" in result.outputs
    assert "temperature" in result.outputs


def test_thermal_profile_model_preserves_time_series():
    model = ThermalProfileModel()

    result = model.run(
        initial_temperature_c=25.0,
        target_temperature_c=100.0,
        heating_rate_c_per_min=10.0,
        holding_time_min=5.0,
        cooling_rate_c_per_min=5.0,
        time_step_min=1.0,
    )

    assert result.outputs["time"][0] == 0.0
    assert result.outputs["time"][-1] == 27.5
    assert len(result.outputs["time"]) == len(
        result.outputs["temperature"]
    )


def test_thermal_profile_model_preserves_phase_metadata():
    model = ThermalProfileModel()

    result = model.run()

    assert result.metadata["method"] == "Idealized Thermal Cycle"
    assert "Heating" in result.metadata["phases"]
    assert "Holding" in result.metadata["phases"]
    assert "Cooling" in result.metadata["phases"]


def test_thermal_profile_model_rejects_invalid_parameters():
    model = ThermalProfileModel()

    with pytest.raises(ValueError):
        model.run(heating_rate_c_per_min=0.0)