"""Registry for discovering industrial equipment."""

from thermoforge.equipment.base import Equipment


class EquipmentRegistry:
    """Store and retrieve equipment instances by their unique IDs."""

    def __init__(self) -> None:
        self._equipment: dict[str, Equipment] = {}

    def register(self, equipment: Equipment) -> None:
        """Register an equipment instance."""

        if not isinstance(equipment, Equipment):
            raise TypeError(
                "Only Equipment instances can be registered."
            )

        equipment_id = equipment.metadata.id

        if equipment_id in self._equipment:
            raise ValueError(
                f"Equipment {equipment_id!r} is already registered."
            )

        self._equipment[equipment_id] = equipment

    def get(self, equipment_id: str) -> Equipment:
        """Retrieve equipment by its unique ID."""

        if equipment_id not in self._equipment:
            raise KeyError(
                f"Equipment {equipment_id!r} is not registered."
            )

        return self._equipment[equipment_id]

    def list_all(self) -> tuple[Equipment, ...]:
        """Return all registered equipment."""

        return tuple(self._equipment.values())

    def __len__(self) -> int:
        return len(self._equipment)