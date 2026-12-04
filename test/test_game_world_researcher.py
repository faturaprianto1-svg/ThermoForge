"""Unit tests for Phase 1 Blast Furnace 3D research world, colliders, and researcher rig."""

from __future__ import annotations

import math

import pytest

from thermoforge.game.blast_furnace import (
    DEFAULT_RESEARCHER_PROFILE,
    FACILITY_BOUNDS,
    FACILITY_COLLIDERS,
    FACILITY_INTERACTABLES,
    FACILITY_ZONES,
    ResearcherPose,
    build_facility_equipment_registry,
    build_world_manifest,
    clamp_to_bounds,
    find_nearest_interactable,
    get_interactable,
    get_zone,
    resolve_facility_collisions,
    resolve_pose,
)
from thermoforge.game.blast_furnace.researcher import build_researcher_config


def test_facility_has_five_conceptual_zones_and_interactables():
    assert len(FACILITY_ZONES) == 5
    zone_ids = {z.zone_id for z in FACILITY_ZONES}
    assert zone_ids == {
        "zone_01_raw_material_yard",
        "zone_02_charging_station",
        "zone_03_blast_furnace",
        "zone_04_research_lab",
        "zone_05_control_archive",
    }
    assert len(FACILITY_INTERACTABLES) == 5
    assert {item.zone_id for item in FACILITY_INTERACTABLES} == zone_ids
    for item in FACILITY_INTERACTABLES:
        assert item.prompt_text.startswith("[E] ")
        assert item.interact_radius_m > 1.0
        assert get_interactable(item.interactable_id) == item
        assert get_zone(item.zone_id).zone_id == item.zone_id

    with pytest.raises(KeyError):
        get_zone("missing_zone")
    with pytest.raises(KeyError):
        get_interactable("missing_terminal")


def test_facility_equipment_registry_and_manifest():
    registry = build_facility_equipment_registry()
    furnace = registry.get("blast_furnace")
    assert furnace.metadata.id == "blast_furnace"
    assert len(furnace.specifications) == 3

    manifest = build_world_manifest()
    assert set(manifest.keys()) == {"bounds", "zones", "interactables", "colliders"}
    assert len(manifest["zones"]) == 5
    assert len(manifest["interactables"]) == 5
    assert len(manifest["colliders"]) == len(FACILITY_COLLIDERS)


def test_bounds_clamping_and_collider_pushout():
    r = DEFAULT_RESEARCHER_PROFILE.collider_radius_m
    cx, cz = clamp_to_bounds(99.0, -99.0)
    assert cx == pytest.approx(FACILITY_BOUNDS.max_x - r)
    assert cz == pytest.approx(FACILITY_BOUNDS.min_z + r)

    # Inside the central Blast Furnace hearth plinth (radius 3.35)
    px, pz = resolve_facility_collisions(1.0, 1.0)
    assert math.hypot(px, pz) >= 3.35 + r - 1e-6

    # Center degenerate point at (0, 0) pushes cleanly outward
    px0, pz0 = resolve_facility_collisions(0.0, 0.0)
    assert math.hypot(px0, pz0) >= 3.35 + r - 1e-6

    # Box collider push-out near Zone 02 weigh hopper (-13.8, -8.2, half 2.1)
    bx, bz = resolve_facility_collisions(-13.8, -8.2)
    assert (abs(bx - (-13.8)) >= 2.1 + r - 1e-6) or (abs(bz - (-8.2)) >= 2.1 + r - 1e-6)


def test_researcher_pose_and_contextual_interactable_proximity():
    safe = resolve_pose(ResearcherPose(x=0.0, y=-5.0, z=0.0, anim_state="sprint_invalid"))
    assert safe.y == 0.0
    assert safe.anim_state == "idle"
    assert math.hypot(safe.x, safe.z) >= 3.35 + DEFAULT_RESEARCHER_PROFILE.collider_radius_m - 1e-6

    # Standing directly beside each zone terminal resolves its prompt
    for item in FACILITY_INTERACTABLES:
        hit = find_nearest_interactable(item.x + 1.2, item.z)
        assert hit is not None
        assert hit.interactable_id == item.interactable_id

    # Neutral open walkway far from any station returns None
    assert find_nearest_interactable(0.0, 14.0) is None

    cfg = build_researcher_config(display_name="  Fatur  ")
    assert cfg["display_name"] == "Fatur"
    assert cfg["profile"]["height_m"] == pytest.approx(1.75)
