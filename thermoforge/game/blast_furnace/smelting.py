"""Five-stage blast furnace smelting process definitions, visual coupling, and calculations.

Separates deterministic engineering estimates (leveraging ThermoForge's thermodynamic
and furnace balance solvers where inputs fall inside calibrated envelopes) from Phase 4
product rarity/reward mechanics. The default 60-minute real-time experiment cycle
(3,600 s) is explicitly modeled as a research-simulator operational cadence rather than
industrial burden residence time.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from thermoforge.game.blast_furnace.materials import RAW_MATERIALS_BY_ID
from thermoforge.game.blast_furnace.recipes import ExperimentValidationError
from thermoforge.thermodynamics.furnace_balance import (
    BlastFurnaceBalanceInput,
    FurnaceBalanceError,
    compute_blast_furnace_balance,
)
from thermoforge.thermodynamics.operating_model import (
    BlastFurnaceOperatingScenario,
    evaluate_operating_scenario,
)

DEFAULT_SMELTING_DURATION_SECONDS = 3600


class SessionStateError(ExperimentValidationError):
    """Raised when a smelting session transition violates furnace lock or state rules."""

# Conservative simplified reference Fe factor used ONLY when commercial feed grade
# is "Unspecified" in the catalog; always surfaced explicitly in assumptions.
_UNSPECIFIED_COMMERCIAL_FE_FACTOR = 0.55
_CACO3_TO_CAO_FACTOR = 56.077 / 100.086


@dataclass(frozen=True)
class SmeltingStageSpec:
    """Immutable definition for one sequential blast furnace smelting stage."""

    index: int
    code: str
    title: str
    start_fraction: float
    end_fraction: float
    temp_start_c: float
    temp_end_c: float
    process_focus: str
    zone_description: str
    visual_state: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "code": self.code,
            "title": self.title,
            "start_fraction": self.start_fraction,
            "end_fraction": self.end_fraction,
            "temp_start_c": self.temp_start_c,
            "temp_end_c": self.temp_end_c,
            "process_focus": self.process_focus,
            "zone_description": self.zone_description,
            "visual_state": dict(self.visual_state),
        }


SMELTING_STAGES: tuple[SmeltingStageSpec, ...] = (
    SmeltingStageSpec(
        index=1,
        code="CHARGING",
        title="Stage 1 - Charging",
        start_fraction=0.00,
        end_fraction=0.12,
        temp_start_c=220.0,
        temp_end_c=620.0,
        process_focus="Throat Charging, Bell Seal & Upper Burden Layering",
        zone_description=(
            "Iron-bearing ore, reducing agent, and flux enter via the top hopper "
            "and rotating distribution chute, forming layered burden beds in the throat."
        ),
        visual_state={
            "stage_index": 1,
            "stage_code": "CHARGING",
            "show_burden": True,
            "burden_speed_mul": 1.25,
            "rotate_chute": True,
            "bell_pulse": True,
            "show_blast": False,
            "blast_speed_mul": 0.0,
            "show_gas": True,
            "gas_speed_mul": 0.45,
            "show_reduction_band": False,
            "reduction_intensity": 0.0,
            "show_drip": False,
            "show_tap": False,
            "glow_intensity": 0.55,
            "hearth_light_intensity": 1.1,
        },
    ),
    SmeltingStageSpec(
        index=2,
        code="PREHEATING",
        title="Stage 2 - Preheating",
        start_fraction=0.12,
        end_fraction=0.30,
        temp_start_c=620.0,
        temp_end_c=1020.0,
        process_focus="Counter-Current Moisture Evaporation, Preheat & Hot Blast Ignition",
        zone_description=(
            "Preheated oxygen-enriched air enters through 12 radial tuyeres while rising "
            "stack gas heats descending burden and drives bound moisture removal."
        ),
        visual_state={
            "stage_index": 2,
            "stage_code": "PREHEATING",
            "show_burden": True,
            "burden_speed_mul": 0.90,
            "rotate_chute": False,
            "bell_pulse": False,
            "show_blast": True,
            "blast_speed_mul": 0.95,
            "show_gas": True,
            "gas_speed_mul": 0.95,
            "show_reduction_band": False,
            "reduction_intensity": 0.15,
            "show_drip": False,
            "show_tap": False,
            "glow_intensity": 0.90,
            "hearth_light_intensity": 1.9,
        },
    ),
    SmeltingStageSpec(
        index=3,
        code="REDUCTION",
        title="Stage 3 - Reduction",
        start_fraction=0.30,
        end_fraction=0.60,
        temp_start_c=1020.0,
        temp_end_c=1360.0,
        process_focus="CO/CO2 Indirect & Direct Oxide Reduction + Flux Calcination",
        zone_description=(
            "Rising CO reduces iron oxides stepwise (Fe2O3 -> Fe3O4 -> FeO -> Fe) across "
            "the thermal reserve and mid-stack reduction band as fluxes decompose."
        ),
        visual_state={
            "stage_index": 3,
            "stage_code": "REDUCTION",
            "show_burden": True,
            "burden_speed_mul": 1.05,
            "rotate_chute": False,
            "bell_pulse": False,
            "show_blast": True,
            "blast_speed_mul": 1.20,
            "show_gas": True,
            "gas_speed_mul": 1.35,
            "show_reduction_band": True,
            "reduction_intensity": 0.95,
            "show_drip": False,
            "show_tap": False,
            "glow_intensity": 1.25,
            "hearth_light_intensity": 2.7,
        },
    ),
    SmeltingStageSpec(
        index=4,
        code="MELTING",
        title="Stage 4 - Melting",
        start_fraction=0.60,
        end_fraction=0.85,
        temp_start_c=1360.0,
        temp_end_c=1520.0,
        process_focus="Cohesive Zone Liquefaction, Carburization & Slag-Metal Dripping",
        zone_description=(
            "Reduced metallic iron absorbs carbon across the bosh coke bed and drips with "
            "calcium-silicate slag droplets down into the refractory hearth."
        ),
        visual_state={
            "stage_index": 4,
            "stage_code": "MELTING",
            "show_burden": True,
            "burden_speed_mul": 0.85,
            "rotate_chute": False,
            "bell_pulse": False,
            "show_blast": True,
            "blast_speed_mul": 1.35,
            "show_gas": True,
            "gas_speed_mul": 1.15,
            "show_reduction_band": True,
            "reduction_intensity": 0.72,
            "show_drip": True,
            "show_tap": False,
            "glow_intensity": 1.55,
            "hearth_light_intensity": 3.5,
        },
    ),
    SmeltingStageSpec(
        index=5,
        code="TAPPING",
        title="Stage 5 - Tapping",
        start_fraction=0.85,
        end_fraction=1.00,
        temp_start_c=1520.0,
        temp_end_c=1490.0,
        process_focus="Hearth Separation & Hot Metal / Slag Runner Tapping",
        zone_description=(
            "Dense liquid hot metal settles beneath lighter molten slag in the hearth "
            "and discharges through lower iron and upper slag runners for sampling."
        ),
        visual_state={
            "stage_index": 5,
            "stage_code": "TAPPING",
            "show_burden": True,
            "burden_speed_mul": 0.65,
            "rotate_chute": False,
            "bell_pulse": False,
            "show_blast": True,
            "blast_speed_mul": 1.05,
            "show_gas": True,
            "gas_speed_mul": 0.90,
            "show_reduction_band": True,
            "reduction_intensity": 0.45,
            "show_drip": True,
            "show_tap": True,
            "glow_intensity": 1.72,
            "hearth_light_intensity": 4.0,
        },
    ),
)

SMELTING_STAGES_BY_CODE: dict[str, SmeltingStageSpec] = {
    stage.code: stage for stage in SMELTING_STAGES
}


def parse_utc_timestamp(value: str | datetime) -> datetime:
    """Parse an ISO-8601 UTC timestamp string or datetime into an aware UTC datetime."""
    if isinstance(value, datetime):
        dt = value
    else:
        text = str(value).strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def format_utc_timestamp(dt: datetime) -> str:
    """Format an aware UTC datetime consistently with second precision."""
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def stage_for_progress(progress_fraction: float) -> SmeltingStageSpec:
    """Map normalized smelting progress [0.0, 1.0] onto one of the 5 stages."""
    frac = max(0.0, min(1.0, float(progress_fraction)))
    for stage in SMELTING_STAGES[:-1]:
        if stage.start_fraction <= frac < stage.end_fraction:
            return stage
    return SMELTING_STAGES[-1]


def format_countdown_mmss(seconds: int | float) -> str:
    """Format whole remaining or elapsed seconds as HH:MM:SS / MM:SS."""
    total_sec = max(0, int(round(float(seconds))))
    hours, rem = divmod(total_sec, 3600)
    mins, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def evaluate_smelting_process(config: Mapping[str, Any]) -> dict[str, Any]:
    """Compute deterministic engineering process estimates for a configured batch.

    Uses `evaluate_operating_scenario` and `compute_blast_furnace_balance` when the
    user's batch ratios and blast parameters lie inside documented solver bounds;
    otherwise records explicit fallback bounds notes without mutating inputs.
    """
    entries = list(config.get("entries") or [])
    charge_summary = dict(config.get("charge_summary") or {})
    proc = dict(config.get("process_parameters") or {})

    hot_blast_temp_c = float(proc.get("hot_blast_temperature_c", 1150.0))
    blast_vol_nm3_thm = float(proc.get("blast_volume_nm3_per_thm", 1150.0))
    o2_pct = float(proc.get("oxygen_enrichment_pct", 23.0))
    pressure_bar = float(proc.get("furnace_pressure_bar", 2.5))
    burden_mode = str(proc.get("burden_distribution", "layered_bell_chute"))

    ore_mass_kg = 0.0
    reductant_mass_kg = 0.0
    flux_mass_kg = 0.0
    documented_fe_kg = 0.0
    unspecified_ore_mass_kg = 0.0
    unspecified_materials: list[str] = []
    documented_cao_kg = 0.0
    unspecified_flux_mass_kg = 0.0

    for item in entries:
        mat_id = str(item.get("material_id", ""))
        mass_kg = float(item.get("mass_kg", 0.0) or 0.0)
        spec = RAW_MATERIALS_BY_ID.get(mat_id)
        if spec is None or mass_kg <= 0:
            continue

        if spec.category == "iron_bearing":
            ore_mass_kg += mass_kg
            if spec.iron_content_pct is not None:
                documented_fe_kg += mass_kg * (spec.iron_content_pct / 100.0)
            else:
                unspecified_ore_mass_kg += mass_kg
                unspecified_materials.append(spec.name)
        elif spec.category == "reducing_agent":
            reductant_mass_kg += mass_kg
        elif spec.category == "flux":
            flux_mass_kg += mass_kg
            if mat_id == "limestone":
                documented_cao_kg += mass_kg * _CACO3_TO_CAO_FACTOR
            else:
                unspecified_flux_mass_kg += mass_kg
                unspecified_materials.append(spec.name)

    total_mass_kg = round(ore_mass_kg + reductant_mass_kg + flux_mass_kg, 4)
    if total_mass_kg <= 0:
        total_mass_kg = float(charge_summary.get("total_mass_kg", 0.0) or 0.0)

    ratio = reductant_mass_kg / ore_mass_kg if ore_mass_kg > 0 else 0.0

    # Simplified deterministic recovery index driven strictly by process physics
    # assumptions (never RNG / Phase 4 rarity).
    ratio_penalty = max(0.0, abs(ratio - 0.45) - 0.10) * 18.0
    temp_bonus = max(-3.0, min(3.5, (hot_blast_temp_c - 1100.0) / 80.0))
    o2_bonus = max(0.0, min(2.0, (o2_pct - 21.0) * 0.25))
    burden_bonus = {
        "central_coke_enriched": 1.0,
        "layered_bell_chute": 0.65,
        "wall_stabilized": 0.35,
    }.get(burden_mode, 0.2)
    iron_recovery_pct = round(max(72.0, min(97.5, 92.0 + temp_bonus + o2_bonus + burden_bonus - ratio_penalty)), 2)

    estimated_fe_input_kg = documented_fe_kg + (unspecified_ore_mass_kg * _UNSPECIFIED_COMMERCIAL_FE_FACTOR)
    recovered_fe_kg = estimated_fe_input_kg * (iron_recovery_pct / 100.0)

    # Indicative dissolved carbon in hot metal (simplified Boudouard / hearth thermal proxy)
    indicative_c_pct = round(
        max(3.4, min(4.7, 3.85 + 0.00035 * (hot_blast_temp_c - 900.0) + min(0.25, ratio * 0.35))),
        2,
    )
    hot_metal_mass_kg = round(recovered_fe_kg / max(0.90, 1.0 - (indicative_c_pct / 100.0)), 2)

    # Approximate gangue + residual flux + coke ash slag proxy
    unreduced_fe_oxide_kg = max(0.0, (estimated_fe_input_kg - recovered_fe_kg) * 1.286)
    gangue_proxy_kg = max(0.0, ore_mass_kg - estimated_fe_input_kg * 1.429)
    flux_oxide_kg = documented_cao_kg + unspecified_flux_mass_kg * 0.60
    ash_proxy_kg = reductant_mass_kg * 0.11
    slag_mass_kg = round(max(12.0, gangue_proxy_kg + flux_oxide_kg + ash_proxy_kg + unreduced_fe_oxide_kg), 2)

    thm = max(hot_metal_mass_kg / 1000.0, 0.05)
    effective_reductant_rate = round(reductant_mass_kg / thm, 2)

    operating_calculated: dict[str, Any] = {}
    operating_status = "out_of_bounds_fallback"
    operating_note = ""
    try:
        scenario = BlastFurnaceOperatingScenario(
            blast_temperature_c=hot_blast_temp_c,
            top_pressure_bar_abs=pressure_bar,
            blast_oxygen_fraction=o2_pct / 100.0,
            coke_rate_kg_per_thm=effective_reductant_rate,
            hot_blast_volume_nm3_per_thm=blast_vol_nm3_thm,
            zone_temperature_k=1200.0,
            gas_co_fraction_of_co_co2=0.72,
        )
        op_result = evaluate_operating_scenario(scenario)
        operating_calculated = dict(op_result.get("calculated") or {})
        operating_status = "evaluated"
        operating_note = (
            f"Evaluated via ThermoForge operating model at effective reductant rate "
            f"{effective_reductant_rate:.1f} kg/tHM."
        )
    except ValueError as exc:
        operating_note = (
            f"Operating model domain bounds note ({exc}); using simplified educational process model."
        )

    balance_metrics: dict[str, Any] = {}
    balance_status = "not_applicable_fallback"
    balance_note = ""
    effective_oxide_grade_pct = (
        round((estimated_fe_input_kg * 1.4297 / ore_mass_kg) * 100.0, 2)
        if ore_mass_kg > 0
        else 0.0
    )
    try:
        bal_in = BlastFurnaceBalanceInput(
            hot_metal_carbon_pct=indicative_c_pct,
            ore_fe2o3_pct=effective_oxide_grade_pct,
            coke_rate_kg_thm=effective_reductant_rate,
            blast_temperature_c=hot_blast_temp_c,
            blast_oxygen_pct=o2_pct,
        )
        bal_res = compute_blast_furnace_balance(bal_in)
        balance_metrics = {
            "blast_volume_nm3_thm": round(bal_res.blast_volume_nm3_thm, 2),
            "top_gas_volume_nm3_thm": round(bal_res.top_gas_volume_nm3_thm, 2),
            "top_gas_co_vol_pct": round(bal_res.top_gas_co_vol_pct, 2),
            "top_gas_co2_vol_pct": round(bal_res.top_gas_co2_vol_pct, 2),
            "slag_rate_kg_thm": round(bal_res.slag_rate_kg_thm, 2),
            "thermal_efficiency_pct": round(bal_res.thermal_efficiency_pct, 2),
            "total_heat_input_mj": round(bal_res.total_heat_input_mj, 2),
        }
        balance_status = "evaluated"
        balance_note = "Evaluated via ThermoForge closed-envelope furnace balance."
    except FurnaceBalanceError as exc:
        balance_note = (
            f"Furnace steady-state balance envelope note ({exc}); keeping stoichiometric batch mass accounting."
        )

    if unspecified_ore_mass_kg > 0:
        if operating_status == "evaluated":
            calculation_mode = "ThermoForge Operating Model + Simplified Unspecified-Assay Estimate"
        else:
            calculation_mode = "Simplified Educational Process Model (Unspecified-Assay & Boundary Fallback)"
    elif operating_status == "evaluated" and balance_status == "evaluated":
        calculation_mode = "ThermoForge Operating & Steady-State Balance"
    elif operating_status == "evaluated":
        calculation_mode = "ThermoForge Operating Model + Stoichiometric Batch Accounting"
    else:
        calculation_mode = "Simplified Educational Process Model (Boundary Fallback)"

    estimated_top_gas_nm3 = round(
        float(operating_calculated.get("top_gas_proxy_nm3_per_thm", blast_vol_nm3_thm * 1.32)) * thm,
        1,
    )
    indicative_peak_temp_c = round(
        min(1620.0, max(1410.0, 1465.0 + (hot_blast_temp_c - 1150.0) * 0.24 + (o2_pct - 21.0) * 8.0)),
        1,
    )

    assumptions = [
        "60-minute real-world cycle (3,600 s) is a research-simulator operational cadence, not industrial residence time.",
        "Engineering estimates are deterministic and strictly independent of Phase 4 product rarity rolls.",
        operating_note,
        balance_note,
    ]
    if unspecified_ore_mass_kg > 0 or unspecified_flux_mass_kg > 0:
        unique_unspec = ", ".join(dict.fromkeys(unspecified_materials))
        assumptions.append(
            f"Commercial materials with 'Unspecified' catalog assays ({unique_unspec}) use a conservative "
            f"simplified placeholder (0.55 kg Fe/kg feed where applicable) for mass estimation only."
        )

    return {
        "schema_version": "phase3_v1",
        "calculation_mode": calculation_mode,
        "operating_model_status": operating_status,
        "operating_model_note": operating_note,
        "furnace_balance_status": balance_status,
        "furnace_balance_note": balance_note,
        "total_input_mass_kg": total_mass_kg,
        "ore_mass_kg": round(ore_mass_kg, 4),
        "reductant_mass_kg": round(reductant_mass_kg, 4),
        "flux_mass_kg": round(flux_mass_kg, 4),
        "documented_fe_input_kg": round(documented_fe_kg, 4),
        "unspecified_iron_feed_kg": round(unspecified_ore_mass_kg, 4),
        "effective_reductant_rate_kg_per_thm": effective_reductant_rate,
        "iron_recovery_efficiency_pct": iron_recovery_pct,
        "estimated_hot_metal_mass_kg": hot_metal_mass_kg,
        "estimated_slag_mass_kg": slag_mass_kg,
        "estimated_top_gas_nm3": estimated_top_gas_nm3,
        "indicative_hot_metal_carbon_pct": indicative_c_pct,
        "indicative_peak_hearth_temp_c": indicative_peak_temp_c,
        "burden_distribution": burden_mode,
        "operating_calculated": operating_calculated,
        "balance_metrics": balance_metrics,
        "assumptions": assumptions,
    }


def compute_smelting_snapshot(
    experiment: Mapping[str, Any],
    *,
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Compute authoritative server-time smelting progress, stage, and visual cues."""
    status = str(experiment.get("status", "configured")).lower()
    duration_seconds = max(1, int(experiment.get("duration_seconds", DEFAULT_SMELTING_DURATION_SECONDS) or DEFAULT_SMELTING_DURATION_SECONDS))
    now_dt = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    process_summary = experiment.get("process_summary") or {}
    peak_temp_c = float(process_summary.get("indicative_peak_hearth_temp_c", 1510.0) or 1510.0)

    if status == "configured":
        first_stage = SMELTING_STAGES[0]
        return {
            "experiment_id": experiment.get("experiment_id", ""),
            "status": status,
            "is_running": False,
            "is_completed": False,
            "duration_seconds": duration_seconds,
            "elapsed_seconds": 0,
            "remaining_seconds": duration_seconds,
            "elapsed_mmss": "00:00",
            "remaining_mmss": format_countdown_mmss(duration_seconds),
            "progress_fraction": 0.0,
            "progress_pct": 0.0,
            "stage": first_stage.to_dict(),
            "indicative_temperature_c": 25.0,
            "visual_state": {
                "active_mode": "standby",
                "stage_index": 0,
                "stage_code": "STANDBY",
                "stage_label": "Standby (Staged Batch Ready)",
                "progress_pct": 0.0,
                "remaining_mmss": format_countdown_mmss(duration_seconds),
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
            },
            "stage_timeline": [
                {
                    "index": s.index,
                    "code": s.code,
                    "title": s.title,
                    "range_label": f"{int(s.start_fraction * 100)}-{int(s.end_fraction * 100)}%",
                    "state": "pending",
                }
                for s in SMELTING_STAGES
            ],
        }

    if status in {"completed", "claimed"}:
        final_stage = SMELTING_STAGES[-1]
        completed_visual = dict(final_stage.visual_state)
        completed_visual.update(
            {
                "active_mode": "completed",
                "stage_label": "Cycle Complete (Ready for Phase 4 Claim)",
                "progress_pct": 100.0,
                "remaining_mmss": "00:00",
                "indicative_temp_c": round(peak_temp_c, 1),
                "burden_speed_mul": 0.0,
                "show_blast": False,
                "show_gas": False,
                "show_drip": False,
                "show_tap": True,
                "glow_intensity": 1.35,
                "hearth_light_intensity": 2.4,
            }
        )
        return {
            "experiment_id": experiment.get("experiment_id", ""),
            "status": status,
            "is_running": False,
            "is_completed": True,
            "duration_seconds": duration_seconds,
            "elapsed_seconds": duration_seconds,
            "remaining_seconds": 0,
            "elapsed_mmss": format_countdown_mmss(duration_seconds),
            "remaining_mmss": "00:00",
            "progress_fraction": 1.0,
            "progress_pct": 100.0,
            "stage": final_stage.to_dict(),
            "indicative_temperature_c": round(peak_temp_c, 1),
            "visual_state": completed_visual,
            "stage_timeline": [
                {
                    "index": s.index,
                    "code": s.code,
                    "title": s.title,
                    "range_label": f"{int(s.start_fraction * 100)}-{int(s.end_fraction * 100)}%",
                    "state": "completed",
                }
                for s in SMELTING_STAGES
            ],
        }

    started_raw = experiment.get("started_at")
    ends_raw = experiment.get("ends_at")
    started_dt = parse_utc_timestamp(started_raw) if started_raw else now_dt
    ends_dt = parse_utc_timestamp(ends_raw) if ends_raw else (started_dt + timedelta(seconds=duration_seconds))

    elapsed_s = max(0, min(duration_seconds, int((now_dt - started_dt).total_seconds())))
    remaining_s = max(0, int((ends_dt - now_dt).total_seconds()))
    progress_frac = max(0.0, min(1.0, elapsed_s / float(duration_seconds)))
    stage = stage_for_progress(progress_frac)

    span = max(stage.end_fraction - stage.start_fraction, 1e-6)
    local_t = max(0.0, min(1.0, (progress_frac - stage.start_fraction) / span))
    # Scale Stage 4/5 peak slightly toward deterministic calculated peak temperature
    end_temp = peak_temp_c if stage.index == 4 else (peak_temp_c - 20.0 if stage.index == 5 else stage.temp_end_c)
    start_temp = stage.temp_start_c if stage.index < 5 else peak_temp_c
    indicative_temp_c = round(start_temp + (end_temp - start_temp) * local_t, 1)

    visual = dict(stage.visual_state)
    visual.update(
        {
            "active_mode": "running",
            "stage_label": stage.title,
            "progress_pct": round(progress_frac * 100.0, 1),
            "remaining_mmss": format_countdown_mmss(remaining_s),
            "indicative_temp_c": indicative_temp_c,
        }
    )

    timeline = []
    for s in SMELTING_STAGES:
        if s.index < stage.index:
            item_state = "completed"
        elif s.index == stage.index:
            item_state = "active"
        else:
            item_state = "pending"
        timeline.append(
            {
                "index": s.index,
                "code": s.code,
                "title": s.title,
                "range_label": f"{int(s.start_fraction * 100)}-{int(s.end_fraction * 100)}%",
                "state": item_state,
            }
        )

    return {
        "experiment_id": experiment.get("experiment_id", ""),
        "status": status,
        "is_running": True,
        "is_completed": False,
        "duration_seconds": duration_seconds,
        "elapsed_seconds": elapsed_s,
        "remaining_seconds": remaining_s,
        "elapsed_mmss": format_countdown_mmss(elapsed_s),
        "remaining_mmss": format_countdown_mmss(remaining_s),
        "progress_fraction": round(progress_frac, 6),
        "progress_pct": round(progress_frac * 100.0, 1),
        "stage": stage.to_dict(),
        "indicative_temperature_c": indicative_temp_c,
        "visual_state": visual,
        "stage_timeline": timeline,
    }


__all__ = [
    "DEFAULT_SMELTING_DURATION_SECONDS",
    "SMELTING_STAGES",
    "SMELTING_STAGES_BY_CODE",
    "SessionStateError",
    "SmeltingStageSpec",
    "compute_smelting_snapshot",
    "evaluate_smelting_process",
    "format_countdown_mmss",
    "format_utc_timestamp",
    "parse_utc_timestamp",
    "stage_for_progress",
]
