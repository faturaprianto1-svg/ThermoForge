"""Thermal profile simulation model."""

from thermoforge.simulation.base import SimulationModel
from thermoforge.simulation.result import SimulationResult
from thermoforge.simulation.thermal_profile import (
    generate_thermal_profile,
)


class ThermalProfileModel(SimulationModel):
    """Adapt the thermal profile engine to SimulationModel."""

    @property
    def model_id(self) -> str:
        return "thermal_profile"

    @property
    def model_name(self) -> str:
        return "Heating-Holding-Cooling Thermal Profile"

    def run(self, **parameters: float) -> SimulationResult:
        """Generate a thermal profile and standardize its output."""

        result = generate_thermal_profile(**parameters)

        return SimulationResult(
            simulation_id=self.model_id,
            model_name=self.model_name,
            outputs={
                "time": tuple(result.time_min),
                "temperature": tuple(result.temperature_c),
            },
            units={
                "time": "min",
                "temperature": "°C",
            },
            metadata={
                "method": "Idealized Thermal Cycle",
                "assumption": (
                    "The sample follows the programmed temperature instantly."
                ),
                "heating_duration_min": str(
                    result.heating_duration_min
                ),
                "holding_duration_min": str(
                    result.holding_duration_min
                ),
                "cooling_duration_min": str(
                    result.cooling_duration_min
                ),
                "total_duration_min": str(
                    result.total_duration_min
                ),
                "phases": ", ".join(dict.fromkeys(result.phase)),
            },
        )