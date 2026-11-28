"""Base abstractions for industrial equipment in ThermoForge."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from thermoforge.equipment.specifications import EquipmentSpecification

@dataclass(frozen=True)
class EquipmentMetadata:
    """Immutable descriptive information about an equipment unit."""

    id: str
    name: str
    category: str
    description: str

    def __post_init__(self) -> None:
        """Validate equipment metadata."""

        for field_name in ("id", "name", "category", "description"):
            value = getattr(self, field_name)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Equipment metadata field {field_name!r} "
                    "must be a non-empty string."
                )

        if self.id != self.id.strip().lower().replace(" ", "_"):
            raise ValueError(
                "Equipment ID must be lowercase and use underscores "
                "instead of spaces."
            )


class Equipment(ABC):
    """Abstract contract for industrial equipment."""

    @property
    @abstractmethod
    def metadata(self) -> EquipmentMetadata:
        """Return the equipment metadata."""
        raise NotImplementedError

    @property
    def specifications(self) -> tuple[EquipmentSpecification, ...]:
        """Return the technical specifications of the equipment."""
        return ()