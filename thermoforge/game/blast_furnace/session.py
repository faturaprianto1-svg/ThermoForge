"""Server-authoritative 60-minute persistent blast furnace session lifecycle engine."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from thermoforge.game.blast_furnace.smelting import (
    DEFAULT_SMELTING_DURATION_SECONDS,
    SessionStateError,
    compute_smelting_snapshot,
    evaluate_smelting_process,
)
from thermoforge.game.blast_furnace.store import ResearchStoreProtocol


class SmeltingSessionService:
    """Authoritative lifecycle controller for Blast Furnace 3D smelting runs."""

    def __init__(self, store: ResearchStoreProtocol) -> None:
        self.store = store

    def sync_and_complete_sessions(
        self,
        owner_email: str,
        *,
        now_utc: datetime | None = None,
    ) -> list[dict[str, Any]]:
        """Transition any expired 'running' sessions atomically on the persistence backend."""
        effective_now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        return self.store.complete_due_sessions(owner_email, now_utc=effective_now)

    def start_experiment_session(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        duration_seconds: int = DEFAULT_SMELTING_DURATION_SECONDS,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        """Compute process estimates, persist server UTC timestamps, and ignite smelting."""
        clean_duration = int(duration_seconds)
        if clean_duration < 1:
            raise SessionStateError("Smelting cycle duration must be at least 1 second.")

        effective_now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        self.sync_and_complete_sessions(owner_email, now_utc=effective_now)

        exp = self.store.get_experiment(owner_email, experiment_id)
        if exp is None:
            raise SessionStateError(f"Experiment {experiment_id!r} was not found for this account.")
        if str(exp.get("status", "")).lower() != "configured":
            raise SessionStateError(
                f"Experiment {exp['experiment_id']} cannot start from status '{exp.get('status')}'."
            )

        process_summary = evaluate_smelting_process(exp.get("config") or {})
        updated = self.store.start_experiment_session(
            owner_email,
            exp["experiment_id"],
            process_summary=process_summary,
            duration_seconds=clean_duration,
            now_utc=effective_now,
        )
        snapshot = compute_smelting_snapshot(updated, now_utc=effective_now)
        return {
            **updated,
            "snapshot": snapshot,
        }

    def get_experiment_snapshot(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        now_utc: datetime | None = None,
    ) -> dict[str, Any] | None:
        """Synchronize overdue runs and return an experiment plus authoritative snapshot."""
        effective_now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        self.sync_and_complete_sessions(owner_email, now_utc=effective_now)
        exp = self.store.get_experiment(owner_email, experiment_id)
        if exp is None:
            return None
        return {
            "experiment": exp,
            "snapshot": compute_smelting_snapshot(exp, now_utc=effective_now),
        }

    def sync_user_sessions(
        self,
        owner_email: str,
        *,
        limit: int = 25,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        """Synchronize overdue runs and summarize active, configured, and completed experiments."""
        effective_now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        newly_completed = self.sync_and_complete_sessions(owner_email, now_utc=effective_now)
        experiments = self.store.list_experiments(owner_email, limit=limit)

        active_experiment = next(
            (exp for exp in experiments if str(exp.get("status", "")).lower() == "running"),
            None,
        )
        configured_experiments = [
            exp for exp in experiments if str(exp.get("status", "")).lower() == "configured"
        ]
        completed_experiments = [
            exp
            for exp in experiments
            if str(exp.get("status", "")).lower() in {"completed", "claimed"}
        ]
        unclaimed_completed_experiments = [
            exp
            for exp in experiments
            if str(exp.get("status", "")).lower() == "completed"
        ]

        if active_experiment is not None:
            active_snapshot = compute_smelting_snapshot(active_experiment, now_utc=effective_now)
            display_visual = dict(active_snapshot["visual_state"])
        elif newly_completed:
            active_snapshot = compute_smelting_snapshot(newly_completed[0], now_utc=effective_now)
            display_visual = dict(active_snapshot["visual_state"])
        elif completed_experiments:
            active_snapshot = compute_smelting_snapshot(completed_experiments[0], now_utc=effective_now)
            display_visual = dict(active_snapshot["visual_state"])
        elif configured_experiments:
            active_snapshot = compute_smelting_snapshot(configured_experiments[0], now_utc=effective_now)
            display_visual = dict(active_snapshot["visual_state"])
        else:
            active_snapshot = None
            display_visual = {
                "active_mode": "standby",
                "stage_index": 0,
                "stage_code": "STANDBY",
                "stage_label": "Standby (No Batch Running)",
                "progress_pct": 0.0,
                "remaining_mmss": "60:00",
                "indicative_temp_c": 25.0,
                "show_burden": True,
                "burden_speed_mul": 0.0,
                "rotate_chute": False,
                "bell_pulse": False,
                "show_blast": False,
                "blast_speed_mul": 0.0,
                "show_gas": False,
                "gas_speed_mul": 0.0,
                "show_reduction_band": False,
                "reduction_intensity": 0.0,
                "show_drip": False,
                "show_tap": False,
                "glow_intensity": 0.35,
                "hearth_light_intensity": 0.9,
            }

        return {
            "newly_completed": newly_completed,
            "experiments": experiments,
            "configured_experiments": configured_experiments,
            "completed_experiments": completed_experiments,
            "unclaimed_completed_experiments": unclaimed_completed_experiments,
            "active_experiment": active_experiment,
            "active_snapshot": active_snapshot,
            "display_visual": display_visual,
            "server_now_utc": effective_now.isoformat(timespec="seconds"),
        }

    def claim_completed_experiment(
        self,
        owner_email: str,
        experiment_id: str,
        *,
        now_utc: datetime | None = None,
        roll_value: int | None = None,
    ) -> dict[str, Any]:
        """Synchronize overdue cycles and atomically claim one completed specimen."""
        effective_now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        self.sync_and_complete_sessions(owner_email, now_utc=effective_now)
        return self.store.claim_experiment_reward(
            owner_email,
            experiment_id,
            roll_value=roll_value,
            now_utc=effective_now,
        )


__all__ = [
    "SessionStateError",
    "SmeltingSessionService",
]
