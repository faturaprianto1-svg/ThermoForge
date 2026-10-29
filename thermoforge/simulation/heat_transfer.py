"""Lumped-capacitance transient heat-transfer model."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class HeatTransferResult:
    """Temperature response of a thermally uniform object."""

    time_s: list[float]
    temperature_c: list[float]
    time_constant_s: float
    initial_temperature_c: float
    ambient_temperature_c: float
    duration_s: float


def simulate_lumped_heat_transfer(
    initial_temperature_c: float = 25.0,
    ambient_temperature_c: float = 200.0,
    mass_kg: float = 1.0,
    specific_heat_j_per_kg_k: float = 500.0,
    heat_transfer_coefficient_w_per_m2_k: float = 25.0,
    surface_area_m2: float = 0.1,
    duration_s: float = 600.0,
    time_step_s: float = 1.0,
) -> HeatTransferResult:
    """
    Simulate transient convective heat transfer using the
    lumped-capacitance model.

    Assumptions:
    - Uniform temperature throughout the object.
    - Constant material properties.
    - Constant ambient temperature.
    - Constant convection coefficient.
    - No internal heat generation or phase transformation.

    The analytical solution is used, avoiding numerical
    integration error for this particular model.
    """

    values = {
        "initial_temperature_c": initial_temperature_c,
        "ambient_temperature_c": ambient_temperature_c,
        "mass_kg": mass_kg,
        "specific_heat_j_per_kg_k": specific_heat_j_per_kg_k,
        "heat_transfer_coefficient_w_per_m2_k": (
            heat_transfer_coefficient_w_per_m2_k
        ),
        "surface_area_m2": surface_area_m2,
        "duration_s": duration_s,
        "time_step_s": time_step_s,
    }

    for name, value in values.items():
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(f"{name} must be a finite number.")

    positive_parameters = {
        "mass_kg": mass_kg,
        "specific_heat_j_per_kg_k": specific_heat_j_per_kg_k,
        "heat_transfer_coefficient_w_per_m2_k": (
            heat_transfer_coefficient_w_per_m2_k
        ),
        "surface_area_m2": surface_area_m2,
        "time_step_s": time_step_s,
    }

    for name, value in positive_parameters.items():
        if value <= 0:
            raise ValueError(f"{name} must be positive.")

    if duration_s < 0:
        raise ValueError("duration_s cannot be negative.")

    time_constant_s = (
        mass_kg * specific_heat_j_per_kg_k
        / (
            heat_transfer_coefficient_w_per_m2_k
            * surface_area_m2
        )
    )

    if not math.isfinite(time_constant_s):
        raise ValueError("Calculated time constant is not finite.")

    if duration_s == 0:
        times = [0.0]
    else:
        number_of_steps = math.ceil(duration_s / time_step_s)

        # Prevent accidental allocation of excessively large arrays.
        if number_of_steps > 1_000_000:
            raise ValueError(
                "Simulation requires too many time steps. "
                "Increase time_step_s or reduce duration_s."
            )

        times = [
            min(index * time_step_s, duration_s)
            for index in range(number_of_steps + 1)
        ]

    temperature_difference = (
        initial_temperature_c - ambient_temperature_c
    )

    temperatures = [
        ambient_temperature_c
        + temperature_difference * math.exp(-time / time_constant_s)
        for time in times
    ]

    return HeatTransferResult(
        time_s=times,
        temperature_c=temperatures,
        time_constant_s=time_constant_s,
        initial_temperature_c=float(initial_temperature_c),
        ambient_temperature_c=float(ambient_temperature_c),
        duration_s=float(duration_s),
    )
