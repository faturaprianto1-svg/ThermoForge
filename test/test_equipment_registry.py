import pytest

from thermoforge.equipment import (
    BlastFurnace,
    Equipment,
    EquipmentMetadata,
    EquipmentRegistry,
)


class MockBlastFurnace(Equipment):
    @property
    def metadata(self):
        return EquipmentMetadata(
            id="blast_furnace",
            name="Blast Furnace",
            category="Ironmaking",
            description="Industrial ironmaking furnace.",
        )


def test_equipment_metadata_creation():
    equipment = MockBlastFurnace()

    assert equipment.metadata.id == "blast_furnace"
    assert equipment.metadata.name == "Blast Furnace"


def test_equipment_metadata_is_immutable():
    metadata = MockBlastFurnace().metadata

    with pytest.raises(AttributeError):
        metadata.name = "Electric Arc Furnace"


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("id", ""),
        ("name", ""),
        ("category", ""),
        ("description", ""),
    ],
)
def test_equipment_metadata_rejects_empty_fields(field_name, value):
    values = {
        "id": "blast_furnace",
        "name": "Blast Furnace",
        "category": "Ironmaking",
        "description": "Industrial furnace.",
    }
    values[field_name] = value

    with pytest.raises(ValueError):
        EquipmentMetadata(**values)


def test_equipment_metadata_rejects_invalid_id():
    with pytest.raises(ValueError):
        EquipmentMetadata(
            id="Blast Furnace",
            name="Blast Furnace",
            category="Ironmaking",
            description="Industrial furnace.",
        )


def test_registry_registers_equipment():
    registry = EquipmentRegistry()
    furnace = MockBlastFurnace()

    registry.register(furnace)

    assert len(registry) == 1
    assert registry.get("blast_furnace") is furnace


def test_registry_rejects_duplicate_equipment():
    registry = EquipmentRegistry()

    registry.register(MockBlastFurnace())

    with pytest.raises(ValueError, match="already registered"):
        registry.register(MockBlastFurnace())


def test_registry_rejects_non_equipment_objects():
    registry = EquipmentRegistry()

    with pytest.raises(TypeError):
        registry.register("blast_furnace")


def test_registry_rejects_unknown_equipment():
    registry = EquipmentRegistry()

    with pytest.raises(KeyError, match="not registered"):
        registry.get("blast_furnace")


def test_registry_lists_all_equipment():
    registry = EquipmentRegistry()
    furnace = MockBlastFurnace()

    registry.register(furnace)

    assert registry.list_all() == (furnace,)


def test_registry_returns_empty_tuple_when_empty():
    registry = EquipmentRegistry()

    assert registry.list_all() == ()


    from thermoforge.equipment import BlastFurnace


def test_registry_registers_blast_furnace():
    registry = EquipmentRegistry()
    furnace = BlastFurnace()

    registry.register(furnace)

    assert len(registry) == 1
    assert registry.get("blast_furnace") is furnace


def test_registry_lists_blast_furnace():
    registry = EquipmentRegistry()
    furnace = BlastFurnace()

    registry.register(furnace)

    equipment_list = registry.list_all()

    assert len(equipment_list) == 1
    assert equipment_list[0] is furnace


def test_registry_rejects_duplicate_blast_furnace():
    registry = EquipmentRegistry()

    registry.register(BlastFurnace())

    with pytest.raises(ValueError):
        registry.register(BlastFurnace())