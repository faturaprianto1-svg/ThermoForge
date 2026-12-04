"""Third-person researcher character model, collision resolution, and proximity state."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any

from thermoforge.game.blast_furnace.world import (
    FACILITY_BOUNDS,
    FACILITY_COLLIDERS,
    FACILITY_INTERACTABLES,
    FacilityBounds,
    FacilityCollider,
    FacilityInteractable,
)


@dataclass(frozen=True)
class ResearcherProfile:
    """Visual and locomotion specification for the third-person industrial researcher."""

    role_title: str = "Metallurgical Researcher"
    height_m: float = 1.75
    collider_radius_m: float = 0.42
    walk_speed_mps: float = 2.6
    run_speed_mps: float = 5.2
    jump_velocity_mps: float = 5.8
    gravity_mps2: float = 18.0
    interaction_reach_m: float = 3.4
    ppe_hard_hat_hex: str = "#d2a24c"
    ppe_coat_hex: str = "#38434e"
    ppe_trim_hex: str = "#b4835a"
    ppe_boots_hex: str = "#1c1a18"


@dataclass(frozen=True)
class ResearcherPose:
    """Validated floor pose and animation state of the researcher."""

    x: float = 0.0
    y: float = 0.0
    z: float = 10.5
    yaw_rad: float = 0.0
    anim_state: str = "idle"


DEFAULT_RESEARCHER_PROFILE = ResearcherProfile()


def clamp_to_bounds(
    x: float,
    z: float,
    bounds: FacilityBounds = FACILITY_BOUNDS,
    margin: float = DEFAULT_RESEARCHER_PROFILE.collider_radius_m,
) -> tuple[float, float]:
    """Clamp horizontal researcher coordinates inside navigable facility rails."""
    safe_margin = max(0.0, margin)
    min_x = bounds.min_x + safe_margin
    max_x = bounds.max_x - safe_margin
    min_z = bounds.min_z + safe_margin
    max_z = bounds.max_z - safe_margin
    return (
        max(min_x, min(max_x, x)),
        max(min_z, min(max_z, z)),
    )


def _push_out_of_circle(
    x: float,
    z: float,
    cx: float,
    cz: float,
    min_dist: float,
) -> tuple[float, float]:
    dx = x - cx
    dz = z - cz
    dist_sq = dx * dx + dz * dz
    if dist_sq >= min_dist * min_dist:
        return x, z
    if dist_sq < 1e-12:
        return cx, cz + min_dist
    dist = math.sqrt(dist_sq)
    scale = min_dist / dist
    return cx + dx * scale, cz + dz * scale


def _push_out_of_box(
    x: float,
    z: float,
    bx: float,
    bz: float,
    half_x: float,
    half_z: float,
    radius: float,
) -> tuple[float, float]:
    closest_x = max(bx - half_x, min(bx + half_x, x))
    closest_z = max(bz - half_z, min(bz + half_z, z))
    dx = x - closest_x
    dz = z - closest_z
    dist_sq = dx * dx + dz * dz
    if dist_sq >= radius * radius:
        return x, z
    if dist_sq > 1e-12:
        dist = math.sqrt(dist_sq)
        return closest_x + (dx / dist) * radius, closest_z + (dz / dist) * radius
    # Center fallback: push out along nearest box face
    pen_x = (half_x + radius) - abs(x - bx)
    pen_z = (half_z + radius) - abs(z - bz)
    if pen_x < pen_z:
        sign = 1.0 if x >= bx else -1.0
        return bx + sign * (half_x + radius), z
    sign = 1.0 if z >= bz else -1.0
    return x, bz + sign * (half_z + radius)


def resolve_facility_collisions(
    x: float,
    z: float,
    *,
    radius: float = DEFAULT_RESEARCHER_PROFILE.collider_radius_m,
    colliders: tuple[FacilityCollider, ...] = FACILITY_COLLIDERS,
    bounds: FacilityBounds = FACILITY_BOUNDS,
) -> tuple[float, float]:
    """Push character cleanly outside equipment footprints and facility boundaries."""
    px, pz = clamp_to_bounds(x, z, bounds=bounds, margin=radius)
    for col in colliders:
        if col.shape == "circle":
            px, pz = _push_out_of_circle(px, pz, col.x, col.z, col.radius + radius)
        elif col.shape == "box":
            px, pz = _push_out_of_box(px, pz, col.x, col.z, col.half_x, col.half_z, radius)
    return clamp_to_bounds(px, pz, bounds=bounds, margin=radius)


def resolve_pose(
    pose: ResearcherPose,
    *,
    profile: ResearcherProfile = DEFAULT_RESEARCHER_PROFILE,
) -> ResearcherPose:
    """Return a collider-safe ResearcherPose."""
    px, pz = resolve_facility_collisions(pose.x, pose.z, radius=profile.collider_radius_m)
    py = max(0.0, pose.y)
    anim = pose.anim_state if pose.anim_state in {"idle", "walk", "run", "jump"} else "idle"
    return ResearcherPose(
        x=px,
        y=py,
        z=pz,
        yaw_rad=float(pose.yaw_rad),
        anim_state=anim,
    )


def find_nearest_interactable(
    x: float,
    z: float,
    *,
    interactables: tuple[FacilityInteractable, ...] = FACILITY_INTERACTABLES,
    override_reach_m: float | None = None,
) -> FacilityInteractable | None:
    """Return closest interactive terminal within reach, or None if out of range."""
    best: FacilityInteractable | None = None
    best_dist = float("inf")
    for item in interactables:
        reach = override_reach_m if override_reach_m is not None else item.interact_radius_m
        dist = math.hypot(x - item.x, z - item.z)
        if dist <= reach and dist < best_dist:
            best = item
            best_dist = dist
    return best


def build_researcher_config(
    *,
    display_name: str = "Researcher",
    pose: ResearcherPose | None = None,
    profile: ResearcherProfile = DEFAULT_RESEARCHER_PROFILE,
) -> dict[str, Any]:
    """Serialize researcher appearance, physics, and initial pose for Three.js."""
    safe_pose = resolve_pose(pose or ResearcherPose(), profile=profile)
    return {
        "display_name": display_name.strip() or "Researcher",
        "profile": asdict(profile),
        "pose": asdict(safe_pose),
    }
