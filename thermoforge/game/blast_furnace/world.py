"""Five-zone industrial blast furnace facility layout, colliders, and interactables."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from thermoforge.equipment import (
    BlastFurnace,
    EquipmentRegistry,
    EquipmentSpecification,
)


@dataclass(frozen=True)
class FacilityBounds:
    """Navigable horizontal perimeter boundaries (meters) for the facility."""

    min_x: float = -23.0
    max_x: float = 23.0
    min_z: float = -21.0
    max_z: float = 21.0


@dataclass(frozen=True)
class FacilityZone:
    """Conceptual industrial zone within the blast furnace research facility."""

    zone_id: str
    code: str
    name: str
    summary: str
    center_x: float
    center_z: float
    radius_m: float
    spawn_x: float
    spawn_z: float
    spawn_yaw_rad: float
    accent_hex: str


@dataclass(frozen=True)
class FacilityInteractable:
    """Reusable equipment or terminal trigger reachable by proximity and [E]."""

    interactable_id: str
    zone_id: str
    title: str
    prompt_text: str
    action_type: str
    x: float
    y: float
    z: float
    interact_radius_m: float = 3.2
    phase_status: str = "Implemented (Phase 1)"


@dataclass(frozen=True)
class FacilityCollider:
    """Simple analytical 2D floor footprint collider for smooth character movement."""

    collider_id: str
    shape: str  # "circle" or "box"
    x: float
    z: float
    radius: float = 0.0
    half_x: float = 0.0
    half_z: float = 0.0


FACILITY_BOUNDS = FacilityBounds()

FACILITY_ZONES: tuple[FacilityZone, ...] = (
    FacilityZone(
        zone_id="zone_01_raw_material_yard",
        code="ZONE 01",
        name="Raw Material Yard",
        summary="Covered iron-ore, carbonaceous reductant, and flux storage bays.",
        center_x=-14.0,
        center_z=9.5,
        radius_m=7.5,
        spawn_x=-10.2,
        spawn_z=9.5,
        spawn_yaw_rad=-1.57,
        accent_hex="#b4835a",
    ),
    FacilityZone(
        zone_id="zone_02_charging_station",
        code="ZONE 02",
        name="Charging Station",
        summary="Burden weigh-hopper, batching scale console, and top-charging incline.",
        center_x=-12.0,
        center_z=-7.5,
        radius_m=6.8,
        spawn_x=-8.4,
        spawn_z=-6.2,
        spawn_yaw_rad=-1.2,
        accent_hex="#c99a70",
    ),
    FacilityZone(
        zone_id="zone_03_blast_furnace",
        code="ZONE 03",
        name="Blast Furnace",
        summary="Main counter-current ironmaking shaft furnace, bustle main, tuyeres, and cast house.",
        center_x=0.0,
        center_z=0.0,
        radius_m=8.5,
        spawn_x=0.0,
        spawn_z=10.5,
        spawn_yaw_rad=0.0,
        accent_hex="#e66824",
    ),
    FacilityZone(
        zone_id="zone_04_research_lab",
        code="ZONE 04",
        name="Research Laboratory",
        summary="Metallurgical sample preparation bay and composition inspection workstation.",
        center_x=14.0,
        center_z=9.0,
        radius_m=7.0,
        spawn_x=10.2,
        spawn_z=9.0,
        spawn_yaw_rad=1.57,
        accent_hex="#7d8b97",
    ),
    FacilityZone(
        zone_id="zone_05_control_archive",
        code="ZONE 05",
        name="Control & Archive Center",
        summary="Central process telemetry monitors, experiment logbook, and collection archive.",
        center_x=13.0,
        center_z=-8.5,
        radius_m=7.0,
        spawn_x=9.5,
        spawn_z=-8.0,
        spawn_yaw_rad=1.25,
        accent_hex="#6f8e72",
    ),
)

FACILITY_INTERACTABLES: tuple[FacilityInteractable, ...] = (
    FacilityInteractable(
        interactable_id="raw_material_storage",
        zone_id="zone_01_raw_material_yard",
        title="Raw Material Storage Terminal",
        prompt_text="[E] ACCESS MATERIAL STORAGE",
        action_type="open_material_yard",
        x=-12.2,
        y=1.1,
        z=9.5,
        interact_radius_m=3.4,
        phase_status="Phase 1 Terminal (Phase 2 Material Catalog & Collection)",
    ),
    FacilityInteractable(
        interactable_id="charging_station",
        zone_id="zone_02_charging_station",
        title="Burden Weigh-Hopper & Charging Console",
        prompt_text="[E] INTERACT WITH CHARGING STATION",
        action_type="open_charging_station",
        x=-10.2,
        y=1.1,
        z=-6.8,
        interact_radius_m=3.3,
        phase_status="Phase 1 Terminal (Phase 2 Batch Configuration)",
    ),
    FacilityInteractable(
        interactable_id="blast_furnace_console",
        zone_id="zone_03_blast_furnace",
        title="Cast-House Blast Furnace Control Lectern",
        prompt_text="[E] OPERATE BLAST FURNACE",
        action_type="open_blast_furnace",
        x=4.8,
        y=1.1,
        z=4.6,
        interact_radius_m=3.3,
        phase_status="Phase 1 Interactive Control (Phase 3 60-Min Smelting)",
    ),
    FacilityInteractable(
        interactable_id="research_laboratory",
        zone_id="zone_04_research_lab",
        title="Metallurgical Analysis Bench",
        prompt_text="[E] ENTER RESEARCH LABORATORY",
        action_type="open_research_lab",
        x=12.4,
        y=1.1,
        z=9.0,
        interact_radius_m=3.4,
        phase_status="Phase 1 Terminal (Phase 5 Product Characterization)",
    ),
    FacilityInteractable(
        interactable_id="control_archive",
        zone_id="zone_05_control_archive",
        title="Experiment Control & Archive Desk",
        prompt_text="[E] OPEN CONTROL & ARCHIVE CENTER",
        action_type="open_control_archive",
        x=11.2,
        y=1.1,
        z=-8.2,
        interact_radius_m=3.4,
        phase_status="Phase 1 Terminal (Phase 4/5 Inventory & Archive)",
    ),
)

FACILITY_COLLIDERS: tuple[FacilityCollider, ...] = (
    # Central Blast Furnace plinth & lower hearth perimeter
    FacilityCollider(collider_id="blast_furnace_plinth", shape="circle", x=0.0, z=0.0, radius=3.35),
    # Zone 01 ore/coke/flux storage bunkers along west bay
    FacilityCollider(collider_id="yard_bunker_row", shape="box", x=-16.4, z=9.5, half_x=1.8, half_z=5.6),
    FacilityCollider(collider_id="yard_terminal_stand", shape="box", x=-12.8, z=9.5, half_x=0.55, half_z=0.75),
    # Zone 02 weigh hopper & incline support base
    FacilityCollider(collider_id="charging_hopper_tower", shape="box", x=-13.8, z=-8.2, half_x=2.1, half_z=2.1),
    FacilityCollider(collider_id="charging_console_pedestal", shape="box", x=-10.6, z=-6.8, half_x=0.55, half_z=0.65),
    # Zone 03 cast-house console
    FacilityCollider(collider_id="furnace_control_lectern", shape="box", x=4.8, z=4.6, half_x=0.55, half_z=0.55),
    # Zone 04 lab pavilion counters & back wall bench
    FacilityCollider(collider_id="lab_north_counter", shape="box", x=15.6, z=9.0, half_x=1.6, half_z=4.2),
    FacilityCollider(collider_id="lab_sample_bench", shape="box", x=13.0, z=9.0, half_x=0.55, half_z=0.95),
    # Zone 05 archive telemetry bank
    FacilityCollider(collider_id="archive_server_rack", shape="box", x=14.6, z=-9.2, half_x=1.6, half_z=3.6),
    FacilityCollider(collider_id="archive_desk", shape="box", x=11.6, z=-8.2, half_x=0.6, half_z=1.1),
)


def get_zone(zone_id: str) -> FacilityZone:
    """Return a FacilityZone by ID or raise KeyError if unknown."""
    for zone in FACILITY_ZONES:
        if zone.zone_id == zone_id:
            return zone
    raise KeyError(f"Unknown facility zone: {zone_id!r}")


def get_interactable(interactable_id: str) -> FacilityInteractable:
    """Return a FacilityInteractable by ID or raise KeyError if unknown."""
    for item in FACILITY_INTERACTABLES:
        if item.interactable_id == interactable_id:
            return item
    raise KeyError(f"Unknown facility interactable: {interactable_id!r}")


def build_facility_equipment_registry() -> EquipmentRegistry:
    """Register the Blast Furnace equipment entity for the interactive facility."""
    specs = (
        EquipmentSpecification(
            key="hearth_diameter_m",
            value=3.6,
            unit="m",
            description="Representative conceptual hearth scale in the 3D workstation.",
        ),
        EquipmentSpecification(
            key="tuyere_count",
            value=12,
            unit="count",
            description="Number of radial hot-blast injection tuyeres.",
        ),
        EquipmentSpecification(
            key="facility_zones",
            value=len(FACILITY_ZONES),
            unit="zones",
            description="Number of interconnected research zones around the furnace.",
        ),
    )
    registry = EquipmentRegistry()
    registry.register(BlastFurnace(specifications=specs))
    return registry


def build_world_manifest() -> dict[str, Any]:
    """Serialize facility bounds, zones, interactables, and colliders for Three.js."""
    return {
        "bounds": asdict(FACILITY_BOUNDS),
        "zones": [asdict(z) for z in FACILITY_ZONES],
        "interactables": [asdict(i) for i in FACILITY_INTERACTABLES],
        "colliders": [asdict(c) for c in FACILITY_COLLIDERS],
    }
