from thermoforge.equipment import BlastFurnace, EquipmentRegistry
from thermoforge.simulation import (
    EquipmentSimulationRegistry,
    HeatTransferModel,
    SimulationRegistry,
    SimulationResult,
)


def test_blast_furnace_heat_transfer_integration():
    # Arrange: create registries
    equipment_registry = EquipmentRegistry()
    simulation_registry = SimulationRegistry()

    # Arrange: create equipment and simulation model
    furnace = BlastFurnace()
    heat_transfer = HeatTransferModel()

    # Register both objects
    equipment_registry.register(furnace)
    simulation_registry.register(heat_transfer)

    # Connect equipment with simulation model
    mapping = EquipmentSimulationRegistry(
        equipment_registry,
        simulation_registry,
    )

    mapping.assign(
        furnace.metadata.id,
        heat_transfer.model_id,
    )

    # Act: retrieve the assigned simulation model
    available_models = mapping.get_models(
        furnace.metadata.id
    )

    assert available_models == (heat_transfer,)

    # Act: execute simulation
    result = available_models[0].run(
        initial_temperature_c=100.0,
        ambient_temperature_c=25.0,
        mass_kg=5.0,
        specific_heat_j_per_kg_k=500.0,
        heat_transfer_coefficient_w_per_m2_k=10.0,
        surface_area_m2=1.0,
        duration_s=600.0,
        time_step_s=10.0,
    )

    # Assert: validate standardized result
    assert isinstance(result, SimulationResult)
    assert result.simulation_id == "lumped_heat_transfer"
    assert result.model_name == (
        "Lumped-Capacitance Heat Transfer"
    )

    assert "time" in result.outputs
    assert "temperature" in result.outputs

    assert result.units["time"] == "s"
    assert result.units["temperature"] == "°C"

    assert len(result.outputs["time"]) > 0
    assert len(result.outputs["time"]) == len(
        result.outputs["temperature"]
    )