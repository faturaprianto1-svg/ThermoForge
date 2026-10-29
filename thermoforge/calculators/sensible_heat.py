"""Sensible heat calculations for ThermoForge."""

import math


class SensibleHeatError(ValueError):
    """Raised when sensible heat calculation inputs are invalid."""


def _validate_finite_real(value: float, name: str) -> None:
    """Validate that a value is a finite real number."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")

    try:
        finite = math.isfinite(value)
    except OverflowError as exc:
        raise SensibleHeatError(f"{name} must be finite.") from exc

    if not finite:
        raise SensibleHeatError(f"{name} must be finite.")


def _validate_positive(value: float, name: str) -> None:
    """Validate that a value is a finite, positive real number."""

    _validate_finite_real(value, name)

    if value <= 0:
        raise SensibleHeatError(
            f"{name} must be greater than zero."
        )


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

    _validate_positive(mass_kg, "Mass")
    _validate_positive(
        specific_heat_j_kg_k,
        "Specific heat capacity",
    )
    _validate_positive(
        initial_temperature_k,
        "Initial temperature",
    )
    _validate_positive(
        final_temperature_k,
        "Final temperature",
    )

    try:
        result = (
            mass_kg
            * specific_heat_j_kg_k
            * (final_temperature_k - initial_temperature_k)
        )
    except OverflowError as exc:
        raise SensibleHeatError(
            "Calculated enthalpy change exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(result):
        raise SensibleHeatError(
            "Calculated enthalpy change must be finite."
        )

    return result