"""Lumped-capacitance heat-transfer simulation model."""

from thermoforge.simulation.base import SimulationModel
from thermoforge.simulation.heat_transfer import (
    simulate_lumped_heat_transfer,
)
from thermoforge.simulation.result import SimulationResult


class HeatTransferModel(SimulationModel):
    """Adapt the existing heat-transfer engine to SimulationModel."""

    @property
    def model_id(self) -> str:
        return "lumped_heat_transfer"

    @property
    def model_name(self) -> str:
        return "Lumped-Capacitance Heat Transfer"

    def run(self, **parameters: float) -> SimulationResult:
        """Execute heat-transfer simulation and standardize its output."""

        result = simulate_lumped_heat_transfer(**parameters)

        return SimulationResult(
            simulation_id=self.model_id,
            model_name=self.model_name,
            outputs={
                "time": tuple(result.time_s),
                "temperature": tuple(result.temperature_c),
            },
            units={
                "time": "s",
                "temperature": "°C",
            },
            metadata={
                "method": "Analytical Lumped-Capacitance Model",
                "assumption": "Uniform object temperature",
                "time_constant_s": str(result.time_constant_s),
                "initial_temperature_c": str(
                    result.initial_temperature_c
                ),
                "ambient_temperature_c": str(
                    result.ambient_temperature_c
                ),
                "duration_s": str(result.duration_s),
            },
        )