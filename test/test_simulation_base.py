import pytest

from thermoforge.simulation.base import SimulationModel
from thermoforge.simulation.result import SimulationResult


class MockSimulationModel(SimulationModel):

    @property
    def model_id(self) -> str:
        return "mock_model"

    @property
    def model_name(self) -> str:
        return "Mock Simulation Model"

    def run(self, **parameters: float) -> SimulationResult:
        return SimulationResult(
            simulation_id="mock_simulation_001",
            model_name=self.model_name,
            outputs={
                "temperature": (25.0, 50.0, 75.0),
            },
            units={
                "temperature": "°C",
            },
            metadata={
                "method": "Mock",
            },
        )


def test_simulation_model_is_abstract():
    with pytest.raises(TypeError):
        SimulationModel()


def test_concrete_model_implements_required_properties():
    model = MockSimulationModel()

    assert model.model_id == "mock_model"
    assert model.model_name == "Mock Simulation Model"


def test_concrete_model_returns_simulation_result():
    model = MockSimulationModel()

    result = model.run()

    assert isinstance(result, SimulationResult)
    assert result.outputs["temperature"] == (25.0, 50.0, 75.0)


def test_concrete_model_accepts_parameters():
    model = MockSimulationModel()

    result = model.run(initial_temperature=25.0)

    assert isinstance(result, SimulationResult)