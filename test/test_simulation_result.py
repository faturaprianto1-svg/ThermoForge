import pytest

from thermoforge.simulation.result import SimulationResult


def test_valid_simulation_result():
    result = SimulationResult(
        simulation_id="heat_transfer_001",
        model_name="Lumped Capacitance",
        outputs={
            "time": (0.0, 1.0, 2.0),
            "temperature": (25.0, 30.0, 35.0),
        },
        units={
            "time": "s",
            "temperature": "°C",
        },
        metadata={
            "method": "Analytical",
        },
    )

    assert result.simulation_id == "heat_transfer_001"
    assert result.outputs["temperature"] == (25.0, 30.0, 35.0)


def test_simulation_result_is_immutable():
    result = SimulationResult(
        simulation_id="test_001",
        model_name="Test Model",
        outputs={"temperature": (25.0, 30.0)},
        units={"temperature": "°C"},
        metadata={},
    )

    with pytest.raises(AttributeError):
        result.model_name = "Changed Model"


def test_rejects_empty_outputs():
    with pytest.raises(ValueError):
        SimulationResult(
            simulation_id="test_001",
            model_name="Test Model",
            outputs={},
            units={},
            metadata={},
        )


def test_rejects_missing_output_unit():
    with pytest.raises(ValueError):
        SimulationResult(
            simulation_id="test_001",
            model_name="Test Model",
            outputs={"temperature": (25.0, 30.0)},
            units={},
            metadata={},
        )


def test_rejects_non_tuple_output():
    with pytest.raises(ValueError):
        SimulationResult(
            simulation_id="test_001",
            model_name="Test Model",
            outputs={"temperature": [25.0, 30.0]},
            units={"temperature": "°C"},
            metadata={},
        )


@pytest.mark.parametrize(
    "values",
    [
        (float("nan"),),
        (float("inf"),),
        (float("-inf"),),
        (True,),
    ],
)
def test_rejects_invalid_numerical_output(values):
    with pytest.raises(ValueError):
        SimulationResult(
            simulation_id="test_001",
            model_name="Test Model",
            outputs={"temperature": values},
            units={"temperature": "°C"},
            metadata={},
        )