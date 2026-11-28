import pytest

from thermoforge.equipment import EquipmentSpecification
from thermoforge.equipment.blast_furnace import BlastFurnace


def test_blast_furnace_metadata():
    furnace = BlastFurnace()

    assert furnace.metadata.id == "blast_furnace"
    assert furnace.metadata.name == "Blast Furnace"
    assert furnace.metadata.category == "Ironmaking Equipment"


def test_blast_furnace_inherits_equipment():
    from thermoforge.equipment import Equipment

    furnace = BlastFurnace()

    assert isinstance(furnace, Equipment)


def test_blast_furnace_without_specifications():
    furnace = BlastFurnace()

    assert furnace.specifications == ()


def test_blast_furnace_accepts_specifications():
    specifications = (
        EquipmentSpecification(
            key="working_volume",
            value=2500,
            unit="m³",
            description="Illustrative internal working volume.",
        ),
    )

    furnace = BlastFurnace(specifications=specifications)

    assert furnace.specifications == specifications


def test_blast_furnace_rejects_non_tuple_specifications():
    with pytest.raises(TypeError):
        BlastFurnace(specifications=[])


def test_blast_furnace_rejects_invalid_specification_type():
    with pytest.raises(TypeError):
        BlastFurnace(specifications=("working_volume",))


def test_blast_furnace_rejects_duplicate_specification_keys():
    specification = EquipmentSpecification(
        key="working_volume",
        value=2500,
        unit="m³",
        description="Illustrative internal working volume.",
    )

    with pytest.raises(ValueError):
        BlastFurnace(
            specifications=(specification, specification)
        )