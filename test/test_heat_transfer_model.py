import pytest

from thermoforge.simulation.models.heat_transfer_model import (
    HeatTransferModel,
)
from thermoforge.simulation.result import SimulationResult


def test_heat_transfer_model_identity():
    model = HeatTransferModel()

    assert model.model_id == "lumped_heat_transfer"
    assert model.model_name == "Lumped-Capacitance Heat Transfer"


def test_heat_transfer_model_returns_standardized_result():
    model = HeatTransferModel()

    result = model.run()

    assert isinstance(result, SimulationResult)
    assert result.simulation_id == "lumped_heat_transfer"
    assert "time" in result.outputs
    assert "temperature" in result.outputs


def test_heat_transfer_model_preserves_time_series():
    model = HeatTransferModel()

    result = model.run(
        initial_temperature_c=25.0,
        ambient_temperature_c=200.0,
        duration_s=10.0,
        time_step_s=1.0,
    )

    assert len(result.outputs["time"]) == 11
    assert len(result.outputs["temperature"]) == 11
    assert result.outputs["time"][0] == 0.0
    assert result.outputs["time"][-1] == 10.0


def test_heat_transfer_model_preserves_metadata():
    model = HeatTransferModel()

    result = model.run()

    assert result.metadata["method"] == (
        "Analytical Lumped-Capacitance Model"
    )
    assert "time_constant_s" in result.metadata


def test_heat_transfer_model_rejects_invalid_parameters():
    model = HeatTransferModel()

    with pytest.raises(ValueError):
        model.run(mass_kg=-1.0)