import pytest

from thermoforge.simulation.base import SimulationModel
from thermoforge.simulation.registry import SimulationRegistry
from thermoforge.simulation.result import SimulationResult


class MockSimulationModel(SimulationModel):

    @property
    def model_id(self) -> str:
        return "mock_model"

    @property
    def model_name(self) -> str:
        return "Mock Model"

    def run(self, **parameters: float) -> SimulationResult:
        return SimulationResult(
            simulation_id="mock_001",
            model_name=self.model_name,
            outputs={"temperature": (25.0, 50.0)},
            units={"temperature": "°C"},
            metadata={},
        )


def test_register_model():
    registry = SimulationRegistry()
    model = MockSimulationModel()

    registry.register(model)

    assert len(registry) == 1
    assert registry.get("mock_model") is model


def test_reject_duplicate_model():
    registry = SimulationRegistry()

    registry.register(MockSimulationModel())

    with pytest.raises(ValueError):
        registry.register(MockSimulationModel())


def test_reject_non_simulation_model():
    registry = SimulationRegistry()

    with pytest.raises(TypeError):
        registry.register("not a model")


def test_get_unknown_model():
    registry = SimulationRegistry()

    with pytest.raises(KeyError):
        registry.get("unknown_model")


def test_list_all_models():
    registry = SimulationRegistry()
    model = MockSimulationModel()

    registry.register(model)

    assert registry.list_all() == (model,)


def test_empty_registry():
    registry = SimulationRegistry()

    assert len(registry) == 0
    assert registry.list_all() == ()