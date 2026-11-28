"""Sensible heat calculations for ThermoForge."""

import math


class SensibleHeatError(ValueError):
    """Raised when sensible heat calculation inputs are invalid."""


def _validate_finite_real(value: float, name: str) -> float:
    """Validate and normalize a finite real number."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")

    try:
        numeric_value = float(value)
    except OverflowError as exc:
        raise SensibleHeatError(
            f"{name} exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(numeric_value):
        raise SensibleHeatError(f"{name} must be finite.")

    return numeric_value


def _validate_positive(value: float, name: str) -> float:
    """Validate and normalize a finite, positive real number."""

    numeric_value = _validate_finite_real(value, name)

    if numeric_value <= 0:
        raise SensibleHeatError(
            f"{name} must be greater than zero."
        )

    return numeric_value


def calculate_sensible_heat(
    mass_kg: float,
    specific_heat_j_kg_k: float,
    initial_temperature_k: float,
    final_temperature_k: float,
) -> float:
    """Calculate sensible enthalpy change using constant specific heat.

    Governing equation:
        Delta H = m * cp * (T2 - T1)

    Returns:
        Enthalpy change in joules (J).

    Assumptions:
        - Specific heat capacity is constant over the temperature interval.
        - The material remains in the same phase.
        - Temperatures are absolute temperatures in kelvin.
        - Mass and specific heat capacity are positive.
    """

    mass_kg = _validate_positive(mass_kg, "Mass")
    specific_heat_j_kg_k = _validate_positive(
        specific_heat_j_kg_k,
        "Specific heat capacity",
    )
    initial_temperature_k = _validate_positive(
        initial_temperature_k,
        "Initial temperature",
    )
    final_temperature_k = _validate_positive(
        final_temperature_k,
        "Final temperature",
    )

    temperature_difference = (
        final_temperature_k - initial_temperature_k
    )

    if temperature_difference == 0.0:
        return 0.0

    direct_result = (
        mass_kg
        * specific_heat_j_kg_k
        * temperature_difference
    )

    if math.isfinite(direct_result) and direct_result != 0.0:
        return float(direct_result)

    try:
        log_magnitude = math.fsum(
            (
                math.log(mass_kg),
                math.log(specific_heat_j_kg_k),
                math.log(abs(temperature_difference)),
            )
        )
        magnitude = math.exp(log_magnitude)
    except (OverflowError, ValueError) as exc:
        raise SensibleHeatError(
            "Calculated enthalpy change exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(magnitude) or magnitude == 0.0:
        raise SensibleHeatError(
            "Calculated enthalpy change is outside the supported numerical range."
        )

    return math.copysign(magnitude, temperature_difference)