"""Experiment charge recipes, operating parameter validation, and unique BF IDs."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import math
import re
from typing import Any

from thermoforge.game.blast_furnace.materials import (
    BatchMaterialEntry,
    evaluate_charge_configuration,
)

EXPERIMENT_ID_RE = re.compile(r"^BF-\d{4}-\d{6}$")

BURDEN_DISTRIBUTIONS: dict[str, str] = {
    "layered_bell_chute": "Alternating ore/coke layers via rotating chute",
    "central_coke_enriched": "Center-coke chimney with peripheral ore rings",
    "wall_stabilized": "Increased outer wall burden to restrain edge gas flow",
}


class ExperimentValidationError(ValueError):
    """Raised when an experiment batch or operating parameter violates bounds."""


def format_experiment_id(year: int, sequence_number: int) -> str:
    """Format canonical unique experiment ID such as BF-2026-000001."""
    if year < 2000 or year > 9999:
        raise ValueError(f"Invalid experiment year: {year}")
    if sequence_number < 1 or sequence_number > 999_999:
        raise ValueError(f"Sequence number out of 6-digit bounds: {sequence_number}")
    return f"BF-{year:04d}-{sequence_number:06d}"


@dataclass(frozen=True)
class ProcessParameters:
    """User-configured blast furnace process parameters preserved verbatim per experiment."""

    hot_blast_temperature_c: float = 1150.0
    blast_volume_nm3_per_thm: float = 1150.0
    oxygen_enrichment_pct: float = 23.0
    furnace_pressure_bar: float = 2.5
    burden_distribution: str = "layered_bell_chute"

    def validate(self) -> tuple[str, ...]:
        """Validate numeric physical bounds and return non-fatal process warnings."""
        checks = (
            ("Hot blast temperature", self.hot_blast_temperature_c, 600.0, 1400.0, "°C"),
            ("Blast volume", self.blast_volume_nm3_per_thm, 700.0, 1800.0, "Nm3/tHM"),
            ("Oxygen enrichment", self.oxygen_enrichment_pct, 20.5, 36.0, "%"),
            ("Furnace top pressure", self.furnace_pressure_bar, 1.0, 5.0, "bar"),
        )
        for label, value, low, high, unit in checks:
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                raise ExperimentValidationError(f"{label} must be a finite numeric value.")
            if not (low <= float(value) <= high):
                raise ExperimentValidationError(
                    f"{label} ({value} {unit}) must be between {low} and {high} {unit}."
                )
        if self.burden_distribution not in BURDEN_DISTRIBUTIONS:
            raise ExperimentValidationError(
                f"Unsupported burden distribution mode: {self.burden_distribution!r}."
            )

        warnings: list[str] = []
        if float(self.hot_blast_temperature_c) < 850.0:
            warnings.append(
                f"Low hot blast temperature ({self.hot_blast_temperature_c:.0f} °C) increases solid fuel heat demand."
            )
        if float(self.oxygen_enrichment_pct) > 30.0:
            warnings.append(
                f"High oxygen enrichment ({self.oxygen_enrichment_pct:.1f}%) elevates raceway flame temperature and lowers stack gas volume."
            )
        return tuple(warnings)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ExperimentConfiguration:
    """Immutable snapshot of a staged or active ironmaking experiment."""

    experiment_id: str
    owner_email: str
    entries: tuple[BatchMaterialEntry, ...]
    process_parameters: ProcessParameters
    charge_summary: dict[str, Any]
    warnings: tuple[str, ...]
    created_at_utc: str
    status: str = "configured"

    def __post_init__(self) -> None:
        if not EXPERIMENT_ID_RE.match(self.experiment_id):
            raise ExperimentValidationError(f"Invalid experiment ID format: {self.experiment_id!r}")
        if not self.owner_email or "@" not in self.owner_email:
            raise ExperimentValidationError("Experiment configuration requires an authenticated owner email.")
        if not self.entries:
            raise ExperimentValidationError("Experiment configuration requires at least one material entry.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "owner_email": self.owner_email,
            "entries": [{"material_id": e.material_id, "mass_kg": e.mass_kg} for e in self.entries],
            "process_parameters": self.process_parameters.to_dict(),
            "charge_summary": self.charge_summary,
            "warnings": list(self.warnings),
            "created_at_utc": self.created_at_utc,
            "status": self.status,
        }


def build_experiment_configuration(
    *,
    experiment_id: str,
    owner_email: str,
    entries: list[BatchMaterialEntry],
    process_parameters: ProcessParameters | None = None,
    available_stock: dict[str, float] | None = None,
    created_at_utc: str | None = None,
) -> ExperimentConfiguration:
    """Validate materials + process settings without mutating inputs and return ExperimentConfiguration."""
    params = process_parameters or ProcessParameters()
    proc_warnings = params.validate()
    charge = evaluate_charge_configuration(entries, available_stock=available_stock)
    if not charge["is_valid"]:
        raise ExperimentValidationError(" ".join(charge["errors"]))

    all_warnings = tuple(dict.fromkeys([*charge["warnings"], *proc_warnings]))
    timestamp = created_at_utc or datetime.now(timezone.utc).isoformat(timespec="seconds")
    return ExperimentConfiguration(
        experiment_id=experiment_id,
        owner_email=owner_email.strip().lower(),
        entries=tuple(entries),
        process_parameters=params,
        charge_summary=charge,
        warnings=all_warnings,
        created_at_utc=timestamp,
        status="configured",
    )
