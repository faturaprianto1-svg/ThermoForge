"""Unit conversion utilities for ThermoForge."""

import math
from dataclasses import dataclass


class UnitConversionError(ValueError):
    """Raised when a unit conversion cannot be performed."""


@dataclass(frozen=True)
class Unit:
    """Unit definition relative to a base unit."""

    symbol: str
    dimension: str
    factor: float
    offset: float = 0.0

    def to_base(self, value: float) -> float:
        return value * self.factor + self.offset

    def from_base(self, value: float) -> float:
        return (value - self.offset) / self.factor


UNITS: dict[str, Unit] = {
    # Length: base unit = meter
    "m": Unit("m", "length", 1.0),
    "km": Unit("km", "length", 1000.0),
    "cm": Unit("cm", "length", 0.01),
    "mm": Unit("mm", "length", 0.001),
    "um": Unit("um", "length", 1e-6),

    # Mass: base unit = kilogram
    "kg": Unit("kg", "mass", 1.0),
    "g": Unit("g", "mass", 0.001),
    "mg": Unit("mg", "mass", 1e-6),
    "tonne": Unit("tonne", "mass", 1000.0),

    # Time: base unit = second
    "s": Unit("s", "time", 1.0),
    "min": Unit("min", "time", 60.0),
    "h": Unit("h", "time", 3600.0),

    # Pressure: base unit = pascal
    "Pa": Unit("Pa", "pressure", 1.0),
    "kPa": Unit("kPa", "pressure", 1000.0),
    "MPa": Unit("MPa", "pressure", 1e6),
    "bar": Unit("bar", "pressure", 1e5),
    "atm": Unit("atm", "pressure", 101325.0),

    # Energy: base unit = joule
    "J": Unit("J", "energy", 1.0),
    "kJ": Unit("kJ", "energy", 1000.0),
    "MJ": Unit("MJ", "energy", 1e6),

    # Power: base unit = watt
    "W": Unit("W", "power", 1.0),
    "kW": Unit("kW", "power", 1000.0),
    "MW": Unit("MW", "power", 1e6),

    # Temperature: base unit = kelvin
    "K": Unit("K", "temperature", 1.0),
    "degC": Unit("degC", "temperature", 1.0, 273.15),
    "degF": Unit(
        "degF",
        "temperature",
        5.0 / 9.0,
        273.15 - 32.0 * 5.0 / 9.0,
    ),
}


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a value between compatible registered units."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Value must be a real number, not a boolean.")

    try:
        numeric_value = float(value)
    except OverflowError as exc:
        raise ValueError(
            "Value must be finite and representable as a float."
        ) from exc

    if not math.isfinite(numeric_value):
        raise ValueError("Value must be finite.")

    if from_unit not in UNITS:
        raise UnitConversionError(f"Unknown source unit: {from_unit!r}")

    if to_unit not in UNITS:
        raise UnitConversionError(f"Unknown target unit: {to_unit!r}")

    source = UNITS[from_unit]
    target = UNITS[to_unit]

    if source.dimension != target.dimension:
        raise UnitConversionError(
            f"Incompatible dimensions: {source.dimension!r} and "
            f"{target.dimension!r}."
        )

    try:
        base_value = source.to_base(numeric_value)
        result = target.from_base(base_value)
    except OverflowError as exc:
        raise UnitConversionError(
            "Converted value exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(base_value) or not math.isfinite(result):
        raise UnitConversionError(
            "Converted value exceeds the supported numerical range."
        )

    return result


TEMPERATURE_DIFFERENCE_UNITS: dict[str, float] = {
    "delta_K": 1.0,
    "delta_degC": 1.0,
    "delta_degF": 5.0 / 9.0,
}


def convert_temperature_difference(
    value: float,
    from_unit: str,
    to_unit: str,
) -> float:
    """Convert a temperature difference between supported units."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Value must be a real number, not a boolean.")

    try:
        numeric_value = float(value)
    except OverflowError as exc:
        raise ValueError(
            "Value must be finite and representable as a float."
        ) from exc

    if not math.isfinite(numeric_value):
        raise ValueError("Value must be finite.")

    if from_unit not in TEMPERATURE_DIFFERENCE_UNITS:
        raise UnitConversionError(
            f"Unknown or unsupported temperature-difference source unit: "
            f"{from_unit!r}"
        )

    if to_unit not in TEMPERATURE_DIFFERENCE_UNITS:
        raise UnitConversionError(
            f"Unknown or unsupported temperature-difference target unit: "
            f"{to_unit!r}"
        )

    try:
        base_value = (
            numeric_value * TEMPERATURE_DIFFERENCE_UNITS[from_unit]
        )
        result = (
            base_value / TEMPERATURE_DIFFERENCE_UNITS[to_unit]
        )
    except OverflowError as exc:
        raise UnitConversionError(
            "Converted value exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(base_value) or not math.isfinite(result):
        raise UnitConversionError(
            "Converted value exceeds the supported numerical range."
        )

    return result
