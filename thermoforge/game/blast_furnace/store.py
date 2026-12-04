"""Hybrid per-user persistence (SQLite local + Supabase cloud) for materials and experiments."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sqlite3
from typing import Any, Mapping, Protocol

import requests

from thermoforge.auth.store import _extract_supabase_config
from thermoforge.auth.validation import normalize_email
from thermoforge.game.blast_furnace.inventory import (
    ITEM_ID_RE,
    format_item_id,
    synthesize_collectible_product,
)
from thermoforge.game.blast_furnace.laboratory import validate_research_notes
from thermoforge.game.blast_furnace.materials import (
    COLLECT_INCREMENT_MAX_KG,
    DEFAULT_STARTER_YARD_STOCK,
    MAX_YARD_STOCK_KG,
    RAW_MATERIALS_BY_ID,
    RAW_MATERIAL_CATALOG,
    BatchMaterialEntry,
    MaterialValidationError,
    validate_material_quantity,
)
from thermoforge.game.blast_furnace.rarity import roll_rarity
from thermoforge.game.blast_furnace.recipes import (
    EXPERIMENT_ID_RE,
    ExperimentConfiguration,
    ExperimentValidationError,
    ProcessParameters,
    build_experiment_configuration,
    format_experiment_id,
)
from thermoforge.game.blast_furnace.smelting import (
    SessionStateError,
    format_utc_timestamp,
    parse_utc_timestamp,
)

_DEFAULT_RESEARCH_DB_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "auth" / "thermoforge_research.db"
)


class ResearchStorageError(RuntimeError):
    """Raised when the research simulator persistence backend encounters an error."""


def _require_owner_email(owner_email: str) -> str:
    if not isinstance(owner_email, str) or "@" not in owner_email.strip():
        raise ValueError("Authenticated owner email is required for isolated persistence.")
    return normalize_email(owner_email)


_EXPERIMENT_COLUMNS = (
    "experiment_code, owner_email, status, config_json, process_summary_json, "
    "duration_seconds, started_at, ends_at, completed_at, claimed_at, created_at"
)
_SUPABASE_EXPERIMENT_SELECT = (
    "experiment_code,owner_email,status,config_json,process_summary_json,"
    "duration_seconds,started_at,ends_at,completed_at,claimed_at,created_at"
)
_INVENTORY_COLUMNS = (
    "item_code, experiment_code, owner_email, product_id, product_name, "
    "product_category, rarity_id, rarity_label, rarity_roll, product_mass_kg, "
    "chemical_composition_json, process_conditions_json, research_notes, acquired_at"
)
_SUPABASE_INVENTORY_SELECT = (
    "item_code,experiment_code,owner_email,product_id,product_name,"
    "product_category,rarity_id,rarity_label,rarity_roll,product_mass_kg,"
    "chemical_composition_json,process_conditions_json,research_notes,acquired_at"
)


def _parse_json_field(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return dict(raw)
    if isinstance(raw, str) and raw.strip():
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            return {}
    return {}


def _row_value(row: Any, key: str, default: Any = None) -> Any:
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return default


def _normalize_experiment_row(row: Any) -> dict[str, Any]:
    return {
        "experiment_id": _row_value(row, "experiment_code", ""),
        "owner_email": _row_value(row, "owner_email", ""),
        "status": _row_value(row, "status", "configured"),
        "config": _parse_json_field(_row_value(row, "config_json")),
        "process_summary": _parse_json_field(_row_value(row, "process_summary_json")),
        "duration_seconds": int(_row_value(row, "duration_seconds", 3600) or 3600),
        "started_at": _row_value(row, "started_at"),
        "ends_at": _row_value(row, "ends_at"),
        "completed_at": _row_value(row, "completed_at"),
        "claimed_at": _row_value(row, "claimed_at"),
        "created_at": _row_value(row, "created_at"),
    }


def _normalize_inventory_row(row: Any) -> dict[str, Any]:
    return {
        "item_id": _row_value(row, "item_code", ""),
        "experiment_id": _row_value(row, "experiment_code", ""),
        "owner_email": _row_value(row, "owner_email", ""),
        "product_id": _row_value(row, "product_id", ""),
        "product_name": _row_value(row, "product_name", ""),
        "product_category": _row_value(row, "product_category", ""),
        "rarity_id": _row_value(row, "rarity_id", "common"),
        "rarity": _row_value(row, "rarity_label", "Common"),
        "rarity_roll": int(_row_value(row, "rarity_roll", 0) or 0),
        "product_mass_kg": float(_row_value(row, "product_mass_kg", 0.0) or 0.0),
        "chemical_composition": _parse_json_field(_row_value(row, "chemical_composition_json")),
        "process_conditions": _parse_json_field(_row_value(row, "process_conditions_json")),
        "research_notes": str(_row_value(row, "research_notes", "") or ""),
        "acquired_at": _row_value(row, "acquired_at"),
    }


def _is_session_due(row: Any, now_dt: datetime) -> bool:
    ends_at_raw = _row_value(row, "ends_at")
    if ends_at_raw:
        return parse_utc_timestamp(ends_at_raw) <= now_dt
    started_at_raw = _row_value(row, "started_at")
    if started_at_raw:
        dur = max(1, int(_row_value(row, "duration_seconds", 3600) or 3600))
        return (parse_utc_timestamp(started_at_raw) + timedelta(seconds=dur)) <= now_dt
    return False


class ResearchStoreProtocol(Protocol):
    """Contract implemented by SQLite and Supabase Blast Furnace simulator stores."""

    backend_name: str

    def get_yard_stock(self, owner_email: str) -> dict[str, float]: ...

    def collect_material(
        self, owner_email: str, material_id: str, delta_kg: float
    ) -> dict[str, float]: ...

    def get_charging_draft(self, owner_email: str) -> dict[str, Any]: ...

    def save_charging_draft(
        self,
        owner_email: str,
        entries: list[dict[str, Any]],
        process_parameters: dict[str, Any],
    ) -> None: ...

    def create_experiment_configuration(
        self,
        owner_email: str,
        *,
        entries: list[BatchMaterialEntry],
        process_parameters: ProcessParameters,
        deduct_yard_stock: bool = True,
        now_utc: datetime | None = None,
    ) -> ExperimentConfiguration: ...

    def list_experiments(self, owner_email: str, limit: int = 25) -> list[dict[str, Any]]: ...

    def get_experiment(self, owner_email: str, experiment_id: str) -> dict[str, Any] | None: ...

    def start_experiment_session(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        process_summary: dict[str, Any],
        duration_seconds: int = 3600,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]: ...

    def complete_due_sessions(
        self,
        owner_email: str,
        *,
        now_utc: datetime | None = None,
    ) -> list[dict[str, Any]]: ...

    def claim_experiment_reward(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        roll_value: int | None = None,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]: ...

    def list_inventory_items(
        self,
        owner_email: str,
        *,
        rarity_id: str | None = None,
        category: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]: ...

    def get_inventory_item(self, owner_email: str, item_id: str) -> dict[str, Any] | None: ...

    def update_specimen_notes(
        self,
        owner_email: str,
        item_id: str,
        notes: str,
    ) -> dict[str, Any]: ...


class SQLiteResearchStore:
    """File-backed transactional SQLite persistence isolated per authenticated user."""

    backend_name = "sqlite"

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else _DEFAULT_RESEARCH_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS bf_material_stock (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner_email TEXT NOT NULL,
                    material_id TEXT NOT NULL,
                    quantity_kg REAL NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(owner_email, material_id)
                );

                CREATE TABLE IF NOT EXISTS bf_charging_drafts (
                    owner_email TEXT PRIMARY KEY,
                    entries_json TEXT NOT NULL,
                    process_params_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bf_id_sequences (
                    year INTEGER PRIMARY KEY,
                    last_seq INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bf_experiments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_code TEXT NOT NULL UNIQUE,
                    owner_email TEXT NOT NULL,
                    status TEXT NOT NULL,
                    config_json TEXT NOT NULL,
                    process_summary_json TEXT,
                    duration_seconds INTEGER NOT NULL DEFAULT 3600,
                    started_at TEXT,
                    ends_at TEXT,
                    completed_at TEXT,
                    claimed_at TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_bf_experiments_owner
                    ON bf_experiments(owner_email, id DESC);

                CREATE TABLE IF NOT EXISTS bf_item_sequences (
                    year INTEGER PRIMARY KEY,
                    last_seq INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bf_inventory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_code TEXT NOT NULL UNIQUE,
                    experiment_code TEXT NOT NULL UNIQUE,
                    owner_email TEXT NOT NULL,
                    product_id TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    product_category TEXT NOT NULL,
                    rarity_id TEXT NOT NULL,
                    rarity_label TEXT NOT NULL,
                    rarity_roll INTEGER NOT NULL,
                    product_mass_kg REAL NOT NULL,
                    chemical_composition_json TEXT NOT NULL,
                    process_conditions_json TEXT NOT NULL,
                    research_notes TEXT NOT NULL DEFAULT '',
                    acquired_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_bf_inventory_owner
                    ON bf_inventory_items(owner_email, id DESC);
                """
            )
            conn.commit()

    def _ensure_starter_stock_tx(self, conn: sqlite3.Connection, owner: str, now_iso: str) -> dict[str, float]:
        rows = conn.execute(
            "SELECT material_id, quantity_kg FROM bf_material_stock WHERE owner_email = ?",
            (owner,),
        ).fetchall()
        if not rows:
            for spec in RAW_MATERIAL_CATALOG:
                qty = float(DEFAULT_STARTER_YARD_STOCK.get(spec.material_id, 0.0))
                conn.execute(
                    """
                    INSERT OR IGNORE INTO bf_material_stock (owner_email, material_id, quantity_kg, updated_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (owner, spec.material_id, qty, now_iso),
                )
            rows = conn.execute(
                "SELECT material_id, quantity_kg FROM bf_material_stock WHERE owner_email = ?",
                (owner,),
            ).fetchall()

        stock = {spec.material_id: 0.0 for spec in RAW_MATERIAL_CATALOG}
        for row in rows:
            if row["material_id"] in stock:
                stock[row["material_id"]] = round(float(row["quantity_kg"]), 4)
        return stock

    def get_yard_stock(self, owner_email: str) -> dict[str, float]:
        owner = _require_owner_email(owner_email)
        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            stock = self._ensure_starter_stock_tx(conn, owner, now_iso)
            conn.commit()
        return stock

    def collect_material(
        self, owner_email: str, material_id: str, delta_kg: float
    ) -> dict[str, float]:
        owner = _require_owner_email(owner_email)
        clean_delta = validate_material_quantity(
            material_id,
            delta_kg,
            allow_zero=False,
            max_mass_kg=COLLECT_INCREMENT_MAX_KG,
        )
        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            stock = self._ensure_starter_stock_tx(conn, owner, now_iso)
            current = stock.get(material_id, 0.0)
            new_qty = round(current + clean_delta, 4)
            if new_qty > MAX_YARD_STOCK_KG:
                conn.rollback()
                raise MaterialValidationError(
                    f"Yard bunker capacity ({MAX_YARD_STOCK_KG:,.0f} kg) exceeded for {material_id!r}."
                )
            conn.execute(
                """
                INSERT INTO bf_material_stock (owner_email, material_id, quantity_kg, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(owner_email, material_id)
                DO UPDATE SET quantity_kg = excluded.quantity_kg, updated_at = excluded.updated_at
                """,
                (owner, material_id, new_qty, now_iso),
            )
            conn.commit()
            stock[material_id] = new_qty
        return stock

    def get_charging_draft(self, owner_email: str) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT entries_json, process_params_json, updated_at FROM bf_charging_drafts WHERE owner_email = ?",
                (owner,),
            ).fetchone()
        if row is None:
            return {
                "entries": [],
                "process_parameters": ProcessParameters().to_dict(),
                "updated_at": None,
            }
        try:
            entries = json.loads(row["entries_json"])
        except json.JSONDecodeError:
            entries = []
        try:
            proc = json.loads(row["process_params_json"])
        except json.JSONDecodeError:
            proc = ProcessParameters().to_dict()
        return {
            "entries": entries if isinstance(entries, list) else [],
            "process_parameters": proc if isinstance(proc, dict) else ProcessParameters().to_dict(),
            "updated_at": row["updated_at"],
        }

    def save_charging_draft(
        self,
        owner_email: str,
        entries: list[dict[str, Any]],
        process_parameters: dict[str, Any],
    ) -> None:
        owner = _require_owner_email(owner_email)
        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO bf_charging_drafts (owner_email, entries_json, process_params_json, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(owner_email)
                DO UPDATE SET
                    entries_json = excluded.entries_json,
                    process_params_json = excluded.process_params_json,
                    updated_at = excluded.updated_at
                """,
                (owner, json.dumps(entries), json.dumps(process_parameters), now_iso),
            )
            conn.commit()

    def create_experiment_configuration(
        self,
        owner_email: str,
        *,
        entries: list[BatchMaterialEntry],
        process_parameters: ProcessParameters,
        deduct_yard_stock: bool = True,
        now_utc: datetime | None = None,
    ) -> ExperimentConfiguration:
        owner = _require_owner_email(owner_email)
        ts_dt = now_utc or datetime.now(timezone.utc)
        now_iso = ts_dt.isoformat(timespec="seconds")
        year = ts_dt.year

        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            stock = self._ensure_starter_stock_tx(conn, owner, now_iso)
            stock_arg = stock if deduct_yard_stock else None

            seq_row = conn.execute(
                "SELECT last_seq FROM bf_id_sequences WHERE year = ?",
                (year,),
            ).fetchone()
            next_seq = 1 if seq_row is None else int(seq_row["last_seq"]) + 1

            exp_id = format_experiment_id(year, next_seq)
            config = build_experiment_configuration(
                experiment_id=exp_id,
                owner_email=owner,
                entries=entries,
                process_parameters=process_parameters,
                available_stock=stock_arg,
                created_at_utc=now_iso,
            )

            if deduct_yard_stock:
                for entry in config.entries:
                    remaining = round(stock[entry.material_id] - entry.mass_kg, 4)
                    if remaining < -1e-6:
                        conn.rollback()
                        raise ExperimentValidationError(
                            f"Insufficient stock for {entry.material_id!r}."
                        )
                    conn.execute(
                        """
                        UPDATE bf_material_stock
                        SET quantity_kg = ?, updated_at = ?
                        WHERE owner_email = ? AND material_id = ?
                        """,
                        (max(0.0, remaining), now_iso, owner, entry.material_id),
                    )

            conn.execute(
                """
                INSERT INTO bf_id_sequences (year, last_seq)
                VALUES (?, ?)
                ON CONFLICT(year) DO UPDATE SET last_seq = excluded.last_seq
                """,
                (year, next_seq),
            )
            conn.execute(
                """
                INSERT INTO bf_experiments (
                    experiment_code, owner_email, status, config_json,
                    duration_seconds, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    config.experiment_id,
                    owner,
                    config.status,
                    json.dumps(config.to_dict()),
                    3600,
                    now_iso,
                ),
            )
            conn.commit()

        return config

    def list_experiments(self, owner_email: str, limit: int = 25) -> list[dict[str, Any]]:
        owner = _require_owner_email(owner_email)
        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT {_EXPERIMENT_COLUMNS}
                FROM bf_experiments
                WHERE owner_email = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (owner, max(1, int(limit))),
            ).fetchall()
        return [_normalize_experiment_row(row) for row in rows]

    def get_experiment(self, owner_email: str, experiment_id: str) -> dict[str, Any] | None:
        owner = _require_owner_email(owner_email)
        if not EXPERIMENT_ID_RE.match(experiment_id.strip()):
            return None
        with self._connect() as conn:
            row = conn.execute(
                f"""
                SELECT {_EXPERIMENT_COLUMNS}
                FROM bf_experiments
                WHERE owner_email = ? AND experiment_code = ?
                LIMIT 1
                """,
                (owner, experiment_id.strip()),
            ).fetchone()
        if row is None:
            return None
        return _normalize_experiment_row(row)

    def start_experiment_session(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        process_summary: dict[str, Any],
        duration_seconds: int = 3600,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        clean_id = experiment_id.strip()
        if not EXPERIMENT_ID_RE.match(clean_id):
            raise SessionStateError(f"Invalid experiment ID format: {experiment_id!r}.")
        clean_duration = int(duration_seconds)
        if clean_duration < 1:
            raise SessionStateError("Smelting cycle duration must be at least 1 second.")

        now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        started_iso = format_utc_timestamp(now_dt)
        ends_iso = format_utc_timestamp(now_dt + timedelta(seconds=clean_duration))
        summary_json = json.dumps(process_summary or {})

        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            active_row = conn.execute(
                "SELECT experiment_code FROM bf_experiments WHERE owner_email = ? AND status = 'running' LIMIT 1",
                (owner,),
            ).fetchone()
            if active_row is not None:
                conn.rollback()
                raise SessionStateError(
                    f"Blast Furnace 01 is currently running experiment {active_row['experiment_code']}. "
                    "Wait until the active cycle finishes before starting another."
                )

            target_row = conn.execute(
                "SELECT status FROM bf_experiments WHERE owner_email = ? AND experiment_code = ? LIMIT 1",
                (owner, clean_id),
            ).fetchone()
            if target_row is None:
                conn.rollback()
                raise SessionStateError(f"Experiment {clean_id!r} was not found for this researcher account.")
            if str(target_row["status"]).lower() != "configured":
                conn.rollback()
                raise SessionStateError(
                    f"Experiment {clean_id} cannot start from status '{target_row['status']}'."
                )

            cur = conn.execute(
                """
                UPDATE bf_experiments
                SET status = 'running',
                    process_summary_json = ?,
                    duration_seconds = ?,
                    started_at = ?,
                    ends_at = ?,
                    completed_at = NULL
                WHERE owner_email = ? AND experiment_code = ? AND status = 'configured'
                """,
                (summary_json, clean_duration, started_iso, ends_iso, owner, clean_id),
            )
            if cur.rowcount != 1:
                conn.rollback()
                raise SessionStateError(f"Concurrent modification detected when starting {clean_id}.")

            updated_row = conn.execute(
                f"""
                SELECT {_EXPERIMENT_COLUMNS}
                FROM bf_experiments
                WHERE owner_email = ? AND experiment_code = ?
                LIMIT 1
                """,
                (owner, clean_id),
            ).fetchone()
            conn.commit()

        return _normalize_experiment_row(updated_row)

    def complete_due_sessions(
        self,
        owner_email: str,
        *,
        now_utc: datetime | None = None,
    ) -> list[dict[str, Any]]:
        owner = _require_owner_email(owner_email)
        now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        now_iso = format_utc_timestamp(now_dt)
        completed: list[dict[str, Any]] = []

        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            running_rows = conn.execute(
                f"""
                SELECT {_EXPERIMENT_COLUMNS}
                FROM bf_experiments
                WHERE owner_email = ? AND status = 'running'
                ORDER BY id ASC
                """,
                (owner,),
            ).fetchall()

            for row in running_rows:
                if not _is_session_due(row, now_dt):
                    continue
                code = row["experiment_code"]
                cur = conn.execute(
                    """
                    UPDATE bf_experiments
                    SET status = 'completed',
                        completed_at = ?
                    WHERE owner_email = ? AND experiment_code = ? AND status = 'running'
                    """,
                    (now_iso, owner, code),
                )
                if cur.rowcount == 1:
                    updated_row = conn.execute(
                        f"""
                        SELECT {_EXPERIMENT_COLUMNS}
                        FROM bf_experiments
                        WHERE owner_email = ? AND experiment_code = ?
                        LIMIT 1
                        """,
                        (owner, code),
                    ).fetchone()
                    if updated_row is not None:
                        completed.append(_normalize_experiment_row(updated_row))
            conn.commit()

        return completed

    def claim_experiment_reward(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        roll_value: int | None = None,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        clean_id = experiment_id.strip()
        if not EXPERIMENT_ID_RE.match(clean_id):
            raise SessionStateError(f"Invalid experiment ID format: {experiment_id!r}.")

        now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        now_iso = format_utc_timestamp(now_dt)
        year = now_dt.year

        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            exp_row = conn.execute(
                f"""
                SELECT {_EXPERIMENT_COLUMNS}
                FROM bf_experiments
                WHERE owner_email = ? AND experiment_code = ?
                LIMIT 1
                """,
                (owner, clean_id),
            ).fetchone()
            if exp_row is None:
                conn.rollback()
                raise SessionStateError(f"Experiment {clean_id!r} was not found for this account.")
            status = str(exp_row["status"]).lower()
            if status == "claimed":
                conn.rollback()
                raise SessionStateError(f"Experiment {clean_id} has already been claimed.")
            if status != "completed":
                conn.rollback()
                raise SessionStateError(
                    f"Experiment {clean_id} cannot be claimed while status is '{status}'."
                )

            existing_item = conn.execute(
                "SELECT item_code FROM bf_inventory_items WHERE experiment_code = ? LIMIT 1",
                (clean_id,),
            ).fetchone()
            if existing_item is not None:
                conn.rollback()
                raise SessionStateError(
                    f"Experiment {clean_id} already produced specimen {existing_item['item_code']}."
                )

            seq_row = conn.execute(
                "SELECT last_seq FROM bf_item_sequences WHERE year = ?",
                (year,),
            ).fetchone()
            next_seq = (int(seq_row["last_seq"]) + 1) if seq_row else 1
            item_code = format_item_id(year, next_seq)

            norm_exp = _normalize_experiment_row(exp_row)
            rarity_roll = roll_rarity(roll_value=roll_value)
            product = synthesize_collectible_product(
                item_id=item_code,
                owner_email=owner,
                experiment=norm_exp,
                rarity_roll=rarity_roll,
                acquired_at=now_iso,
            )

            conn.execute(
                """
                INSERT INTO bf_item_sequences (year, last_seq)
                VALUES (?, ?)
                ON CONFLICT(year) DO UPDATE SET last_seq = excluded.last_seq
                """,
                (year, next_seq),
            )
            conn.execute(
                """
                INSERT INTO bf_inventory_items (
                    item_code, experiment_code, owner_email, product_id, product_name,
                    product_category, rarity_id, rarity_label, rarity_roll, product_mass_kg,
                    chemical_composition_json, process_conditions_json, research_notes, acquired_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    product["item_id"],
                    product["experiment_id"],
                    owner,
                    product["product_id"],
                    product["product_name"],
                    product["product_category"],
                    product["rarity_id"],
                    product["rarity"],
                    product["rarity_roll"],
                    product["product_mass_kg"],
                    json.dumps(product["chemical_composition"]),
                    json.dumps(product["process_conditions"]),
                    "",
                    now_iso,
                ),
            )
            cur = conn.execute(
                """
                UPDATE bf_experiments
                SET status = 'claimed', claimed_at = ?
                WHERE owner_email = ? AND experiment_code = ? AND status = 'completed'
                """,
                (now_iso, owner, clean_id),
            )
            if cur.rowcount != 1:
                conn.rollback()
                raise SessionStateError(f"Concurrent claim conflict on experiment {clean_id}.")
            conn.commit()

        return product

    def list_inventory_items(
        self,
        owner_email: str,
        *,
        rarity_id: str | None = None,
        category: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        owner = _require_owner_email(owner_email)
        clauses = ["owner_email = ?"]
        params: list[Any] = [owner]
        clean_rarity = str(rarity_id or "").strip().lower()
        clean_cat = str(category or "").strip().lower()
        if clean_rarity and clean_rarity != "all":
            clauses.append("lower(rarity_id) = ?")
            params.append(clean_rarity)
        if clean_cat and clean_cat != "all":
            clauses.append("lower(product_category) = ?")
            params.append(clean_cat)
        params.append(max(1, int(limit)))

        where_sql = " AND ".join(clauses)
        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT {_INVENTORY_COLUMNS}
                FROM bf_inventory_items
                WHERE {where_sql}
                ORDER BY id DESC
                LIMIT ?
                """,
                tuple(params),
            ).fetchall()
        return [_normalize_inventory_row(row) for row in rows]

    def get_inventory_item(self, owner_email: str, item_id: str) -> dict[str, Any] | None:
        owner = _require_owner_email(owner_email)
        clean_item = item_id.strip()
        if not ITEM_ID_RE.match(clean_item):
            return None
        with self._connect() as conn:
            row = conn.execute(
                f"""
                SELECT {_INVENTORY_COLUMNS}
                FROM bf_inventory_items
                WHERE owner_email = ? AND item_code = ?
                LIMIT 1
                """,
                (owner, clean_item),
            ).fetchone()
        return _normalize_inventory_row(row) if row is not None else None

    def update_specimen_notes(
        self,
        owner_email: str,
        item_id: str,
        notes: str,
    ) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        clean_item = item_id.strip()
        if not ITEM_ID_RE.match(clean_item):
            raise SessionStateError(f"Invalid specimen ID format: {item_id!r}.")
        clean_notes = validate_research_notes(notes)

        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute(
                """
                UPDATE bf_inventory_items
                SET research_notes = ?
                WHERE owner_email = ? AND item_code = ?
                """,
                (clean_notes, owner, clean_item),
            )
            if cur.rowcount != 1:
                conn.rollback()
                raise SessionStateError(
                    f"Specimen {clean_item!r} was not found in this researcher's inventory."
                )
            row = conn.execute(
                f"""
                SELECT {_INVENTORY_COLUMNS}
                FROM bf_inventory_items
                WHERE owner_email = ? AND item_code = ?
                LIMIT 1
                """,
                (owner, clean_item),
            ).fetchone()
            conn.commit()
        return _normalize_inventory_row(row)


class SupabaseResearchStore:
    """Supabase PostgREST backend for persistent per-user research simulator storage."""

    backend_name = "supabase"

    def __init__(
        self,
        *,
        url: str,
        api_key: str,
        timeout_s: float = 10.0,
    ) -> None:
        clean_url = url.strip().rstrip("/")
        clean_key = api_key.strip()
        if not clean_url.startswith("http") or not clean_key:
            raise ResearchStorageError("Invalid Supabase URL or API key configuration.")
        self.rest_root = f"{clean_url}/rest/v1"
        self.api_key = clean_key
        self.timeout_s = timeout_s

    def _headers(self, *, prefer: str | None = None) -> dict[str, str]:
        headers = {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if prefer:
            headers["Prefer"] = prefer
        return headers

    def _endpoint(self, table: str) -> str:
        return f"{self.rest_root}/{table}"

    def _get(self, table: str, params: dict[str, str]) -> list[dict[str, Any]]:
        try:
            resp = requests.get(
                self._endpoint(table),
                headers=self._headers(),
                params=params,
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise ResearchStorageError("Unable to reach cloud research database.") from exc
        if resp.status_code >= 400:
            raise ResearchStorageError(
                f"Cloud database query on {table} failed (HTTP {resp.status_code})."
            )
        data = resp.json()
        return list(data) if isinstance(data, list) else []

    def get_yard_stock(self, owner_email: str) -> dict[str, float]:
        owner = _require_owner_email(owner_email)
        rows = self._get(
            "bf_material_stock",
            {"owner_email": f"eq.{owner}", "select": "material_id,quantity_kg"},
        )
        if not rows:
            now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
            seed_rows = [
                {
                    "owner_email": owner,
                    "material_id": spec.material_id,
                    "quantity_kg": float(DEFAULT_STARTER_YARD_STOCK.get(spec.material_id, 0.0)),
                    "updated_at": now_iso,
                }
                for spec in RAW_MATERIAL_CATALOG
            ]
            try:
                resp = requests.post(
                    self._endpoint("bf_material_stock"),
                    headers=self._headers(prefer="resolution=ignore-duplicates,return=representation"),
                    params={"on_conflict": "owner_email,material_id"},
                    json=seed_rows,
                    timeout=self.timeout_s,
                )
                if resp.status_code >= 400:
                    raise ResearchStorageError(
                        f"Cloud stock seed failed (HTTP {resp.status_code})."
                    )
            except requests.RequestException as exc:
                raise ResearchStorageError("Unable to initialize cloud material stock.") from exc
            rows = self._get(
                "bf_material_stock",
                {"owner_email": f"eq.{owner}", "select": "material_id,quantity_kg"},
            )

        stock = {spec.material_id: 0.0 for spec in RAW_MATERIAL_CATALOG}
        for r in rows:
            m_id = str(r.get("material_id", ""))
            if m_id in stock:
                stock[m_id] = round(float(r.get("quantity_kg", 0.0)), 4)
        return stock

    def collect_material(
        self, owner_email: str, material_id: str, delta_kg: float
    ) -> dict[str, float]:
        owner = _require_owner_email(owner_email)
        clean_delta = validate_material_quantity(
            material_id,
            delta_kg,
            allow_zero=False,
            max_mass_kg=COLLECT_INCREMENT_MAX_KG,
        )
        stock = self.get_yard_stock(owner)
        new_qty = round(stock.get(material_id, 0.0) + clean_delta, 4)
        if new_qty > MAX_YARD_STOCK_KG:
            raise MaterialValidationError(
                f"Yard bunker capacity ({MAX_YARD_STOCK_KG:,.0f} kg) exceeded for {material_id!r}."
            )
        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            resp = requests.patch(
                self._endpoint("bf_material_stock"),
                headers=self._headers(prefer="return=representation"),
                params={"owner_email": f"eq.{owner}", "material_id": f"eq.{material_id}"},
                json={"quantity_kg": new_qty, "updated_at": now_iso},
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise ResearchStorageError("Unable to update cloud material stock.") from exc
        if resp.status_code >= 400:
            raise ResearchStorageError(f"Cloud stock update failed (HTTP {resp.status_code}).")
        stock[material_id] = new_qty
        return stock

    def get_charging_draft(self, owner_email: str) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        rows = self._get(
            "bf_charging_drafts",
            {
                "owner_email": f"eq.{owner}",
                "select": "entries_json,process_params_json,updated_at",
                "limit": "1",
            },
        )
        if not rows:
            return {
                "entries": [],
                "process_parameters": ProcessParameters().to_dict(),
                "updated_at": None,
            }
        row = rows[0]
        entries = row.get("entries_json")
        proc = row.get("process_params_json")
        if isinstance(entries, str):
            entries = json.loads(entries)
        if isinstance(proc, str):
            proc = json.loads(proc)
        return {
            "entries": entries if isinstance(entries, list) else [],
            "process_parameters": proc if isinstance(proc, dict) else ProcessParameters().to_dict(),
            "updated_at": row.get("updated_at"),
        }

    def save_charging_draft(
        self,
        owner_email: str,
        entries: list[dict[str, Any]],
        process_parameters: dict[str, Any],
    ) -> None:
        owner = _require_owner_email(owner_email)
        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = {
            "owner_email": owner,
            "entries_json": entries,
            "process_params_json": process_parameters,
            "updated_at": now_iso,
        }
        try:
            resp = requests.post(
                self._endpoint("bf_charging_drafts"),
                headers=self._headers(prefer="resolution=merge-duplicates"),
                params={"on_conflict": "owner_email"},
                json=payload,
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise ResearchStorageError("Unable to save cloud charging draft.") from exc
        if resp.status_code >= 400:
            raise ResearchStorageError(f"Cloud charging draft save failed (HTTP {resp.status_code}).")

    def create_experiment_configuration(
        self,
        owner_email: str,
        *,
        entries: list[BatchMaterialEntry],
        process_parameters: ProcessParameters,
        deduct_yard_stock: bool = True,
        now_utc: datetime | None = None,
    ) -> ExperimentConfiguration:
        owner = _require_owner_email(owner_email)
        ts_dt = now_utc or datetime.now(timezone.utc)
        now_iso = ts_dt.isoformat(timespec="seconds")
        year = ts_dt.year

        stock = self.get_yard_stock(owner)
        stock_arg = stock if deduct_yard_stock else None

        # Validate batch and parameters first before any allocation or deduction
        prefix = f"BF-{year:04d}-"
        for _attempt in range(5):
            latest_rows = self._get(
                "bf_experiments",
                {
                    "experiment_code": f"like.{prefix}*",
                    "select": "experiment_code",
                    "order": "experiment_code.desc",
                    "limit": "1",
                },
            )
            next_seq = 1
            if latest_rows:
                code = str(latest_rows[0].get("experiment_code", ""))
                if code.startswith(prefix):
                    try:
                        next_seq = int(code.split("-")[-1]) + 1
                    except ValueError:
                        next_seq = 1
            exp_id = format_experiment_id(year, next_seq)
            config = build_experiment_configuration(
                experiment_id=exp_id,
                owner_email=owner,
                entries=entries,
                process_parameters=process_parameters,
                available_stock=stock_arg,
                created_at_utc=now_iso,
            )

            try:
                resp = requests.post(
                    self._endpoint("bf_experiments"),
                    headers=self._headers(prefer="return=representation"),
                    json={
                        "experiment_code": config.experiment_id,
                        "owner_email": owner,
                        "status": config.status,
                        "config_json": config.to_dict(),
                        "duration_seconds": 3600,
                        "created_at": now_iso,
                    },
                    timeout=self.timeout_s,
                )
            except requests.RequestException as exc:
                raise ResearchStorageError("Unable to persist experiment configuration.") from exc

            if resp.status_code == 409 or "23505" in resp.text:
                continue
            if resp.status_code >= 400:
                raise ResearchStorageError(f"Cloud experiment save failed (HTTP {resp.status_code}).")

            if deduct_yard_stock:
                for entry in config.entries:
                    remaining = max(0.0, round(stock[entry.material_id] - entry.mass_kg, 4))
                    requests.patch(
                        self._endpoint("bf_material_stock"),
                        headers=self._headers(),
                        params={"owner_email": f"eq.{owner}", "material_id": f"eq.{entry.material_id}"},
                        json={"quantity_kg": remaining, "updated_at": now_iso},
                        timeout=self.timeout_s,
                    )
            return config

        raise ResearchStorageError("Unable to allocate unique experiment ID after retries.")

    def list_experiments(self, owner_email: str, limit: int = 25) -> list[dict[str, Any]]:
        owner = _require_owner_email(owner_email)
        rows = self._get(
            "bf_experiments",
            {
                "owner_email": f"eq.{owner}",
                "select": _SUPABASE_EXPERIMENT_SELECT,
                "order": "id.desc",
                "limit": str(max(1, int(limit))),
            },
        )
        return [_normalize_experiment_row(row) for row in rows]

    def get_experiment(self, owner_email: str, experiment_id: str) -> dict[str, Any] | None:
        owner = _require_owner_email(owner_email)
        if not EXPERIMENT_ID_RE.match(experiment_id.strip()):
            return None
        rows = self._get(
            "bf_experiments",
            {
                "owner_email": f"eq.{owner}",
                "experiment_code": f"eq.{experiment_id.strip()}",
                "select": _SUPABASE_EXPERIMENT_SELECT,
                "limit": "1",
            },
        )
        if not rows:
            return None
        return _normalize_experiment_row(rows[0])

    def start_experiment_session(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        process_summary: dict[str, Any],
        duration_seconds: int = 3600,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        clean_id = experiment_id.strip()
        if not EXPERIMENT_ID_RE.match(clean_id):
            raise SessionStateError(f"Invalid experiment ID format: {experiment_id!r}.")
        clean_duration = int(duration_seconds)
        if clean_duration < 1:
            raise SessionStateError("Smelting cycle duration must be at least 1 second.")

        active_rows = self._get(
            "bf_experiments",
            {
                "owner_email": f"eq.{owner}",
                "status": "eq.running",
                "select": "experiment_code",
                "limit": "1",
            },
        )
        if active_rows:
            raise SessionStateError(
                f"Blast Furnace 01 is currently running experiment {active_rows[0]['experiment_code']}. "
                "Wait until the active cycle finishes before starting another."
            )

        existing = self.get_experiment(owner, clean_id)
        if existing is None:
            raise SessionStateError(f"Experiment {clean_id!r} was not found for this researcher account.")
        if str(existing.get("status", "")).lower() != "configured":
            raise SessionStateError(
                f"Experiment {clean_id} cannot start from status '{existing.get('status')}'."
            )

        now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        started_iso = format_utc_timestamp(now_dt)
        ends_iso = format_utc_timestamp(now_dt + timedelta(seconds=clean_duration))

        try:
            resp = requests.patch(
                self._endpoint("bf_experiments"),
                headers=self._headers(prefer="return=representation"),
                params={
                    "owner_email": f"eq.{owner}",
                    "experiment_code": f"eq.{clean_id}",
                    "status": "eq.configured",
                },
                json={
                    "status": "running",
                    "process_summary_json": json.dumps(process_summary or {}),
                    "duration_seconds": clean_duration,
                    "started_at": started_iso,
                    "ends_at": ends_iso,
                    "completed_at": None,
                },
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise ResearchStorageError("Unable to start smelting session in cloud backend.") from exc

        if resp.status_code >= 400:
            raise ResearchStorageError(f"Cloud session start failed (HTTP {resp.status_code}).")
        patched = resp.json() if resp.text else []
        if not isinstance(patched, list) or len(patched) != 1:
            raise SessionStateError(f"Concurrent modification detected when starting {clean_id}.")
        return _normalize_experiment_row(patched[0])

    def complete_due_sessions(
        self,
        owner_email: str,
        *,
        now_utc: datetime | None = None,
    ) -> list[dict[str, Any]]:
        owner = _require_owner_email(owner_email)
        now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        now_iso = format_utc_timestamp(now_dt)
        running_rows = self._get(
            "bf_experiments",
            {
                "owner_email": f"eq.{owner}",
                "status": "eq.running",
                "select": _SUPABASE_EXPERIMENT_SELECT,
                "order": "id.asc",
            },
        )
        completed: list[dict[str, Any]] = []
        for row in running_rows:
            if not _is_session_due(row, now_dt):
                continue
            code = str(row.get("experiment_code", ""))
            try:
                resp = requests.patch(
                    self._endpoint("bf_experiments"),
                    headers=self._headers(prefer="return=representation"),
                    params={
                        "owner_email": f"eq.{owner}",
                        "experiment_code": f"eq.{code}",
                        "status": "eq.running",
                    },
                    json={"status": "completed", "completed_at": now_iso},
                    timeout=self.timeout_s,
                )
            except requests.RequestException as exc:
                raise ResearchStorageError("Unable to finalize due smelting session in cloud backend.") from exc
            if resp.status_code >= 400:
                raise ResearchStorageError(f"Cloud session completion failed (HTTP {resp.status_code}).")
            patched = resp.json() if resp.text else []
            if isinstance(patched, list) and len(patched) == 1:
                completed.append(_normalize_experiment_row(patched[0]))
        return completed

    def claim_experiment_reward(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        roll_value: int | None = None,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        clean_id = experiment_id.strip()
        if not EXPERIMENT_ID_RE.match(clean_id):
            raise SessionStateError(f"Invalid experiment ID format: {experiment_id!r}.")

        exp = self.get_experiment(owner, clean_id)
        if exp is None:
            raise SessionStateError(f"Experiment {clean_id!r} was not found for this account.")
        status = str(exp.get("status", "")).lower()
        if status == "claimed":
            raise SessionStateError(f"Experiment {clean_id} has already been claimed.")
        if status != "completed":
            raise SessionStateError(f"Experiment {clean_id} cannot be claimed while status is '{status}'.")

        now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        now_iso = format_utc_timestamp(now_dt)
        year = now_dt.year

        try:
            claim_resp = requests.patch(
                self._endpoint("bf_experiments"),
                headers=self._headers(prefer="return=representation"),
                params={
                    "owner_email": f"eq.{owner}",
                    "experiment_code": f"eq.{clean_id}",
                    "status": "eq.completed",
                },
                json={"status": "claimed", "claimed_at": now_iso},
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise ResearchStorageError("Unable to claim experiment in cloud backend.") from exc

        if claim_resp.status_code >= 400:
            raise ResearchStorageError(f"Cloud claim lock failed (HTTP {claim_resp.status_code}).")
        patched = claim_resp.json() if claim_resp.text else []
        if not isinstance(patched, list) or len(patched) != 1:
            raise SessionStateError(f"Experiment {clean_id} has already been claimed or changed state.")

        rarity_roll = roll_rarity(roll_value=roll_value)
        prefix = f"ITM-{year:04d}-"
        for _attempt in range(5):
            latest_rows = self._get(
                "bf_inventory_items",
                {
                    "item_code": f"like.{prefix}*",
                    "select": "item_code",
                    "order": "item_code.desc",
                    "limit": "1",
                },
            )
            next_seq = 1
            if latest_rows:
                code = str(latest_rows[0].get("item_code", ""))
                if code.startswith(prefix):
                    try:
                        next_seq = int(code.split("-")[-1]) + 1
                    except ValueError:
                        next_seq = 1
            item_code = format_item_id(year, next_seq)
            product = synthesize_collectible_product(
                item_id=item_code,
                owner_email=owner,
                experiment=exp,
                rarity_roll=rarity_roll,
                acquired_at=now_iso,
            )
            try:
                ins_resp = requests.post(
                    self._endpoint("bf_inventory_items"),
                    headers=self._headers(prefer="return=representation"),
                    json={
                        "item_code": product["item_id"],
                        "experiment_code": product["experiment_id"],
                        "owner_email": owner,
                        "product_id": product["product_id"],
                        "product_name": product["product_name"],
                        "product_category": product["product_category"],
                        "rarity_id": product["rarity_id"],
                        "rarity_label": product["rarity"],
                        "rarity_roll": product["rarity_roll"],
                        "product_mass_kg": product["product_mass_kg"],
                        "chemical_composition_json": product["chemical_composition"],
                        "process_conditions_json": product["process_conditions"],
                        "research_notes": "",
                        "acquired_at": now_iso,
                    },
                    timeout=self.timeout_s,
                )
            except requests.RequestException as exc:
                raise ResearchStorageError("Unable to persist claimed specimen in cloud backend.") from exc

            if ins_resp.status_code == 409 or "23505" in ins_resp.text:
                if "experiment_code" in ins_resp.text:
                    raise SessionStateError(f"Experiment {clean_id} already has a claimed specimen.")
                continue
            if ins_resp.status_code >= 400:
                raise ResearchStorageError(f"Cloud inventory save failed (HTTP {ins_resp.status_code}).")
            created_rows = ins_resp.json() if ins_resp.text else []
            if isinstance(created_rows, list) and created_rows:
                return _normalize_inventory_row(created_rows[0])
            return product

        raise ResearchStorageError("Unable to allocate unique specimen ID after retries.")

    def list_inventory_items(
        self,
        owner_email: str,
        *,
        rarity_id: str | None = None,
        category: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        owner = _require_owner_email(owner_email)
        params: dict[str, str] = {
            "owner_email": f"eq.{owner}",
            "select": _SUPABASE_INVENTORY_SELECT,
            "order": "id.desc",
            "limit": str(max(1, int(limit))),
        }
        clean_rarity = str(rarity_id or "").strip().lower()
        clean_cat = str(category or "").strip().lower()
        if clean_rarity and clean_rarity != "all":
            params["rarity_id"] = f"eq.{clean_rarity}"
        if clean_cat and clean_cat != "all":
            params["product_category"] = f"eq.{clean_cat}"
        rows = self._get("bf_inventory_items", params)
        return [_normalize_inventory_row(row) for row in rows]

    def get_inventory_item(self, owner_email: str, item_id: str) -> dict[str, Any] | None:
        owner = _require_owner_email(owner_email)
        clean_item = item_id.strip()
        if not ITEM_ID_RE.match(clean_item):
            return None
        rows = self._get(
            "bf_inventory_items",
            {
                "owner_email": f"eq.{owner}",
                "item_code": f"eq.{clean_item}",
                "select": _SUPABASE_INVENTORY_SELECT,
                "limit": "1",
            },
        )
        return _normalize_inventory_row(rows[0]) if rows else None

    def update_specimen_notes(
        self,
        owner_email: str,
        item_id: str,
        notes: str,
    ) -> dict[str, Any]:
        owner = _require_owner_email(owner_email)
        clean_item = item_id.strip()
        if not ITEM_ID_RE.match(clean_item):
            raise SessionStateError(f"Invalid specimen ID format: {item_id!r}.")
        clean_notes = validate_research_notes(notes)

        try:
            resp = requests.patch(
                self._endpoint("bf_inventory_items"),
                headers=self._headers(prefer="return=representation"),
                params={
                    "owner_email": f"eq.{owner}",
                    "item_code": f"eq.{clean_item}",
                },
                json={"research_notes": clean_notes},
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise ResearchStorageError("Unable to update specimen notes in cloud backend.") from exc

        if resp.status_code >= 400:
            raise ResearchStorageError(f"Cloud notes update failed (HTTP {resp.status_code}).")
        updated = resp.json() if resp.text else []
        if not isinstance(updated, list) or len(updated) != 1:
            raise SessionStateError(
                f"Specimen {clean_item!r} was not found in this researcher's inventory."
            )
        return _normalize_inventory_row(updated[0])


def build_research_store(
    *,
    secrets: Mapping[str, Any] | Any | None = None,
    db_path: str | Path | None = None,
) -> ResearchStoreProtocol:
    """Return SupabaseResearchStore when Supabase credentials exist, else SQLiteResearchStore."""
    sb_cfg = _extract_supabase_config(secrets)
    if sb_cfg is not None:
        sb_url, sb_key, _ = sb_cfg
        return SupabaseResearchStore(url=sb_url, api_key=sb_key)

    env_db = os.environ.get("THERMOFORGE_RESEARCH_DB_PATH")
    return SQLiteResearchStore(db_path or env_db or _DEFAULT_RESEARCH_DB_PATH)
