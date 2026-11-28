"""Base abstraction for ThermoForge simulation models."""

from abc import ABC, abstractmethod

from thermoforge.simulation.result import SimulationResult


class SimulationModel(ABC):
    """Abstract contract for all simulation models."""

    @property
    @abstractmethod
    def model_id(self) -> str:
        """Return the unique model identifier."""
        raise NotImplementedError

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the human-readable model name."""
        raise NotImplementedError

    @abstractmethod
    def run(self, **parameters: float) -> SimulationResult:
        """Execute the simulation and return standardized results."""
        raise NotImplementedError