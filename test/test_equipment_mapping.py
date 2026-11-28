import pytest

from thermoforge.equipment import (
    BlastFurnace,
    EquipmentRegistry,
)
from thermoforge.simulation import (
    HeatTransferModel,
    SimulationRegistry,
    ThermalProfileModel,
)
from thermoforge.simulation.equipment_mapping import (
    EquipmentSimulationRegistry,
)


@pytest.fixture
def registries():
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

    return mapping, furnace, heat_transfer, thermal_profile


def test_mapping_assigns_model_to_equipment(registries):
    mapping, furnace, heat_transfer, _ = registries

    mapping.assign(
        furnace.metadata.id,
        heat_transfer.model_id,
    )

    assert mapping.get_models("blast_furnace") == (heat_transfer,)


def test_mapping_supports_multiple_models(registries):
    mapping, furnace, heat_transfer, thermal_profile = registries

    mapping.assign("blast_furnace", heat_transfer.model_id)
    mapping.assign("blast_furnace", thermal_profile.model_id)

    assert mapping.get_models("blast_furnace") == (
        heat_transfer,
        thermal_profile,
    )


def test_mapping_rejects_duplicate_assignment(registries):
    mapping, furnace, heat_transfer, _ = registries

    mapping.assign("blast_furnace", heat_transfer.model_id)

    with pytest.raises(ValueError, match="already assigned"):
        mapping.assign("blast_furnace", heat_transfer.model_id)


def test_mapping_rejects_unknown_equipment(registries):
    mapping, _, heat_transfer, _ = registries

    with pytest.raises(KeyError):
        mapping.assign("electric_arc_furnace", heat_transfer.model_id)


def test_mapping_rejects_unknown_model(registries):
    mapping, _, _, _ = registries

    with pytest.raises(KeyError):
        mapping.assign("blast_furnace", "unknown_model")


def test_mapping_returns_empty_tuple(registries):
    mapping, _, _, _ = registries

    assert mapping.get_models("blast_furnace") == ()


def test_mapping_rejects_invalid_registries():
    with pytest.raises(TypeError):
        EquipmentSimulationRegistry("equipment", "simulation")