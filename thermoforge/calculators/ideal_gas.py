"""Ideal gas law calculations for ThermoForge."""

import math

GAS_CONSTANT = 8.314462618  # J/(mol·K)


class IdealGasError(ValueError):
    """Raised when ideal gas calculation inputs are invalid."""


def _validate_positive(value: float, name: str) -> None:
    """Validate that a value is a finite, positive real number."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")

    if not math.isfinite(value):
        raise IdealGasError(f"{name} must be finite.")

    if value <= 0:
        raise IdealGasError(f"{name} must be greater than zero.")


def calculate_pressure(
    amount_mol: float,
    temperature_k: float,
    volume_m3: float,
) -> float:
    """Calculate absolute pressure in pascals."""

    _validate_positive(amount_mol, "Amount of substance")
    _validate_positive(temperature_k, "Temperature")
    _validate_positive(volume_m3, "Volume")

    return amount_mol * GAS_CONSTANT * temperature_k / volume_m3


def calculate_volume(
    amount_mol: float,
    temperature_k: float,
    pressure_pa: float,
) -> float:
    """Calculate volume in cubic meters."""

    _validate_positive(amount_mol, "Amount of substance")
    _validate_positive(temperature_k, "Temperature")
    _validate_positive(pressure_pa, "Pressure")

    return amount_mol * GAS_CONSTANT * temperature_k / pressure_pa


def calculate_temperature(
    pressure_pa: float,
    volume_m3: float,
    amount_mol: float,
) -> float:
    """Calculate absolute temperature in kelvin."""

    _validate_positive(pressure_pa, "Pressure")
    _validate_positive(volume_m3, "Volume")
    _validate_positive(amount_mol, "Amount of substance")

    return pressure_pa * volume_m3 / (amount_mol * GAS_CONSTANT)


def calculate_amount(
    pressure_pa: float,
    volume_m3: float,
    temperature_k: float,
) -> float:
    """Calculate amount of substance in moles."""

    _validate_positive(pressure_pa, "Pressure")
    _validate_positive(volume_m3, "Volume")
    _validate_positive(temperature_k, "Temperature")

    return pressure_pa * volume_m3 / (GAS_CONSTANT * temperature_k)