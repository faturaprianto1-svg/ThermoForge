# ThermoForge V1.0

Interactive thermodynamics, metallurgical balance, and blast furnace engineering workstation built with Python, Streamlit, Plotly, and Three.js.

## Overview

ThermoForge separates deterministic scientific computation (`thermoforge/`) from presentation (`app/`), pairing traceable reference datasets with worked step-by-step engineering derivations for students and metallurgical practitioners.

## Core Modules

1. **Engineering Unit Converter**
   - Converts quantities across 7 physical dimensions (`length`, `mass`, `time`, `pressure`, `energy`, `power`, `temperature`) with strict dimensional homogeneity.
   - Separates affine absolute temperature scales (`K`, `degC`, `degF`) from pure interval differences (`Delta T`), paired with worked conversion steps.
2. **Ideal Gas Law Solver (`TF-M01`)**
   - Solves pressure (`P`), volume (`V`), absolute temperature (`T`), or molar amount (`n`) from `PV = nRT` with NIST CODATA `R = 8.31446261815324 J/(mol*K)`, quick reference presets (`STP`, `NTP`, `SATP`, Furnace Zone), and stacked fraction step derivations.
3. **Sensible Heat Calculator (`TF-M02`)**
   - Computes constant-`cp` enthalpy changes (`dH = m * cp * (T2 - T1)`), linear enthalpy trajectories, and step-by-step derivations.
4. **Thermal Simulation Lab**
   - **Programmed Thermal Cycle:** Deterministic piecewise heating, holding, and cooling ramp integrator with phase markers and CSV export.
   - **Lumped-Capacitance Transient Heat Transfer (`TF-M04`):** Closed-form exponential transient response with thermal time constant (`tau = m*cp / (h*A)`) and CSV export.
5. **Engineering Visualizer (P-V Process & Real-Gas Lab)**
   - Simulates isothermal, polytropic/adiabatic, isobaric, and isochoric quasi-static pathways, analytical boundary work integrals, Carnot and Otto closed cycles, and van der Waals real-gas deviation using NIST Chemistry WebBook SRD 69 critical constants (`CO2`, `CO`, `N2`, `O2`, `CH4`, `H2O`).
6. **Blast Furnace Studio & Blast Furnace 3D**
   - **3D Studio & Explorer:** Interactive Three.js cutaway model (`12` selectable furnace zones/components, cross-section toggles, particle streams) plus the standalone `8`-stage conceptual Blast Furnace 3D explorer (`app/visualizations/blast_furnace_3d.py`).
   - **NIST-JANAF Reaction Workbench:** Evaluates standard reaction enthalpy, entropy, Gibbs energy, `log10(K)`, non-standard `dG = dG0 + RT ln(Q)`, and Fe-C-O Baur-Glaessner equilibrium curves inside verified single-phase temperature bounds (`16` NIST-JANAF SRD 13 species tables; missing species such as `CaSiO3(cr)` remain explicitly blocked rather than fabricated).
   - **Mass Balance, First-Law Heat Balance & 3-Mode Sankey Suite:** Solves closed elemental conservation (`Fe`, `Si`, `Ca`, `Al`, `C`, `O`, `N`, `H2O`) per `1,000 kg (1 tHM)` hot metal and `298.15 K` reference heat input/output accounting, coupled to three interactive Plotly Sankey modes (Creative & Playful, Professional Ledger, and Flexible Custom Builder with CSV export).
7. **ThermoForge Lab** connects course search to 72 exercises across 19 subject areas, from mineral processing to plant balances, inspection and project finance.

### Using ThermoForge Lab

Sign in and choose **Open Lab** on Overview or **Calculation → ThermoForge Lab**. The deep link is `?page=calculation&module=thermoforge-lab`. The thermal cycle simulator remains under **Simulation Lab**.

From Overview, enter a course code, name or topic and select **Cari mata kuliah**. Try **KKN**, **WI1101**, **MG2115**, **WI2004**, **TL234854**, **MG4025**, **MG5048**, **MG4113**, **NPV**, **Biot**, **Vickers**, **flotasi** or **Arrhenius**. Filter by campus and semester in Lab. **Lanjutkan proyek** opens your own projects. The directory contains 217 entries grouped into 70 topics. It covers [ITB Metallurgical Engineering 2024](https://six.itb.ac.id/pub/kur2024/125), [UPN Veteran Yogyakarta Metallurgical Engineering 2023](https://metalurgi.upnyk.ac.id/page/kurikulum-2023) and [ITS Materials Engineering 2023–2028](https://www.its.ac.id/tmaterial/program-sarjana/). All 217 course entries link to at least one exercise for a specific task. This count describes the directory. Individual exercises cover part of each syllabus. Course codes can repeat, even within one curriculum.

1. Choose a module. **Mulai contoh** loads a worked example. **Data sendiri** starts a blank measurement table. Confirm the sample code, date and specimen parameters.
2. Type readings, paste a table or import CSV/TSV (600 KB) or a simple XLSX workbook (2.5 MB). Select the sheet and map columns and source units. Use up to 1,000 readings and 50 source columns. Spreadsheet formulas use cached values. For decimal commas, separate columns with tabs or semicolons.
3. Review validation, then select a metric to inspect its calculation. Choose a saved sample from the same module or a labeled example for comparison. Saved comparisons retain a snapshot.
4. Choose the report sections. Export the data, method, provenance and selected comparison as CSV, save a graph as PNG or print the report to PDF.

On [ThermoForge Cloud](https://thermoforge-v1.streamlit.app/?page=calculation&module=thermoforge-lab), keep your registration tab open and follow the verification link on any device within 10 minutes. Your original tab opens **Overview** automatically. To sign in on your phone too, check the displayed email address and select **Continue to Overview**. Supabase Auth maintains your session across refreshes. Lab saves projects, measurements and comparison snapshots to your account. Wait for **Tersimpan di Supabase** before switching devices. Reopen Lab to load the latest version. Sign out on shared devices.

Moving from the original browser-only version? Create a cloud account with the same email, confirm it, and open Lab in your original browser. Choose **Impor proyek lama** to copy those projects. The local originals stay in that browser. Standalone installations default to SQLite accounts and browser-only projects. See [cloud setup and data migration](docs/14_SUPABASE_AUTH_SETUP.md).

**Two worked examples**

- **Neraca emas** uses dry kg and g/t. For 1,000 kg at 5 g/t and 50 kg concentrate at 80 g/t, recovery is 80%, mass yield is 5% and the tailings contain 1 g Au in 950 kg. Under **Bandingkan**, the reference concentrate has 90 g/t but only 40 kg. Recovery decreases by 8 percentage points. **Neraca tembaga** uses mass percent. A metric tonne is 1,000 kg and 1 g/t equals 0.0001% by mass. Confirm the units when importing. Legacy grade projects retain unlabelled mass percentages.
- **Pengayakan → Coba estimasi energi Bond** shows 9 kWh/t at F80 = 1,600 µm, P80 = 100 µm and Wi = 12 kWh/t. For measured data, first save a valid product sieve project. Open the feed project and select the product in **Bandingkan → Estimasi energi Bond**. Alternatively enter a sourced P80. Confirm that the two samples represent the same operation. The [Bond model](https://gmggroup.org/determining-the-bond-efficiency-of-industrial-grinding-circuits/) uses W = 10 × Wi × (1/√P80 − 1/√F80), with a metric work index and 0 < P80 < F80. This estimates specific energy. Actual motor power and consumption require measurement.
- The projects keep the original `grade` or `sieve` kind. Optional versioned `assay` metadata labels the element and display unit. Stored assays remain mass percent. A `bond` record contains the work index, sources, input revisions and estimate alongside the comparison snapshot. Reopen Lab to fetch changes made on another device. If the original product changes, select it again and recalculate to update the saved estimate. The archived curve remains available. These R1 projects use their original database types.

### R2 experiments

Pick a field under **Praktikum**. Every module includes simulated data and a CSV template. For personal measurements, use the units in the column headings and verify project parameters before analysis.

- **Ekstraksi** · Pelindian calculates metal in the current, pre-withdrawal volume plus metal in all earlier aliquots. Apply the blank correction before the dilution factor. Replacement solution must be metal-free. A 100 g sample containing 1% metal and 2 L at 0.4 g/L gives 0.8 g or 80% extraction without sampling. Elektrolisis integrates current and cell voltage over intervals and compares the incremental deposit with Faraday's law.
- **Material & korosi** · Diagram fasa requires a source, temperature and one binary tie line. Endpoints of 20 and 70 wt% with a 40 wt% alloy give 60% α and 40% β. Perlakuan panas pairs a time-temperature history with measured Vickers values at a common load. Blank HV cells are unmeasured. For Kekerasan Vickers, enter both diagonals in mm and load in kgf. Sample standard deviation needs multiple indentations.
- **Uji tarik** · Select at least three consecutive rising elastic readings. Inspect the range yourself. The tool withholds the modulus below R² = 0.99 and only reports Rp0.2 for an observed crossing of the parallel line shifted by 0.2% strain. **Laju korosi** checks material, baseline medium, temperature, density and exposure duration before comparing coupons. Record each intervention in its project name. Average mass loss cannot determine maximum pit depth.
- **Data eksperimen** · Statistika ulangan computes a sample standard deviation and a two-sided 95% Student interval per numbered group. The first group by number supplies the top metrics. Instrument uncertainty is recorded separately. Kalibrasi analitik fits an increasing straight line and blocks extrapolation before correcting dilution. Kinetika reaksi fits first-order and effective second-order models through the origin and compares residuals in conversion percentage points. Energi aktivasi estimates apparent Ea using ln k versus 1,000/T in kelvin at three or more distinct temperatures for the same model. Check residuals and experimental assumptions before inferring a mechanism.

For self-hosted Supabase, apply [the R2 migration](supabase/migrations/20261220051709_lab_r2_modules.sql) after the [existing migrations](docs/14_SUPABASE_AUTH_SETUP.md) and before deploying the updated component. It extends the project type check. Existing measurements, per-owner policies, Auth and SMTP remain unchanged.

### R3 process engineering and design

From **Praktikum**, pick a subject area or use **Cari mata kuliah**. The 79 R3 course entries share 20 exercises. A match indicates support for specific tasks within a course. All sample data and worked scenarios are educational simulations. The accompanying illustrations are generated assets. Inspection evidence must come from the user's own records.

- **Pabrik & tanur** · Start with **MG4113 → Neraca antarunit**. Each row connects the source to the destination. Unit 0 feeds or receives the main product, 1–98 are process units and 99 receives rejects. Internal recycle is allowed. Enter each energy and cost contribution once. The example has 100 t feed, 40 t product, 2,000 kWh and USD 320. Check 50 kWh/t and USD 8/t. Change the transfer from 50 to 49 t to see the two opposite local imbalances. The furnace exercise uses measured CO₂ production and reference heat at 298.15 K for CO combustion. Dry gas C and O residuals flag incomplete inventories. Coal analysis distinguishes as-received, dry and dry ash-free fractions.
- **Transport & kendali** · Pipe flow uses Darcy–Weisbach with a laminar friction factor below Re 2,300 and smooth-pipe Blasius for Re 4,000–100,000. Heat transfer uses measured h and a lumped transient only below Bi 0.1. The separate steady flux assumes a plate with a prescribed hot face. Control compares a measured step response with a constant target. Settling requires the entire remaining sample history to stay in the band, with at least three observations. Interpolation compares a linear segment and the three-point Lagrange estimate inside the data range.
- **Manufaktur** · Compare casting geometries with the squared Chvorinov rule and a sourced mold constant. Check area reduction against volume conservation. Compare arc energy per length and measured HV, or estimate equivalent coating thickness from total mass gain and area.
- **Inspeksi & sampel** · Record NDT findings and hypotheses separately. A project can contain one original PNG or JPEG up to 1,000,000 bytes. File metadata is retained. Use only permitted, non-sensitive evidence. The image appears in the project and printout. CSV includes its filename. The mode-I exercise assumes a long plate with a central through-crack, full width W and crack length 2a, using Y = √sec(πa/W) with a teaching limit of 2a/W ≤ 0.6. The sample splitter follows retained mass between stages. Mineral liberation counts free grains and target points separately.
- **Lingkungan & biaya** · Compare water, electricity, waste, emissions, costs and scrap metal losses per tonne against a shared product and system boundary. Compare scenario NPVs at a common base year, horizon, discount rate and price shift. Year zero includes investment, with end-year operating cash flows in constant USD. A 5 × 5 training matrix documents one hazard, controls and a local SOP. All inspection and safety decisions require competent professional review.

**Thermodynamic data.** Compare 2 CO + O₂ → 2 CO₂ and 2 H₂ + O₂ → 2 H₂O(g) per mole O₂, 1 bar, 500–6,000 K. The gas-phase Shomate fits use their individual temperature intervals. The integrated enthalpy includes the 298.15 K formation term once. NIST Chemistry WebBook SRD 69, Chase (1998), provides the values for [CO](https://webbook.nist.gov/cgi/cbook.cgi?ID=C630080&Units=SI&Mask=1#Thermo-Gas), [CO₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Units=SI&Mask=1#Thermo-Gas), [O₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Units=SI&Mask=1#Thermo-Gas), [H₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Units=SI&Mask=1#Thermo-Gas) and [H₂O](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Units=SI&Mask=1#Thermo-Gas).

For a self-hosted deployment, apply [the R3 project migration](supabase/migrations/20261220054143_lab_r3_processes.sql) after R2 and before publishing the app. It retains all prior project types, 1,000 rows per project, the 4 MiB JSON limit and per-owner policies. No change to Auth or SMTP is required.

### R4 materials, energy and quality

[Worked examples, methods and limits in Indonesian](docs/lab-r4.md) cover 12 exercises across 19 course entries. Eight entries originally marked for research are covered by specific R5 exercises below. A special-topics match covers only the quality control option. Course identities and semester filters stay unchanged.

- **Paduan & serbuk** includes alloy screening with explicit source permissions, a multistage element balance, sintered density and mass change during oxidation.
- **Energi & listrik** includes battery cycling, heat engine efficiency, four-terminal resistivity and toroidal magnetization.
- **Material & mutu** includes composite modulus bounds, accessible ceramic pores, polymer creep and an X-bar chart with known process parameters.

Try **MG5048 → Siklus baterai**. For A at cycle 50, discharge capacity is 162 mAh/g, coulombic efficiency is 98.18% and capacity retention is 90%. Reference B retains 95%. The comparison checks test conditions and observation endpoints. All examples are educational simulations.

For self-hosting, apply [the R4 migration](supabase/migrations/20261220094750_lab_r4_specialties.sql) after R3. It validates the expanded list of 45 project types before dropping the previous constraint. Gold and copper still share the grade project type. Ownership rules, payload limits and authentication are unchanged.

### R5 published measurements and materials

[Worked cases, references and limitations](docs/lab-r5.md) cover the eight previously unmapped research entries. **Biometalurgi** includes dissolved metal loads, pit depth, elemental inventories and binary mineral separation. **Bahan & lingkungan** includes axial load sharing, sliding wear, tree diversity and an interactive plate survey. Both Biomaterial courses link to both mechanics exercises. All eight cases have simulated inputs and require a source for imported measurements. The exercises address specific questions within the course. R6 adds the supporting courses below.

Try **TL234854 → Peta ketebalan pelat**. Select point 6. Thickness decreased from 10 to 9.1 mm, whereas the lowest final reading is 8.9 mm at point 10. Point 11 is missing. Comparisons require matching survey coordinates and uncertainty bounds.

For self-hosting, apply [the R5 migration](supabase/migrations/20261220101041_lab_r5_evidence.sql) after R4. It adds eight allowed project kinds and retains the earlier types, owner policies and size limits.

### R6 mathematics, physics, drawing and documentation

[Course map, worked examples and sources](docs/lab-r6.md) cover 32 supporting course entries across the three curricula. **Hitungan teknik** includes unit conversion, numerical slopes and integration, linear regression and work. **Fisika & gambar** covers isothermal gases, heat balances, dimensioned specimens and stream splitting. **Laporan & praktik** includes an editable bilingual glossary, reference list, figure checks and field notes.

Try **MG2115 → Sketsa spesimen** and switch rows to compare dimensions. **WI2004 → Glosarium dua bahasa** accepts free text and supports filtering in either language. For **TL234856 → Catatan lapangan**, use only approved, anonymized notes. Linking local evidence records a SHA-256 digest. The evidence file stays on the device. Table imports, notes and digests are saved with the project.

For self-hosting, apply [the R6 migration](supabase/migrations/20261220103807_lab_r6_support.sql) after R5. It accepts 65 project kinds for 66 exercises, preserving the shared grade kind for copper and gold. It retains row and size limits and leaves owner policies intact.

### R7 general courses and campus activities

[Course map, workflows and interpretation in Indonesian](docs/lab-r7.md) cover the final 14 course entries. **Etika & warga** offers a Pancasila case worksheet, a citizens’ forum and a reflection on ethics. **Kegiatan kampus** adds a civil service plan, a KKN project review and a weekly sports log. The worksheets check for missing entries without grading opinions, beliefs or physical fitness.

Try **1000143 → Capaian KKN**. The sample has three distinct outputs, two at or above target and one missing an evidence reference. Filter the results to show items requiring attention, select **Sunting keluaran 3** and enter an approved evidence code. The project stores the entered text. Use fictional cases and omit identifying or sensitive information. Export the outline as TXT, or use the regular CSV, PNG and printable report.

For self-hosting, apply [the R7 migration](supabase/migrations/20261220111221_lab_r7_common.sql) after R6. The expanded allowlist includes 71 project kinds for 72 exercises, retaining all older types, ownership policies, row limits and payload limits.

**Measurement assumptions**

Sieving uses recovered mass including the pan, with semi-log interpolation and no extrapolation. A mass discrepancy requires a written note. The balance assumes two dry products and conservation of metal. Corrosion estimates average uniform loss. Tensile results use original area and gauge length and report the measured peak. Verify procedures and results against your laboratory protocol.

The component is in `app/studios/lab/`. Its interface follows [DESIGN.md](DESIGN.md). Run `node --test test/*.test.mjs` with Node 20+ to exercise its calculations independently. No frontend build or Node installation is needed to run the app.

## Quick Start

### Prerequisites

- Python `>= 3.11`
- Internet connection for browser CDN assets when rendering 3D scenes (`three@0.180.0` via `cdn.jsdelivr.net`) and typography (`EB Garamond` and `JetBrains Mono` via Google Fonts).

### Installation & Local Run

```bash
git clone <your-repository-url>
cd ThermoForge
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app/main.py
```

Open `http://localhost:8501` in your browser.

### Running Tests

```bash
pip install pytest
pytest -q
```

### Public Web Deployment & Embedding

ThermoForge runs a Python computation backend (`thermoforge/`) over Streamlit, so it must be hosted on a Python or Docker runtime (static-only hosts such as GitHub Pages cannot execute the Python solvers).

- **Streamlit Community Cloud (Free):** Push this repository to GitHub, connect the repo on Streamlit Community Cloud, and set the main file path to `app/main.py`.
- **Docker Hosting (Render, Railway, Hugging Face Spaces, VPS):** Build with the included `Dockerfile` (`CMD` binds automatically to `${PORT:-8501}`).
- **Embedding Inside Another Website:** Once deployed over HTTPS, embed the live URL in any HTML, WordPress, or React page:

```html
<iframe
  src="https://your-thermoforge-url/?embed=true"
  width="100%"
  height="860"
  style="border: 1px solid #2E2924; border-radius: 10px;"
  loading="lazy"
  allow="fullscreen"
></iframe>
```

## Project Structure

```text
ThermoForge/
├── .github/workflows/ci.yml        # Automated CI pytest check
├── .streamlit/config.toml          # Workstation default theme & headless configuration
├── app/
│   ├── main.py                     # Multi-module Streamlit entry point
│   ├── studios/                    # P-V Lab, Blast Furnace Studio, Sankey, Steps, Founder pages
│   ├── ui/theme.py                 # Dark/Light editorial Garamond & bronze design system
│   └── visualizations/             # Three.js Blast Furnace 3D workspaces
├── assets/                         # Overview photography and founder portrait
├── data/thermodynamics/janaf/      # Imported NIST-JANAF SRD 13 tables & SHA-256 manifest
├── docs/                           # Architecture notes, models, and enhancement docs
├── test/                           # Unit, reference, physical conservation, and UI integrity tests
├── thermoforge/
│   ├── calculators/                # Units, Ideal Gas, Sensible Heat, P-V & van der Waals EOS
│   ├── core/                       # Physical unit definitions & homogeneity enforcement
│   ├── equipment/                  # Equipment metadata & specifications
│   ├── export/                     # CSV exporters
│   ├── simulation/                 # Registry, executor, thermal cycle & lumped heat transfer
│   └── thermodynamics/             # JANAF parser, stoichiometry, reactions, BF mass & heat balance
├── requirements.txt
├── pyproject.toml
└── LICENSE
```

## Scientific Sources & Disclosures

- **NIST-JANAF Thermochemical Tables (4th Edition):** M. W. Chase, Jr. (1998), NIST Standard Reference Database 13, DOI: `10.18434/T42S31`.
- **NIST Chemistry WebBook (SRD 69):** Critical properties for real-gas van der Waals comparison.
- **Model Boundaries:** 3D blast furnace visuals and gas/burden animations are educational conceptual illustrations rather than CFD simulations. Mass and heat balance outputs assume steady state (`1 tHM`, `298.15 K` reference), constant lumped-capacitance properties (`TF-M04`), and ideal gas behavior (`TF-M01`, `Z = 1.0`) unless van der Waals overlay is selected.

## Author & License

- **Author:** Fatur Humaidy Aprianto (Department of Metallurgical Engineering, Universitas Sultan Ageng Tirtayasa)
- **License:** MIT License ([LICENSE](LICENSE))
