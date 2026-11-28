"""Execution coordinator for ThermoForge simulations."""

from collections.abc import Mapping

from thermoforge.simulation.base import SimulationModel
from thermoforge.simulation.equipment_mapping import (
    EquipmentSimulationRegistry,
)
from thermoforge.simulation.result import SimulationResult


class SimulationExecutor:
    """Coordinate simulation execution for registered equipment."""

    def __init__(
        self,
        equipment_simulation_registry: EquipmentSimulationRegistry,
    ) -> None:
        if not isinstance(
            equipment_simulation_registry,
            EquipmentSimulationRegistry,
        ):
            raise TypeError(
                "equipment_simulation_registry must be an "
                "EquipmentSimulationRegistry instance."
            )

        self._equipment_simulation_registry = (
            equipment_simulation_registry
        )

    def execute(
        self,
        equipment_id: str,
        model_id: str,
        parameters: Mapping[str, float] | None = None,
    ) -> SimulationResult:
        """Execute an assigned simulation model for equipment."""

        if parameters is None:
            parameters = {}

        if not isinstance(parameters, Mapping):
            raise TypeError("Simulation parameters must be a mapping.")

        available_models = (
            self._equipment_simulation_registry.get_models(
                equipment_id
            )
        )

        selected_model: SimulationModel | None = None

        for model in available_models:
            if model.model_id == model_id:
                selected_model = model
                break

        if selected_model is None:
            raise ValueError(
                f"Simulation model {model_id!r} is not assigned "
                f"to equipment {equipment_id!r}."
            )

        result = selected_model.run(**dict(parameters))

        if not isinstance(result, SimulationResult):
            raise TypeError(
                "Simulation models must return a SimulationResult."
            )

        return result