"""Idealized thermal-cycle profile for ThermoForge Simulation Lab."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ThermalProfile:
    """Temperature-time data for a programmed thermal cycle."""

    time_min: list[float]
    temperature_c: list[float]
    phase: list[str]
    heating_duration_min: float
    holding_duration_min: float
    cooling_duration_min: float

    @property
    def total_duration_min(self) -> float:
        return (
            self.heating_duration_min
            + self.holding_duration_min
            + self.cooling_duration_min
        )


def generate_thermal_profile(
    initial_temperature_c: float = 25.0,
    target_temperature_c: float = 800.0,
    heating_rate_c_per_min: float = 10.0,
    holding_time_min: float = 30.0,
    cooling_rate_c_per_min: float = 5.0,
    time_step_min: float = 1.0,
) -> ThermalProfile:
    """Generate an idealized heating, holding, and cooling cycle."""

    values = {
        "initial_temperature_c": initial_temperature_c,
        "target_temperature_c": target_temperature_c,
        "heating_rate_c_per_min": heating_rate_c_per_min,
        "holding_time_min": holding_time_min,
        "cooling_rate_c_per_min": cooling_rate_c_per_min,
        "time_step_min": time_step_min,
    }

    for name, value in values.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a finite number.")
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number.")

    if initial_temperature_c < 0:
        raise ValueError("Initial temperature cannot be below 0 °C.")
    if target_temperature_c < initial_temperature_c:
        raise ValueError("Target temperature must be >= initial temperature.")
    if heating_rate_c_per_min <= 0:
        raise ValueError("Heating rate must be positive.")
    if cooling_rate_c_per_min <= 0:
        raise ValueError("Cooling rate must be positive.")
    if holding_time_min < 0:
        raise ValueError("Holding time cannot be negative.")
    if time_step_min <= 0:
        raise ValueError("Time step must be positive.")

    delta_t = target_temperature_c - initial_temperature_c
    heating_duration = delta_t / heating_rate_c_per_min
    holding_duration = float(holding_time_min)
    cooling_duration = delta_t / cooling_rate_c_per_min

    times = [0.0]
    temperatures = [float(initial_temperature_c)]
    phases = ["Heating"]

    def append_segment(
        start_time: float,
        duration: float,
        start_temp: float,
        end_temp: float,
        phase_name: str,
    ) -> None:
        if duration <= 0:
            return

        steps = max(1, math.ceil(duration / time_step_min))

        for index in range(1, steps + 1):
            fraction = index / steps
            times.append(start_time + duration * fraction)
            temperatures.append(
                start_temp + (end_temp - start_temp) * fraction
            )
            phases.append(phase_name)

    append_segment(
        0.0,
        heating_duration,
        initial_temperature_c,
        target_temperature_c,
        "Heating",
    )

    append_segment(
        heating_duration,
        holding_duration,
        target_temperature_c,
        target_temperature_c,
        "Holding",
    )

    append_segment(
        heating_duration + holding_duration,
        cooling_duration,
        target_temperature_c,
        initial_temperature_c,
        "Cooling",
    )

    if delta_t == 0 and holding_duration == 0:
        phases = ["Complete"]

    return ThermalProfile(
        time_min=times,
        temperature_c=temperatures,
        phase=phases,
        heating_duration_min=heating_duration,
        holding_duration_min=holding_duration,
        cooling_duration_min=cooling_duration,
    )

