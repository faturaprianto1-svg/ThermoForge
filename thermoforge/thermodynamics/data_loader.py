"""NIST-JANAF thermochemical dataset loader with strict provenance and phase boundaries."""

from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any


class ThermodynamicDataError(ValueError):
    """Base error for thermodynamic dataset loading and lookup."""


class MissingThermodynamicDataError(ThermodynamicDataError):
    """Raised when a species, phase, or table is absent from the verified dataset."""


class ThermodynamicRangeError(ThermodynamicDataError):
    """Raised when a requested temperature falls outside the valid dataset range."""


@dataclass(frozen=True)
class JanafRow:
    """Single temperature point in a NIST-JANAF table."""

    t_k: float
    cp_j_mol_k: float
    s_j_mol_k: float
    fef_j_mol_k: float
    h_rel_kj_mol: float
    delta_f_h_kj_mol: float | None
    delta_f_g_kj_mol: float | None
    log_kf: float | None


@dataclass(frozen=True)
class PhaseSegment:
    """Continuous single-phase temperature segment without crossing a phase transition."""

    t_min_k: float
    t_max_k: float
    rows: tuple[JanafRow, ...]


@dataclass(frozen=True)
class TransitionMarker:
    """Phase transition or stability boundary recorded in the JANAF table."""

    t_k: float
    label: str


@dataclass(frozen=True)
class JanafSpeciesTable:
    """Parsed NIST-JANAF thermochemical dataset for one species/phase entry."""

    species_key: str
    table_id: str
    formula: str
    name: str
    phase: str
    cas: str
    source_name: str
    database: str
    doi: str
    source_url: str
    standard_state_convention: str
    accessed_utc: str
    sha256: str
    valid_min_k: float
    valid_max_k: float
    delta_f_h_298_kj_mol: float
    segments: tuple[PhaseSegment, ...]
    transitions: tuple[TransitionMarker, ...]
    notes: str = ""

    def evaluate_at(self, temperature_k: float) -> dict[str, Any]:
        """Interpolate properties strictly within continuous phase segments and valid T bounds."""
        if isinstance(temperature_k, bool) or not isinstance(temperature_k, (int, float)):
            raise TypeError("Temperature must be a real number in kelvin.")
        t_val = float(temperature_k)
        if not math.isfinite(t_val):
            raise ThermodynamicRangeError("Temperature must be finite.")

        if t_val < self.valid_min_k - 1e-9 or t_val > self.valid_max_k + 1e-9:
            raise ThermodynamicRangeError(
                f"Temperature {t_val:.2f} K is outside the valid NIST-JANAF range "
                f"[{self.valid_min_k:.2f} K, {self.valid_max_k:.2f} K] for {self.species_key}."
            )

        t_clamped = max(self.valid_min_k, min(self.valid_max_k, t_val))

        # Select the segment containing t_clamped
        chosen_seg: PhaseSegment | None = None
        for seg in self.segments:
            if seg.t_min_k - 1e-9 <= t_clamped <= seg.t_max_k + 1e-9:
                chosen_seg = seg
                break

        if chosen_seg is None:
            raise ThermodynamicRangeError(
                f"No continuous phase segment covers {t_val:.2f} K for {self.species_key}."
            )

        rows = chosen_seg.rows
        # Exact hit check
        for row in rows:
            if abs(row.t_k - t_clamped) <= 1e-6:
                h_abs = self.delta_f_h_298_kj_mol + row.h_rel_kj_mol
                return {
                    "t_k": t_clamped,
                    "cp_j_mol_k": row.cp_j_mol_k,
                    "s_j_mol_k": row.s_j_mol_k,
                    "h_rel_kj_mol": row.h_rel_kj_mol,
                    "h_abs_kj_mol": h_abs,
                    "g_abs_kj_mol": h_abs - t_clamped * row.s_j_mol_k / 1000.0,
                    "interpolated": False,
                }

        # Linear interpolation strictly inside continuous phase segment
        for i in range(len(rows) - 1):
            r0 = rows[i]
            r1 = rows[i + 1]
            if r0.t_k <= t_clamped <= r1.t_k:
                frac = (t_clamped - r0.t_k) / (r1.t_k - r0.t_k)
                cp = r0.cp_j_mol_k + frac * (r1.cp_j_mol_k - r0.cp_j_mol_k)
                s = r0.s_j_mol_k + frac * (r1.s_j_mol_k - r0.s_j_mol_k)
                h_rel = r0.h_rel_kj_mol + frac * (r1.h_rel_kj_mol - r0.h_rel_kj_mol)
                h_abs = self.delta_f_h_298_kj_mol + h_rel
                return {
                    "t_k": t_clamped,
                    "cp_j_mol_k": cp,
                    "s_j_mol_k": s,
                    "h_rel_kj_mol": h_rel,
                    "h_abs_kj_mol": h_abs,
                    "g_abs_kj_mol": h_abs - t_clamped * s / 1000.0,
                    "interpolated": True,
                }

        raise ThermodynamicRangeError(
            f"Unable to interpolate {self.species_key} at {t_val:.2f} K."
        )


# Explicit stability limits for single-phase tables so solid/liquid phases never silently overlap
_PHASE_LIMIT_OVERRIDES: dict[str, tuple[float, float, str]] = {
    "Fe-003": (298.15, 3133.345, "Condensed iron reference state (alpha -> gamma -> delta -> liquid up to boiling point)."),
    "Fe-004": (298.15, 1184.0, "Alpha-Fe BCC phase below 1184 K transition to Gamma-Fe."),
    "Fe-005": (1184.0, 1665.0, "Gamma-Fe FCC phase between 1184 K and 1665 K."),
    "Fe-006": (1809.0, 3133.345, "Liquid iron above 1809 K melting point up to 3133.3 K."),
    "Fe-001": (298.15, 1650.0, "Non-stoichiometric Wustite Fe0.947O(cr); table clipped at ~1650 K iron-oxide solidus to avoid unverified solid extrapolation."),
    "Fe-018": (298.15, 1650.0, "Stoichiometric FeO(cr); clipped at CRYSTAL <-> LIQUID melting transition (1650 K)."),
    "Fe-019": (1650.0, 3500.0, "Liquid FeO(l) above 1650 K melting point."),
    "Fe-030": (298.15, 2500.0, "Hematite Fe2O3(cr) across I/II/III transitions up to 2500 K."),
    "Fe-032": (298.15, 3000.0, "Magnetite Fe3O4(cr) up to 3000 K."),
    "C-002": (298.15, 6000.0, "Carbon graphite reference state."),
    "C-093": (298.15, 6000.0, "Carbon monoxide ideal gas (0.1 MPa standard state)."),
    "C-095": (298.15, 6000.0, "Carbon dioxide ideal gas (0.1 MPa standard state)."),
    "O-029": (298.15, 6000.0, "Molecular oxygen ideal gas reference state (0.1 MPa)."),
    "Ca-027": (298.15, 3200.0, "Calcium oxide CaO(cr) up to melting transition (3200 K)."),
    "O-037": (298.15, 1696.0, "Quartz SiO2(cr) up to 1696 K transition."),
    "O-038": (1696.0, 4500.0, "Liquid SiO2(l) above 1696 K."),
}


def _repo_janaf_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "thermodynamics" / "janaf"


def _try_float(val: str) -> float | None:
    s = val.strip()
    if not s or s.upper() == "INFINITE":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _parse_janaf_file(entry: dict[str, Any], janaf_dir: Path) -> JanafSpeciesTable:
    file_path = janaf_dir / entry["file"]
    if not file_path.exists():
        raise MissingThermodynamicDataError(
            f"JANAF data file {file_path} is missing."
        )

    lines = [ln.rstrip("\r\n") for ln in file_path.read_text(encoding="utf-8").splitlines()]
    table_id = entry["id"]
    species_key = f"{entry['formula']}({entry['phase']})"
    v_min, v_max, note = _PHASE_LIMIT_OVERRIDES.get(table_id, (298.15, 3000.0, ""))

    segments: list[PhaseSegment] = []
    current_rows: list[JanafRow] = []
    transitions: list[TransitionMarker] = []
    dfh_298: float | None = None

    for ln in lines[2:]:
        if not ln.strip():
            continue
        cols = ln.split("\t")
        t_val = _try_float(cols[0]) if len(cols) > 0 else None
        cp_val = _try_float(cols[1]) if len(cols) > 1 else None
        s_val = _try_float(cols[2]) if len(cols) > 2 else None
        fef_val = _try_float(cols[3]) if len(cols) > 3 else None
        hh_val = _try_float(cols[4]) if len(cols) > 4 else None

        if t_val is None or cp_val is None or s_val is None or fef_val is None or hh_val is None:
            continue

        tail_text = " ".join(c.strip() for c in cols[5:] if c.strip())
        is_transition_second = "TRANSITION" in tail_text or "FUGACITY" in tail_text
        is_transition_first = "<-->" in tail_text or "LAMBDA" in tail_text

        dfh_val = _try_float(cols[5]) if len(cols) > 5 else None
        dfg_val = _try_float(cols[6]) if len(cols) > 6 else None
        log_kf_val = _try_float(cols[7]) if len(cols) > 7 else None

        if abs(t_val - 298.15) <= 1e-4 and dfh_val is not None:
            dfh_298 = dfh_val

        if t_val < v_min - 1e-6 or t_val > v_max + 1e-6:
            continue

        row = JanafRow(
            t_k=t_val,
            cp_j_mol_k=cp_val,
            s_j_mol_k=s_val,
            fef_j_mol_k=fef_val,
            h_rel_kj_mol=hh_val,
            delta_f_h_kj_mol=dfh_val,
            delta_f_g_kj_mol=dfg_val,
            log_kf=log_kf_val,
        )

        if is_transition_second and current_rows and abs(current_rows[-1].t_k - t_val) <= 1e-4:
            segments.append(
                PhaseSegment(
                    t_min_k=current_rows[0].t_k,
                    t_max_k=current_rows[-1].t_k,
                    rows=tuple(current_rows),
                )
            )
            current_rows = [row]
            transitions.append(TransitionMarker(t_k=t_val, label=tail_text))
        else:
            current_rows.append(row)
            if is_transition_first or is_transition_second:
                transitions.append(TransitionMarker(t_k=t_val, label=tail_text))

    if current_rows:
        segments.append(
            PhaseSegment(
                t_min_k=current_rows[0].t_k,
                t_max_k=current_rows[-1].t_k,
                rows=tuple(current_rows),
            )
        )

    if not segments:
        raise ThermodynamicDataError(
            f"No valid temperature rows found inside [{v_min}, {v_max}] K for {entry['file']}."
        )

    actual_min = max(v_min, segments[0].t_min_k)
    actual_max = min(v_max, segments[-1].t_max_k)

    if dfh_298 is None:
        raise ThermodynamicDataError(
            f"Missing 298.15 K standard enthalpy of formation in {entry['file']}."
        )

    return JanafSpeciesTable(
        species_key=species_key,
        table_id=table_id,
        formula=entry["formula"],
        name=entry["name"],
        phase=entry["phase"],
        cas=entry["cas"],
        source_name=entry["source_name"],
        database=entry["database"],
        doi=entry["doi"],
        source_url=entry["source_url"],
        standard_state_convention=entry["standard_state_convention"],
        accessed_utc=entry["accessed_utc"],
        sha256=entry["sha256"],
        valid_min_k=actual_min,
        valid_max_k=actual_max,
        delta_f_h_298_kj_mol=dfh_298,
        segments=tuple(segments),
        transitions=tuple(transitions),
        notes=note,
    )


class JanafDatabase:
    """In-memory repository of verified NIST-JANAF tables and provenance metadata."""

    def __init__(self, janaf_dir: Path | None = None) -> None:
        self._dir = janaf_dir or _repo_janaf_dir()
        manifest_path = self._dir / "manifest.json"
        if not manifest_path.exists():
            raise MissingThermodynamicDataError(
                f"NIST-JANAF manifest not found at {manifest_path}."
            )
        self._manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self._tables: dict[str, JanafSpeciesTable] = {}
        for entry in self._manifest["tables"]:
            table = _parse_janaf_file(entry, self._dir)
            self._tables[table.species_key] = table

    def get(self, species_key: str) -> JanafSpeciesTable:
        """Retrieve a species/phase dataset or raise MissingThermodynamicDataError."""
        if species_key not in self._tables:
            raise MissingThermodynamicDataError(
                f"Species/phase {species_key!r} is not present in the imported NIST-JANAF SRD 13 dataset."
            )
        return self._tables[species_key]

    def has(self, species_key: str) -> bool:
        return species_key in self._tables

    def list_tables(self) -> tuple[JanafSpeciesTable, ...]:
        return tuple(self._tables.values())

    def missing_species_notes(self) -> list[dict[str, str]]:
        return list(self._manifest.get("missing_known_species", []))

    def dataset_provenance(self) -> dict[str, Any]:
        return {
            "dataset_id": self._manifest["dataset_id"],
            "source": self._manifest["source"],
            "doi": self._manifest["doi"],
            "accessed_utc": self._manifest["accessed_utc"],
            "table_count": len(self._tables),
        }


_DEFAULT_DB: JanafDatabase | None = None


def get_default_database() -> JanafDatabase:
    """Return cached default NIST-JANAF database instance."""
    global _DEFAULT_DB
    if _DEFAULT_DB is None:
        _DEFAULT_DB = JanafDatabase()
    return _DEFAULT_DB
