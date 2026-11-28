"""Tests for P-V thermodynamic processes, closed cycles, and van der Waals EOS."""

import math
import pytest

from thermoforge.calculators.ideal_gas import GAS_CONSTANT
from thermoforge.calculators.pv_processes import (
    PVProcessError,
    REAL_GASES,
    simulate_carnot_cycle,
    simulate_otto_cycle,
    simulate_pv_process,
)


def test_isothermal_expansion_analytical_work_and_vdw_deviation():
    res = simulate_pv_process(
        "isothermal",
        n_mol=1.0,
        t1_k=310.0,
        v1_m3=0.00025,
        v2_m3=0.0012,
        gas_formula="CO2",
    )
    expected_w = 1.0 * GAS_CONSTANT * 310.0 * math.log(0.0012 / 0.00025)
    assert res.boundary_work_j == pytest.approx(expected_w, rel=1e-6)
    # Near CO2 critical temp & small volume, attractive forces pull Z < 1
    assert res.compressibility_z_vdw is not None
    assert res.compressibility_z_vdw[0] < 0.9


def test_polytropic_adiabatic_cools_on_expansion():
    res = simulate_pv_process(
        "polytropic",
        n_mol=2.0,
        t1_k=1000.0,
        v1_m3=0.02,
        v2_m3=0.06,
        polytropic_k=1.4,
        gas_formula="N2",
    )
    expected_t2 = 1000.0 * ((0.02 / 0.06) ** 0.4)
    assert res.t2_k == pytest.approx(expected_t2, rel=1e-6)
    assert res.boundary_work_j > 0


def test_isobaric_and_isochoric_work():
    iso_p = simulate_pv_process("isobaric", n_mol=1.0, t1_k=300.0, v1_m3=0.02, v2_m3=0.04, gas_formula=None)
    assert iso_p.t2_k == pytest.approx(600.0, rel=1e-6)
    assert iso_p.boundary_work_j == pytest.approx(iso_p.p1_pa * 0.02, rel=1e-6)

    iso_v = simulate_pv_process("isochoric", n_mol=1.0, t1_k=300.0, v1_m3=0.02, v2_m3=0.02, t2_k_isochoric=600.0, gas_formula=None)
    assert iso_v.boundary_work_j == 0.0
    assert iso_v.p2_pa == pytest.approx(2.0 * iso_v.p1_pa, rel=1e-6)


def test_vdw_covolume_rejection():
    co2 = REAL_GASES["CO2"]
    with pytest.raises(PVProcessError):
        simulate_pv_process("isothermal", n_mol=1.0, t1_k=300.0, v1_m3=co2.vdw_b * 0.9, v2_m3=0.01, gas_formula="CO2")


def test_carnot_and_otto_cycle_efficiency():
    carnot = simulate_carnot_cycle(n_mol=1.0, t_hot_k=1200.0, t_cold_k=300.0, v1_m3=0.01, v2_m3=0.03)
    assert carnot.thermal_efficiency == pytest.approx(0.75, rel=1e-6)
    assert carnot.net_work_j / carnot.heat_added_j == pytest.approx(0.75, rel=1e-6)

    otto = simulate_otto_cycle(n_mol=1.0, t1_k=300.0, v1_m3=0.02, compression_ratio=8.0, t3_peak_k=1800.0, gamma=1.4)
    assert otto.thermal_efficiency == pytest.approx(1.0 - (1.0 / (8.0**0.4)), rel=1e-6)
    assert otto.net_work_j / otto.heat_added_j == pytest.approx(otto.thermal_efficiency, rel=1e-5)
