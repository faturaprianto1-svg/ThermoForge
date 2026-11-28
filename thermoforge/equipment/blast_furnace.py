"""Blast furnace equipment implementation."""

from thermoforge.equipment.base import Equipment, EquipmentMetadata
from thermoforge.equipment.specifications import EquipmentSpecification


class BlastFurnace(Equipment):
    """Represent an industrial blast furnace."""

    def __init__(
        self,
        specifications: tuple[EquipmentSpecification, ...] = (),
    ) -> None:
        """Initialize a blast furnace with its technical specifications."""

        if not isinstance(specifications, tuple):
            raise TypeError("Specifications must be provided as a tuple.")

        if not all(
            isinstance(item, EquipmentSpecification)
            for item in specifications
        ):
            raise TypeError(
                "All specifications must be EquipmentSpecification instances."
            )

        specification_keys = [item.key for item in specifications]

        if len(specification_keys) != len(set(specification_keys)):
            raise ValueError("Specification keys must be unique.")

        self._specifications = specifications

    @property
    def metadata(self) -> EquipmentMetadata:
        """Return blast furnace metadata."""

        return EquipmentMetadata(
            id="blast_furnace",
            name="Blast Furnace",
            category="Ironmaking Equipment",
            description=(
                "An industrial furnace used to produce molten iron "
                "through the reduction of iron-bearing materials."
            ),
        )

    @property
    def specifications(self) -> tuple[EquipmentSpecification, ...]:
        """Return the technical specifications."""

        return self._specifications