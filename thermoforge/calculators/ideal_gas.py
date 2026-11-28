"""Ideal gas law calculations for ThermoForge."""

import math

GAS_CONSTANT = 8.31446261815324  # J/(mol·K)


class IdealGasError(ValueError):
    """Raised when ideal gas calculation inputs are invalid."""


def _calculate_safely(calculation, name: str) -> float:
    """Perform a calculation and normalize numerical overflow errors."""

    try:
        result = calculation()
    except OverflowError as exc:
        raise IdealGasError(
            f"Calculated {name} exceeds the supported numerical range."
        ) from exc

    return _validate_result(result, name)


def _calculate_with_log_fallback(
    direct_calculation,
    numerator_factors: tuple[float, ...],
    denominator_factors: tuple[float, ...],
    name: str,
) -> float:
    """Use direct calculation first, then log-domain fallback if necessary."""

    try:
        return _calculate_safely(direct_calculation, name)
    except IdealGasError:
        pass

    def log_calculation():
        log_result = (
            math.fsum(math.log(value) for value in numerator_factors)
            - math.fsum(math.log(value) for value in denominator_factors)
        )
        return math.exp(log_result)

    return _calculate_safely(log_calculation, name)


def _validate_result(value: float, name: str) -> float:
    """Ensure a calculated result is finite and positive."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise IdealGasError(
            f"Calculated {name} must be a real number."
        )

    try:
        numeric_value = float(value)
    except OverflowError as exc:
        raise IdealGasError(
            f"Calculated {name} exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(numeric_value) or numeric_value <= 0:
        raise IdealGasError(
            f"Calculated {name} must be finite and greater than zero."
        )

    return numeric_value


def _validate_positive(value: float, name: str) -> float:
    """Validate and normalize a finite, positive real number."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")

    try:
        numeric_value = float(value)
    except OverflowError as exc:
        raise IdealGasError(
            f"{name} exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(numeric_value):
        raise IdealGasError(f"{name} must be finite.")

    if numeric_value <= 0:
        raise IdealGasError(f"{name} must be greater than zero.")

    return numeric_value


def calculate_pressure(
    amount_mol: float,
    temperature_k: float,
    volume_m3: float,
) -> float:
    """Calculate absolute pressure in pascals."""

    amount_mol = _validate_positive(amount_mol, "Amount of substance")
    temperature_k = _validate_positive(temperature_k, "Temperature")
    volume_m3 = _validate_positive(volume_m3, "Volume")

    return _calculate_with_log_fallback(
        lambda: amount_mol * GAS_CONSTANT * temperature_k / volume_m3,
        (amount_mol, GAS_CONSTANT, temperature_k),
        (volume_m3,),
        "pressure",
    )


def calculate_volume(
    amount_mol: float,
    temperature_k: float,
    pressure_pa: float,
) -> float:
    """Calculate volume in cubic meters."""

    amount_mol = _validate_positive(amount_mol, "Amount of substance")
    temperature_k = _validate_positive(temperature_k, "Temperature")
    pressure_pa = _validate_positive(pressure_pa, "Pressure")

    return _calculate_with_log_fallback(
        lambda: amount_mol * GAS_CONSTANT * temperature_k / pressure_pa,
        (amount_mol, GAS_CONSTANT, temperature_k),
        (pressure_pa,),
        "volume",
    )


def calculate_temperature(
    pressure_pa: float,
    volume_m3: float,
    amount_mol: float,
) -> float:
    """Calculate absolute temperature in kelvin."""

    pressure_pa = _validate_positive(pressure_pa, "Pressure")
    volume_m3 = _validate_positive(volume_m3, "Volume")
    amount_mol = _validate_positive(amount_mol, "Amount of substance")

    return _calculate_with_log_fallback(
        lambda: pressure_pa * volume_m3 / (amount_mol * GAS_CONSTANT),
        (pressure_pa, volume_m3),
        (amount_mol, GAS_CONSTANT),
        "temperature",
    )


def calculate_amount(
    pressure_pa: float,
    volume_m3: float,
    temperature_k: float,
) -> float:
    """Calculate amount of substance in moles."""

    pressure_pa = _validate_positive(pressure_pa, "Pressure")
    volume_m3 = _validate_positive(volume_m3, "Volume")
    temperature_k = _validate_positive(temperature_k, "Temperature")

    return _calculate_with_log_fallback(
        lambda: pressure_pa * volume_m3 / (GAS_CONSTANT * temperature_k),
        (pressure_pa, volume_m3),
        (GAS_CONSTANT, temperature_k),
        "amount of substance",
    )
