"""Server-authoritative integer-based rarity engine for Blast Furnace specimens.

Implements exact integer allocations over 100,000,000 equally likely outcomes
using Python's cryptographically secure CSPRNG (`secrets.randbelow`). Strictly
isolated from scientific composition, mass, and engineering calculations.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import secrets
from typing import Any, Callable

RARITY_SCALE = 100_000_000


@dataclass(frozen=True)
class RarityTierSpec:
    """Immutable specification for one collectible metallurgical specimen rarity."""

    rarity_id: str
    label: str
    rank: int
    allocation: int
    probability_pct: float
    odds_label: str
    accent_hex: str
    badge_bg: str
    badge_border: str
    reveal_mode: str
    summary_note: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


RARITY_TIERS: tuple[RarityTierSpec, ...] = (
    RarityTierSpec(
        rarity_id="common",
        label="Common",
        rank=1,
        allocation=82_888_899,
        probability_pct=82.888899,
        odds_label="82.888899% (~1 in 1.2)",
        accent_hex="#9aa4b0",
        badge_bg="rgba(154, 164, 176, 0.14)",
        badge_border="rgba(154, 164, 176, 0.36)",
        reveal_mode="standard_cast",
        summary_note="Standard solidified furnace specimen from routine tapping operation.",
    ),
    RarityTierSpec(
        rarity_id="uncommon",
        label="Uncommon",
        rank=2,
        allocation=17_000_000,
        probability_pct=17.0,
        odds_label="17.0% (~1 in 5.9)",
        accent_hex="#6ea88c",
        badge_bg="rgba(110, 168, 140, 0.15)",
        badge_border="rgba(110, 168, 140, 0.42)",
        reveal_mode="tempered_cast",
        summary_note="Distinct dendrite cooling pattern preserved along crucible ingot edge.",
    ),
    RarityTierSpec(
        rarity_id="rare",
        label="Rare",
        rank=3,
        allocation=100_000,
        probability_pct=0.1,
        odds_label="0.1% (1 in 1,000)",
        accent_hex="#5d90c8",
        badge_bg="rgba(93, 144, 200, 0.16)",
        badge_border="rgba(93, 144, 200, 0.48)",
        reveal_mode="cobalt_anneal",
        summary_note="Unusual thermal gradient crystallization prized by facility archivists.",
    ),
    RarityTierSpec(
        rarity_id="epic",
        label="Epic",
        rank=4,
        allocation=10_000,
        probability_pct=0.01,
        odds_label="0.01% (1 in 10,000)",
        accent_hex="#9c79c0",
        badge_bg="rgba(156, 121, 192, 0.16)",
        badge_border="rgba(156, 121, 192, 0.50)",
        reveal_mode="specular_fracture",
        summary_note="Sharp faceted fracture geometry rarely captured in cast-house sampling.",
    ),
    RarityTierSpec(
        rarity_id="legendary",
        label="Legendary",
        rank=5,
        allocation=1_000,
        probability_pct=0.001,
        odds_label="0.001% (1 in 100,000)",
        accent_hex="#d49b4e",
        badge_bg="rgba(212, 155, 78, 0.18)",
        badge_border="rgba(212, 155, 78, 0.58)",
        reveal_mode="crucible_gold",
        summary_note="Museum-grade graphite-lamella cast structure formed at precise cooling.",
    ),
    RarityTierSpec(
        rarity_id="mythic",
        label="Mythic",
        rank=6,
        allocation=100,
        probability_pct=0.0001,
        odds_label="0.0001% (1 in 1,000,000)",
        accent_hex="#cc6056",
        badge_bg="rgba(204, 96, 86, 0.20)",
        badge_border="rgba(204, 96, 86, 0.64)",
        reveal_mode="hearth_corona",
        summary_note="Extraordinary Widmanstatten-inspired surface relief of archival significance.",
    ),
    RarityTierSpec(
        rarity_id="secret",
        label="Secret",
        rank=7,
        allocation=1,
        probability_pct=0.000001,
        odds_label="0.000001% (1 in 100,000,000)",
        accent_hex="#e6cf98",
        badge_bg="rgba(230, 207, 152, 0.22)",
        badge_border="rgba(230, 207, 152, 0.85)",
        reveal_mode="secret_archive_seal",
        summary_note="Singular 1-in-100,000,000 crucible anomaly archived with special laboratory seal.",
    ),
)

if sum(tier.allocation for tier in RARITY_TIERS) != RARITY_SCALE:
    raise RuntimeError("Rarity tier integer allocations must sum exactly to 100,000,000.")

RARITY_TIERS_BY_ID: dict[str, RarityTierSpec] = {tier.rarity_id: tier for tier in RARITY_TIERS}
RARITY_TIERS_BY_LABEL: dict[str, RarityTierSpec] = {tier.label.lower(): tier for tier in RARITY_TIERS}


@dataclass(frozen=True)
class RarityBand:
    """Cumulative half-open outcome interval [start_inclusive, end_exclusive) inside 100M."""

    tier: RarityTierSpec
    start_inclusive: int
    end_exclusive: int


def _build_cumulative_bands() -> tuple[RarityBand, ...]:
    bands: list[RarityBand] = []
    cursor = 0
    for tier in RARITY_TIERS:
        end = cursor + tier.allocation
        bands.append(RarityBand(tier=tier, start_inclusive=cursor, end_exclusive=end))
        cursor = end
    return tuple(bands)


RARITY_BANDS: tuple[RarityBand, ...] = _build_cumulative_bands()


@dataclass(frozen=True)
class RarityRollResult:
    """Immutable audit record of a single authoritative server-side rarity roll."""

    tier: RarityTierSpec
    roll_value: int
    scale: int = RARITY_SCALE

    def to_dict(self) -> dict[str, Any]:
        return {
            "rarity_id": self.tier.rarity_id,
            "rarity": self.tier.label,
            "rank": self.tier.rank,
            "roll_value": self.roll_value,
            "scale": self.scale,
            "probability_pct": self.tier.probability_pct,
            "odds_label": self.tier.odds_label,
            "reveal_mode": self.tier.reveal_mode,
        }


def resolve_rarity_for_roll(roll_value: int) -> RarityTierSpec:
    """Map an integer outcome in [0, 99_999_999] deterministically onto its exact tier."""
    if isinstance(roll_value, bool) or not isinstance(roll_value, int):
        raise ValueError("roll_value must be an integer in [0, 99_999_999].")
    if not (0 <= roll_value < RARITY_SCALE):
        raise ValueError(f"roll_value ({roll_value}) out of bounds [0, {RARITY_SCALE - 1}].")
    for band in RARITY_BANDS:
        if band.start_inclusive <= roll_value < band.end_exclusive:
            return band.tier
    raise RuntimeError(f"Unmapped rarity roll value: {roll_value}")


def roll_rarity(
    *,
    roll_value: int | None = None,
    rng: Callable[[int], int] | None = None,
) -> RarityRollResult:
    """Perform one server-authoritative CSPRNG rarity roll without pity or weighting hacks."""
    if roll_value is not None:
        chosen = roll_value
    else:
        rand_fn = rng or secrets.randbelow
        chosen = int(rand_fn(RARITY_SCALE))
    tier = resolve_rarity_for_roll(chosen)
    return RarityRollResult(tier=tier, roll_value=chosen, scale=RARITY_SCALE)


def get_rarity_tier(rarity_key: str) -> RarityTierSpec:
    """Lookup a RarityTierSpec by rarity_id or label (case-insensitive)."""
    clean = str(rarity_key or "").strip().lower()
    if clean in RARITY_TIERS_BY_ID:
        return RARITY_TIERS_BY_ID[clean]
    if clean in RARITY_TIERS_BY_LABEL:
        return RARITY_TIERS_BY_LABEL[clean]
    raise KeyError(f"Unknown rarity tier: {rarity_key!r}")


__all__ = [
    "RARITY_BANDS",
    "RARITY_SCALE",
    "RARITY_TIERS",
    "RARITY_TIERS_BY_ID",
    "RARITY_TIERS_BY_LABEL",
    "RarityBand",
    "RarityRollResult",
    "RarityTierSpec",
    "get_rarity_tier",
    "resolve_rarity_for_roll",
    "roll_rarity",
]
