"""Mapping between industrial equipment and simulation models."""

from thermoforge.equipment.registry import EquipmentRegistry
from thermoforge.simulation.registry import SimulationRegistry
from thermoforge.simulation.base import SimulationModel

class EquipmentSimulationRegistry:
    """Map registered equipment to available simulation models."""

    def __init__(
        self,
        equipment_registry: EquipmentRegistry,
        simulation_registry: SimulationRegistry,
    ) -> None:
        if not isinstance(equipment_registry, EquipmentRegistry):
            raise TypeError(
                "equipment_registry must be an EquipmentRegistry instance."
            )

        if not isinstance(simulation_registry, SimulationRegistry):
            raise TypeError(
                "simulation_registry must be a SimulationRegistry instance."
            )

        self._equipment_registry = equipment_registry
        self._simulation_registry = simulation_registry
        self._mappings: dict[str, list[str]] = {}

    def assign(
        self,
        equipment_id: str,
        model_id: str,
    ) -> None:
        """Assign a simulation model to registered equipment."""

        self._equipment_registry.get(equipment_id)
        self._simulation_registry.get(model_id)

        assigned_models = self._mappings.setdefault(equipment_id, [])

        if model_id in assigned_models:
            raise ValueError(
                f"Model {model_id!r} is already assigned "
                f"to equipment {equipment_id!r}."
            )

        assigned_models.append(model_id)

    def get_models(
    self,
    equipment_id: str,
) -> tuple[SimulationModel, ...]:
        """Return simulation models assigned to an equipment."""

        self._equipment_registry.get(equipment_id)

        model_ids = self._mappings.get(equipment_id, [])

        return tuple(
            self._simulation_registry.get(model_id)
            for model_id in model_ids
        )