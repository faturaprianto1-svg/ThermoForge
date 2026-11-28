# ThermoForge V1 Enhancements & Architecture Note

**Document ID:** TF-V1-001
**Date:** 2026-11-27
**Baseline Preserved:** Core unit conversion, ideal gas solver, sensible heat solver, simulation registry/executor, thermal profile, lumped-capacitance heat transfer, CSV export, NIST-JANAF SRD 13 reaction workbenches, and Blast Furnace Studio remain intact.

## 1. Visual Identity: Garamond Editorial Engineering

- **Primary Typography:** Standardized UI headings, navigation, cards, descriptions, explorer drawers, and Plotly figure titles on `"EB Garamond", "Garamond", "Adobe Garamond Pro", "Times New Roman", serif` in `app/ui/theme.py`, `app/visualizations/blast_furnace_3d.py`, `app/visualizations/blast_furnace_studio.py`, and `thermoforge/simulation/thermal_visualization.py`.
- **Numerical Precision:** Reserved `"JetBrains Mono", "IBM Plex Mono", "Consolas", monospace` with tabular figures strictly for metrics, unit tables, equation constants, and telemetry codes.
- **Refined Dark Workstation Palette:** Deep graphite (`#131518`), warm charcoal panels (`#1B1E23`), muted metallic gray borders (`#2E333B`), warm off-white text (`#ECE7DD`), muted copper primary accent (`#C17D54`), and restrained amber/slate highlights.
- **Lightweight Micro-Interactions:** Added CSS keyframe transitions (`tfPageEnter`, `tfResultReveal`, `tfGridDrift`, `tfPulseSage`, and animated sidebar geometric brand mark) guarded cleanly by `@media (prefers-reduced-motion: reduce)`.
- **Typographical Policy:** Strictly verified zero Unicode em dash characters (`U+2014`) across all active project files.

## 2. Founder Profile Page

- Added dedicated `Founder` navigation page implemented in `app/studios/founder_page.py`.
- Displays Fatur Humaidy Aprianto as **Founder, CEO, CFO & CMO of ThermoForge** (Department of Metallurgical Engineering, Universitas Sultan Ageng Tirtayasa), paired with the preserved portrait asset copied to `assets/founder/founder_portrait.jpeg` from `Founder, CEO, CFO & CMO of ThermoForge/Founder.jpeg` without artificial alteration.

## 3. Calculator, Overview, and Simulation Refinements

- **Overview:** Added editorial introduction banner using live actual registry/table/gas counts and structured launch cards across calculators, simulation labs, 3D furnace studies, Founder, and documentation.
- **Unit Converter:** Exposed explicit choice between **Absolute Temperature Scale** (`convert`) and **Temperature Difference (Delta T)** (`convert_temperature_difference`), with scale factor metric and updated dimensional spectrum formatting.
- **Ideal Gas & Sensible Heat:** Added equation blocks, explicit SI/assumption notes, animated result containers, and a constant-`cp` enthalpy trajectory Plotly plot for Sensible Heat (`TF-M02`).
- **Simulation Lab:** Separated registered model metadata (`SimulationRegistry`), input parameters, execution status indicators, CSV downloads, and Garamond/copper-themed Plotly charts.

## 4. Blast Furnace 3D Enhancements

- Preserved the existing Three.js scene geometry, cutaway lathe synchronization (`updateCutaway`), interactive `componentHitboxes`, dynamic `highlightMeshes`, camera controls, and Component Explorer interactions in `app/visualizations/blast_furnace_3d.py`.
- Added industrial anatomical assemblies around the existing furnace: annular hot-blast bustle main with 12 gooseneck blowpipe drops, 8 mantle support columns with foundation plinths, twin top gas uptakes with collector header and bleeder stack, charging hopper frame, cast-house runner troughs, and hearth illumination.
- Expanded the Component Explorer with English engineering metadata covering **Physical Location**, **Operational Relevance**, and **Display Limitations** alongside existing fields.
- Implemented an **8-Stage Conceptual Furnace Operation Sequence** (`Play`, `Pause`, `Prev`, `Next`, `Reset`, direct stage selectors `1` through `8`, progress bar, and explanatory text) illustrating: (1) Raw material charging, (2) Burden descent, (3) Hot blast injection, (4) Gas flow and heat exchange, (5) Reduction zone, (6) Melting and dripping, (7) Slag and hot metal accumulation, and (8) Tapping, explicitly labeled as an educational conceptual visualization rather than CFD or plant telemetry.
