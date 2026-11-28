"""Stoichiometry parsing, atomic weights, and elemental mass-balance validation (TF-M06)."""

from dataclasses import dataclass
import re

# Standard atomic weights (g/mol), IUPAC conventional values
ATOMIC_WEIGHTS_G_MOL: dict[str, float] = {
    "Fe": 55.845,
    "O": 15.999,
    "C": 12.011,
    "Ca": 40.078,
    "Si": 28.085,
    "H": 1.008,
    "N": 14.007,
}

_TOKEN_RE = re.compile(r"([A-Z][a-z]*)(\d+(?:\.\d+)?)?")


class StoichiometryError(ValueError):
    """Raised when a chemical formula or reaction stoichiometry is invalid."""


@dataclass(frozen=True)
class ElementalBalanceReport:
    """Result of an elemental conservation audit for a reaction."""

    is_balanced: bool
    reactant_elements: dict[str, float]
    product_elements: dict[str, float]
    imbalances: dict[str, float]


def parse_formula(formula: str) -> dict[str, float]:
    """Parse a simple chemical formula (including fractional indices like Fe0.947O) into element counts."""
    if not isinstance(formula, str) or not formula.strip():
        raise StoichiometryError("Chemical formula must be a non-empty string.")

    clean = formula.strip()
    elements: dict[str, float] = {}
    pos = 0
    for match in _TOKEN_RE.finditer(clean):
        if match.start() != pos:
            raise StoichiometryError(f"Unsupported syntax in chemical formula: {formula!r}")
        symbol = match.group(1)
        count_str = match.group(2)
        if symbol not in ATOMIC_WEIGHTS_G_MOL:
            raise StoichiometryError(f"Unsupported chemical element {symbol!r} in {formula!r}.")
        count = float(count_str) if count_str is not None else 1.0
        if count <= 0:
            raise StoichiometryError(f"Stoichiometric subscript must be positive in {formula!r}.")
        elements[symbol] = elements.get(symbol, 0.0) + count
        pos = match.end()

    if pos != len(clean) or not elements:
        raise StoichiometryError(f"Could not parse chemical formula: {formula!r}")

    return elements


def molar_mass_g_per_mol(formula: str) -> float:
    """Compute molar mass in g/mol from a parsed formula."""
    elements = parse_formula(formula)
    return sum(ATOMIC_WEIGHTS_G_MOL[el] * qty for el, qty in elements.items())


def validate_reaction_balance(
    reactants: dict[str, float],
    products: dict[str, float],
    tolerance: float = 1e-6,
) -> ElementalBalanceReport:
    """Verify elemental conservation across reactants and products."""
    if not reactants or not products:
        raise StoichiometryError("Reaction must define at least one reactant and one product.")

    r_totals: dict[str, float] = {}
    for formula, coeff in reactants.items():
        if coeff <= 0:
            raise StoichiometryError(f"Reactant coefficient for {formula!r} must be positive.")
        for el, count in parse_formula(formula).items():
            r_totals[el] = r_totals.get(el, 0.0) + count * coeff

    p_totals: dict[str, float] = {}
    for formula, coeff in products.items():
        if coeff <= 0:
            raise StoichiometryError(f"Product coefficient for {formula!r} must be positive.")
        for el, count in parse_formula(formula).items():
            p_totals[el] = p_totals.get(el, 0.0) + count * coeff

    all_elements = sorted(set(r_totals) | set(p_totals))
    imbalances: dict[str, float] = {}
    for el in all_elements:
        diff = p_totals.get(el, 0.0) - r_totals.get(el, 0.0)
        if abs(diff) > tolerance:
            imbalances[el] = diff

    return ElementalBalanceReport(
        is_balanced=(len(imbalances) == 0),
        reactant_elements=r_totals,
        product_elements=p_totals,
        imbalances=imbalances,
    )
