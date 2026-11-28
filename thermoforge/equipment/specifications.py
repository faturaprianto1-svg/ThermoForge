"""Technical specifications for industrial equipment."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class EquipmentSpecification:
    """Represent a numerical technical specification of equipment."""

    key: str
    value: int | float
    unit: str
    description: str

    def __post_init__(self) -> None:
        """Validate specification fields."""

        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("Specification key must be a non-empty string.")

        if self.key != self.key.strip().lower().replace(" ", "_"):
            raise ValueError(
                "Specification key must be lowercase and use "
                "underscores instead of spaces."
            )

        if (
            isinstance(self.value, bool)
            or not isinstance(self.value, (int, float))
        ):
            raise TypeError("Specification value must be numeric.")

        if not math.isfinite(self.value):
            raise ValueError("Specification value must be finite.")

        if not isinstance(self.unit, str) or not self.unit.strip():
            raise ValueError("Specification unit must be a non-empty string.")

        if not isinstance(self.description, str):
            raise TypeError("Specification description must be a string.")