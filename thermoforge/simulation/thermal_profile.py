"""Idealized thermal-cycle profile for the ThermoForge Simulation Lab."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ThermalProfile:
    """Temperature-time profile for a three-stage thermal cycle."""

    time_min: list[float]
    temperature_c: list[float]
    phase: list[str]
    heating_duration_min: float
    holding_duration_min: float
    cooling_duration_min: float

    @property
    def total_duration_min(self) -> float:
        """Return the total programmed cycle duration in minutes."""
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
    """Generate an idealized heating, holding, and cooling profile.

    Heating and cooling rates are assumed constant. The sample is assumed
    to follow the programmed temperature instantly.

    This model does not account for thermal lag, heat loss, phase changes,
    or temperature gradients inside the furnace.
    """

    inputs = {
        "initial_temperature_c": initial_temperature_c,
        "target_temperature_c": target_temperature_c,
        "heating_rate_c_per_min": heating_rate_c_per_min,
        "holding_time_min": holding_time_min,
        "cooling_rate_c_per_min": cooling_rate_c_per_min,
        "time_step_min": time_step_min,
    }

    for name, value in inputs.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a finite number.")
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number.")

    if initial_temperature_c < 0:
        raise ValueError("Initial temperature cannot be below 0 °C.")

    if target_temperature_c < initial_temperature_c:
        raise ValueError(
            "Target temperature must be greater than or equal to "
            "the initial temperature."
        )

    if heating_rate_c_per_min <= 0:
        raise ValueError("Heating rate must be greater than zero.")

    if cooling_rate_c_per_min <= 0:
        raise ValueError("Cooling rate must be greater than zero.")

    if holding_time_min < 0:
        raise ValueError("Holding time cannot be negative.")

    if time_step_min <= 0:
        raise ValueError("Time step must be greater than zero.")

    temperature_difference = target_temperature_c - initial_temperature_c

    heating_duration = temperature_difference / heating_rate_c_per_min
    holding_duration = float(holding_time_min)
    cooling_duration = temperature_difference / cooling_rate_c_per_min

    total_planned_steps = (
        math.ceil(heating_duration / time_step_min)
        + math.ceil(holding_duration / time_step_min)
        + math.ceil(cooling_duration / time_step_min)
    )
    if total_planned_steps > 1_000_000:
        raise ValueError(
            "Thermal cycle requires too many time steps. Increase time_step_min or ramp rates."
        )

    time_values: list[float] = []
    temperature_values: list[float] = []
    phases: list[str] = []

    def add_segment(
        start_time: float,
        end_time: float,
        start_temperature: float,
        end_temperature: float,
        phase_name: str,
    ) -> None:
        """Append regularly spaced points, including the segment endpoint."""

        duration = end_time - start_time
        number_of_steps = math.ceil(duration / time_step_min)

        if number_of_steps == 0:
            if not time_values:
                time_values.append(start_time)
                temperature_values.append(start_temperature)
                phases.append(phase_name)
            return

        for index in range(number_of_steps + 1):
            fraction = min(index * time_step_min / duration, 1.0)
            current_time = start_time + fraction * duration
            current_temperature = (
                start_temperature
                + fraction * (end_temperature - start_temperature)
            )

            # Avoid duplicate boundary points between adjacent segments.
            if time_values and math.isclose(
                current_time, time_values[-1], abs_tol=1e-9
            ):
                temperature_values[-1] = current_temperature
                phases[-1] = phase_name
                continue

            time_values.append(current_time)
            temperature_values.append(current_temperature)
            phases.append(phase_name)

    heating_end = heating_duration
    holding_end = heating_end + holding_duration
    cooling_end = holding_end + cooling_duration

    add_segment(
        0.0,
        heating_end,
        initial_temperature_c,
        target_temperature_c,
        "Heating",
    )

    if holding_duration > 0:
        add_segment(
            heating_end,
            holding_end,
            target_temperature_c,
            target_temperature_c,
            "Holding",
        )

    if cooling_duration > 0:
        add_segment(
            holding_end,
            cooling_end,
            target_temperature_c,
            initial_temperature_c,
            "Cooling",
        )

    # Handle a cycle with no temperature change and no holding period.
    if not time_values:
        time_values = [0.0]
        temperature_values = [initial_temperature_c]
        phases = ["Complete"]

    return ThermalProfile(
        time_min=time_values,
        temperature_c=temperature_values,
        phase=phases,
        heating_duration_min=heating_duration,
        holding_duration_min=holding_duration,
        cooling_duration_min=cooling_duration,
    )
