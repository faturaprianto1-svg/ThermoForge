# Blast Furnace Research Simulator (Phases 1-5 Architecture)

Additive interactive research simulation module integrated inside **Blast Furnace 3D** (`app/main.py` -> `Blast Furnace 3D`), preserving Classic Blast Furnace 3D alongside the full interactive Research Facility Simulator.

## 1. Architectural Separation (`thermoforge/game/blast_furnace/`)

- **Facility & Researcher (`world.py`, `researcher.py`)**: 5 compact zones (`Raw Material Yard`, `Charging Station`, `Blast Furnace`, `Research Laboratory`, `Control & Archive Center`), analytical circle/box collision bounds, `[E]` proximity interactables, and articulated 1.75 m industrial PPE researcher controls (`WASD`, `Shift`, `Space`, `E`, `C`, plus touch controls).
- **Materials & Recipes (`materials.py`, `recipes.py`)**: 12 documented raw feeds (iron-bearing, reducing agents, fluxes) separating IUPAC stoichiometric compositions from explicit `"Unspecified"` commercial assays, Yard Inventory storage, burden ratio calculator, verbatim parameter preservation, and unique `BF-YYYY-NNNNNN` configuration IDs.
- **Smelting Engine & Server-UTC Session (`smelting.py`, `session.py`)**: Five sequential process stages (`Charging` `0-12%`, `Preheating` `12-30%`, `Reduction` `30-60%`, `Melting` `60-85%`, `Tapping` `85-100%`) over an authoritative `3,600 s` (60-minute) server-UTC cycle. Uses `evaluate_operating_scenario` and `compute_blast_furnace_balance` inside documented domain bounds with explicit fallback notices outside bounds. The 60-minute duration is explicitly modeled as a research-simulator operational cadence rather than literal industrial burden residence time.
- **Rarity Engine & Collectible Inventory (`rarity.py`, `inventory.py`)**: Uses `secrets.randbelow(100_000_000)` over exact integer allocations (`Common` `82,888,899`, `Uncommon` `17,000,000`, `Rare` `100,000`, `Epic` `10,000`, `Legendary` `1,000`, `Mythic` `100`, `Secret` `1`). Product archetype selection, product mass, and elemental estimates are strictly deterministic and independent of rarity. Atomic one-time claims assign `ITM-YYYY-NNNNNN` IDs and lock experiments against duplicate claims.
- **Laboratory Workbench & Campaign Archive (`laboratory.py`, `archive.py`)**: Model-derived elemental/XRF-style profile, flux stoichiometry and `"Unspecified"` slag basicity disclosures, conceptual solidification microstructure guides (explicitly marked non-empirical), persistent per-specimen research notes (`<= 2000` chars), searchable run-to-specimen lineage, campaign analytics, and CSV/JSON export.
- **Per-User Isolated Persistence (`store.py`)**: Transactional SQLite (`BEGIN IMMEDIATE`) and Supabase PostgREST backends keyed strictly by normalized authenticated `owner_email`, supporting survival across page reloads and container restarts.

## 2. Three.js Scene & Workstation UI (`app/`)

- **`app/visualizations/blast_furnace_world.py`**: Persistent `st.components.v2.component` (`isolate_styles=True`) preserving the existing Blast Furnace steel shell, refractory lining, bustle pipe, 12 radial tuyeres, hearth pools, tapping runners, and cutaway geometry while synchronizing 5-stage animations (`chute`, `bell`, `burden`, `blast`, `gas`, `reductionBandMesh`, `dripMesh`, and tapping runners) to server state.
- **`app/studios/blast_furnace_research_page.py`**: Callback-safe host for Zone 01 Yard, Zone 02 Charging Console, Zone 03 Furnace Control + 5-second `@st.fragment` telemetry, Zone 04 Research Laboratory Workbench, and Zone 05 Discovery Vault + Historical Archive.

## 3. Automated Test Suites

- `test/test_game_world_researcher.py`
- `test/test_game_materials.py`
- `test/test_game_store_isolation.py`
- `test/test_game_session.py`
- `test/test_game_rarity_inventory.py`
- `test/test_game_laboratory_archive.py`
- `test/test_v1_ui_integrity.py`
