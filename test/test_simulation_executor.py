import pytest

from thermoforge.equipment import BlastFurnace, EquipmentRegistry
from thermoforge.simulation import (
    EquipmentSimulationRegistry,
    HeatTransferModel,
    SimulationExecutor,
    SimulationRegistry,
    SimulationResult,
    ThermalProfileModel,
)


@pytest.fixture
def configured_executor():
    equipment_registry = EquipmentRegistry()
    simulation_registry = SimulationRegistry()

    furnace = BlastFurnace()
    heat_transfer = HeatTransferModel()
    thermal_profile = ThermalProfileModel()

    equipment_registry.register(furnace)
    simulation_registry.register(heat_transfer)
    simulation_registry.register(thermal_profile)

    mapping = EquipmentSimulationRegistry(
        equipment_registry,
        simulation_registry,
    )

    mapping.assign(
        furnace.metadata.id,
        heat_transfer.model_id,
    )

    mapping.assign(
        furnace.metadata.id,
        thermal_profile.model_id,
    )

    executor = SimulationExecutor(mapping)

    return executor, furnace


def test_executor_runs_assigned_heat_transfer_model(
    configured_executor,
):
    executor, furnace = configured_executor

    result = executor.execute(
        equipment_id=furnace.metadata.id,
        model_id="lumped_heat_transfer",
        parameters={
            "initial_temperature_c": 100.0,
            "ambient_temperature_c": 25.0,
            "mass_kg": 5.0,
            "specific_heat_j_per_kg_k": 500.0,
            "heat_transfer_coefficient_w_per_m2_k": 10.0,
            "surface_area_m2": 1.0,
            "duration_s": 600.0,
            "time_step_s": 10.0,
        },
    )

    assert isinstance(result, SimulationResult)
    assert result.simulation_id == "lumped_heat_transfer"
    assert "temperature" in result.outputs


def test_executor_runs_assigned_thermal_profile_model(
    configured_executor,
):
    executor, furnace = configured_executor

    result = executor.execute(
        equipment_id=furnace.metadata.id,
        model_id="thermal_profile",
    )

    assert isinstance(result, SimulationResult)
    assert result.simulation_id == "thermal_profile"
    assert "temperature" in result.outputs


def test_executor_rejects_unassigned_model(
    configured_executor,
):
    executor, _ = configured_executor

    with pytest.raises(ValueError, match="not assigned"):
        executor.execute(
            equipment_id="blast_furnace",
            model_id="unknown_model",
        )


def test_executor_rejects_unknown_equipment(
    configured_executor,
):
    executor, _ = configured_executor

    with pytest.raises(KeyError):
        executor.execute(
            equipment_id="unknown_equipment",
            model_id="lumped_heat_transfer",
        )


def test_executor_rejects_invalid_parameters_type(
    configured_executor,
):
    executor, _ = configured_executor

    with pytest.raises(TypeError, match="mapping"):
        executor.execute(
            equipment_id="blast_furnace",
            model_id="lumped_heat_transfer",
            parameters="invalid",
        )


def test_executor_rejects_invalid_registry():
    with pytest.raises(TypeError):
        SimulationExecutor("invalid_registry")