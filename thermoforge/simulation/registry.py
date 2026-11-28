"""Registry for discovering simulation models."""

from thermoforge.simulation.base import SimulationModel


class SimulationRegistry:
    """Store and retrieve simulation models by unique IDs."""

    def __init__(self) -> None:
        self._models: dict[str, SimulationModel] = {}

    def register(self, model: SimulationModel) -> None:
        """Register a simulation model."""

        if not isinstance(model, SimulationModel):
            raise TypeError(
                "Only SimulationModel instances can be registered."
            )

        model_id = model.model_id

        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("Simulation model ID must be non-empty.")

        if model_id in self._models:
            raise ValueError(
                f"Simulation model {model_id!r} is already registered."
            )

        self._models[model_id] = model

    def get(self, model_id: str) -> SimulationModel:
        """Retrieve a simulation model by ID."""

        if model_id not in self._models:
            raise KeyError(
                f"Simulation model {model_id!r} is not registered."
            )

        return self._models[model_id]

    def list_all(self) -> tuple[SimulationModel, ...]:
        """Return all registered simulation models."""

        return tuple(self._models.values())

    def __len__(self) -> int:
        return len(self._models)