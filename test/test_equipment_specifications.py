import pytest

from thermoforge.equipment import (
    Equipment,
    EquipmentSpecification,
)


def test_valid_equipment_specification():
    specification = EquipmentSpecification(
        key="working_volume",
        value=2500,
        unit="m³",
        description="Internal working volume.",
    )

    assert specification.key == "working_volume"
    assert specification.value == 2500
    assert specification.unit == "m³"


def test_specification_is_immutable():
    specification = EquipmentSpecification(
        key="operating_pressure",
        value=2.5,
        unit="bar",
        description="Operating pressure.",
    )

    with pytest.raises(AttributeError):
        specification.value = 3.0


@pytest.mark.parametrize(
    "key",
    ["", " ", "Working Volume", "Working-Volume"],
)
def test_rejects_invalid_specification_key(key):
    with pytest.raises(ValueError):
        EquipmentSpecification(
            key=key,
            value=2500,
            unit="m³",
            description="Working volume.",
        )


@pytest.mark.parametrize("value", [True, False, "2500", None])
def test_rejects_non_numeric_values(value):
    with pytest.raises(TypeError):
        EquipmentSpecification(
            key="working_volume",
            value=value,
            unit="m³",
            description="Working volume.",
        )


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_rejects_non_finite_values(value):
    with pytest.raises(ValueError):
        EquipmentSpecification(
            key="working_volume",
            value=value,
            unit="m³",
            description="Working volume.",
        )


def test_rejects_empty_unit():
    with pytest.raises(ValueError):
        EquipmentSpecification(
            key="working_volume",
            value=2500,
            unit="",
            description="Working volume.",
        )


def test_rejects_non_string_description():
    with pytest.raises(TypeError):
        EquipmentSpecification(
            key="working_volume",
            value=2500,
            unit="m³",
            description=None,
        )


class EquipmentWithoutSpecifications(Equipment):
    @property
    def metadata(self):
        from thermoforge.equipment import EquipmentMetadata

        return EquipmentMetadata(
            id="test_equipment",
            name="Test Equipment",
            category="Testing",
            description="Equipment used for testing.",
        )


def test_equipment_without_specifications_returns_empty_tuple():
    equipment = EquipmentWithoutSpecifications()

    assert equipment.specifications == ()