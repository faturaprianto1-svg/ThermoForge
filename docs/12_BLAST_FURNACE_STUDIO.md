# ThermoForge Blast Furnace Studio: Technical Note

**Document ID:** TF-STUDIO-001  
**Date:** 2026-11-26  
**Status:** Implemented & Verified  

## 1. Architecture Overview

Blast Furnace Studio extends ThermoForge cleanly while keeping the original `app/visualizations/blast_furnace_3d.py` intact for direct side-by-side comparison:

- **3D Studio Component (`app/visualizations/blast_furnace_studio.py`)**: Three.js (`v0.180.0`) WebGL cutaway model with 12 selectable industrial components, solid cross-section caps, calibrated non-overlapping hitboxes, camera presets (`Iso`, `Front`, `Side`, `Top`, `Reset`, `Focus`), 7 visualization modes, and instanced particle animations.
- **Streamlit Workstation (`app/studios/blast_furnace_studio_page.py`)**: Four-tab engineering interface wired into `app/main.py` alongside the original `"Blast Furnace 3D"` route.
- **Thermodynamic Data Layer (`data/thermodynamics/janaf/`, `thermoforge/thermodynamics/data_loader.py`)**: 16 official plain-text species tables downloaded from NIST-JANAF SRD 13 (`https://janaf.nist.gov/tables/*.txt`), stored with SHA-256 digests and phase transition boundaries.
- **Calculation & Simulation Layer (`thermoforge/thermodynamics/stoichiometry.py`, `reactions.py`, `operating_model.py`, `thermoforge/simulation/models/blast_furnace_thermo_model.py`)**: Elemental stoichiometry conservation (`TF-M06`), phase-segmented interpolation strictly inside valid temperature bounds, $\Delta_r H^\circ(T)$, $\Delta_r S^\circ(T)$, $\Delta_r G^\circ(T)$, $\ln K(T)$, non-standard $\Delta_r G(T, Q)$, Fe–C–O Baur–Glässner curves, and transparent scenario mass/energy estimates reusing `ideal_gas` and `sensible_heat`.

## 2. Scientific Honesty & Visual Simplifications

- **Illustrative 3D & Flows**: Furnace dimensions, rotating chute distribution, descending burden spheres, ascending gas particles, hot blast jets, cohesive softening cone, thermal gradient color bands, and tapping streams are **illustrative engineering visualizations**, NOT computational fluid dynamics (CFD) or finite-element thermal fields.
- **Indicative Zone Temperatures**: Zone temperature windows shown in the Component Explorer are indicative ranges that vary with industrial burden, blast enrichment, and operating practice.
- **Equilibrium vs. Kinetics**: Reaction Gibbs energy ($\Delta_r G < 0$) and equilibrium constants ($K$) indicate thermodynamic driving force only; they do not predict reaction rates, residence times, or actual industrial top-gas utilization.

## 3. NIST-JANAF SRD 13 Provenance & Missing Data

- **Primary Source**: NIST-JANAF Thermochemical Tables, 4th Edition (M. W. Chase, Jr., 1998), NIST Standard Reference Database 13, DOI: `10.18434/T42S31`.
- **Standard-State Convention**: `0.1 MPa (1 bar)` ideal gas standard pressure; `Tr = 298.15 K`; condensed pure phases assumed at unit activity unless noted.
- **Phase Stability Boundaries**: Tables are split strictly at transition markers (`ALPHA <-> GAMMA`, `GAMMA <-> DELTA`, `DELTA <-> LIQUID`, `CRYSTAL <-> LIQUID`). Solid `FeO(cr)` (`Fe-018.txt`) is capped at `1650 K` and non-stoichiometric `Fe0.947O(cr)` (`Fe-001.txt`) stops at its highest crystal grid point `1600 K`; liquid `FeO(l)` (`Fe-019.txt`) applies above `1650 K`; `SiO2(cr_quartz)` (`O-037.txt`) caps at `1696 K`.
- **Missing Species (`CaSiO3`)**: Calcium silicate (`CaSiO3`) is **not present in NIST-JANAF SRD 13**. Accordingly, `CaO + SiO2 -> CaSiO3` is intentionally blocked in the Reaction Workbench with an explicit missing-data warning instead of fabricating or substituting an undocumented value.

## 4. Running & Comparing Versions

```bash
cd ~/projects/ThermoForge
./.venv/bin/python -m pytest -q
./.venv/bin/streamlit run app/main.py
```

In the sidebar under **WORKSPACE DIRECTORY**:
- Select **Blast Furnace Studio (New)** for the new 3D Studio + NIST-JANAF Workbench + Scenario Balances + Provenance Audit.
- Select **Blast Furnace 3D (Original)** to inspect the preserved original implementation side-by-side.
