"""Tests for Blast Furnace closed mass balance, First-Law heat balance, and 3-mode Sankey builders."""

import plotly.graph_objects as go
import pytest

from app.studios.sankey_builder import (
    build_creative_fun_sankey,
    build_flexible_sankey,
    build_professional_sankey,
)
from thermoforge.thermodynamics.furnace_balance import (
    BlastFurnaceBalanceInput,
    FurnaceBalanceError,
    compute_blast_furnace_balance,
)


def test_default_blast_furnace_mass_and_heat_conservation():
    res = compute_blast_furnace_balance(BlastFurnaceBalanceInput())

    # Exact closed mass balance per 1000 kg hot metal
    assert abs(res.mass_closure_diff_kg) < 1e-6
    assert abs(res.total_mass_in_kg - res.total_mass_out_kg) < 1e-6
    assert res.mass_out_kg["Hot Metal (Pig Iron)"] == 1000.0
    assert res.iron_ore_rate_kg_thm > 1400.0
    assert 250.0 < res.slag_rate_kg_thm < 550.0
    assert 900.0 < res.blast_volume_nm3_thm < 1800.0

    # Exact First-Law enthalpy balance closure
    assert abs(res.total_heat_input_mj - res.total_heat_output_mj) < 1e-6
    assert 9000.0 < res.total_heat_input_mj < 15000.0
    assert res.wall_and_cooling_loss_mj > 0.0
    assert 40.0 < res.thermal_efficiency_pct < 95.0
    assert len(res.worked_steps) == 4


def test_blast_furnace_basicity_flux_and_blast_temp_sensitivity():
    low_b2 = compute_blast_furnace_balance(BlastFurnaceBalanceInput(target_slag_basicity_b2=1.0))
    high_b2 = compute_blast_furnace_balance(BlastFurnaceBalanceInput(target_slag_basicity_b2=1.3))
    assert high_b2.limestone_rate_kg_thm > low_b2.limestone_rate_kg_thm
    assert high_b2.slag_rate_kg_thm > low_b2.slag_rate_kg_thm

    cool_blast = compute_blast_furnace_balance(BlastFurnaceBalanceInput(blast_temperature_c=900.0))
    hot_blast = compute_blast_furnace_balance(BlastFurnaceBalanceInput(blast_temperature_c=1300.0))
    assert hot_blast.heat_input_mj["Hot Blast Sensible Heat"] > cool_blast.heat_input_mj["Hot Blast Sensible Heat"]


def test_invalid_coke_composition_or_deficit_raises():
    with pytest.raises(FurnaceBalanceError):
        compute_blast_furnace_balance(
            BlastFurnaceBalanceInput(coke_fixed_carbon_pct=80.0, coke_ash_pct=10.0, coke_moisture_pct=5.0)
        )

    with pytest.raises(FurnaceBalanceError):
        compute_blast_furnace_balance(
            BlastFurnaceBalanceInput(coke_rate_kg_thm=220.0, pci_rate_kg_thm=0.0, blast_temperature_c=650.0)
        )


def test_three_sankey_diagram_modes_render_valid_figures():
    res = compute_blast_furnace_balance(BlastFurnaceBalanceInput())

    fig1 = build_creative_fun_sankey(res, theme_mode="dark")
    fig2 = build_professional_sankey(res, theme_mode="dark")
    fig3, rows = build_flexible_sankey(
        res,
        unit_mode="GJ/tHM",
        orientation="v",
        palette_name="Mineral Slate Blueprint",
        min_share_pct=3.5,
        theme_mode="light",
    )

    for fig in (fig1, fig2, fig3):
        assert isinstance(fig, go.Figure)
        assert len(fig.data) == 1
        assert isinstance(fig.data[0], go.Sankey)
        assert len(fig.data[0].link.value) >= 5

    assert len(rows) >= 6
    assert any(r["Direction"] == "Heat Input" for r in rows)
    assert any(r["Direction"] == "Heat Output" for r in rows)
