"""Standardized result structure for ThermoForge simulations."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class SimulationResult:
    """Store standardized simulation outputs and metadata."""

    simulation_id: str
    model_name: str
    outputs: dict[str, tuple[float, ...]]
    units: dict[str, str]
    metadata: dict[str, str]

    def __post_init__(self) -> None:
        """Validate simulation result data."""

        for field_name in ("simulation_id", "model_name"):
            value = getattr(self, field_name)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"{field_name} must be a non-empty string."
                )

        if not isinstance(self.outputs, dict) or not self.outputs:
            raise ValueError("Simulation outputs must be a non-empty dictionary.")

        if not isinstance(self.units, dict):
            raise TypeError("Units must be a dictionary.")

        if not isinstance(self.metadata, dict):
            raise TypeError("Metadata must be a dictionary.")

        if set(self.outputs) != set(self.units):
            raise ValueError(
                "Every simulation output must have exactly one corresponding unit."
            )

        for key, values in self.outputs.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Output keys must be non-empty strings.")

            if not isinstance(values, tuple) or not values:
                raise ValueError(
                    f"Output {key!r} must contain a non-empty tuple."
                )

            for value in values:
                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                ):
                    raise ValueError(
                        f"Output {key!r} contains an invalid numerical value."
                    )

        for key, unit in self.units.items():
            if not isinstance(unit, str) or not unit.strip():
                raise ValueError(
                    f"Unit for output {key!r} must be a non-empty string."
                )

        for key, value in self.metadata.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Metadata keys must be non-empty strings.")

            if not isinstance(value, str):
                raise TypeError("Metadata values must be strings.")