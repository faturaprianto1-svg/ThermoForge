# ThermoForge System Architecture

**Document ID:** TF-ARCH-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Architecture Specification
**Last Updated:** October 2026

## 1. Purpose

This document defines the technical architecture of ThermoForge.

It describes the system components, module responsibilities, data flow, software structure, calculation interfaces, validation strategy, and planned integration of artificial intelligence.

The architecture is designed to support a reliable and extensible thermodynamic calculation platform, with a long-term emphasis on metallurgical engineering and scientific computing.

## 2. Architectural Principles

ThermoForge shall follow these principles.

### 2.1 Separation of Concerns

The user interface, calculation engine, thermodynamic data, input validation, and AI integration shall be separated into distinct components.

Each component shall have a clearly defined responsibility.

### 2.2 Scientific Determinism

Numerical results shall be produced by explicit mathematical models and deterministic calculation functions.

An AI model shall not independently invent numerical properties, equations, or calculation results.

### 2.3 Data Traceability

Thermodynamic properties and reaction data shall be traceable to their sources, including applicable units, phases, temperature ranges, and standard-state definitions.

### 2.4 Modularity

Individual calculators shall be implemented as independent modules wherever practical.

Adding a new calculator should not require unnecessary modifications to existing modules.

### 2.5 Validation Before Calculation

Inputs shall be validated before they are passed to the calculation engine.

The application shall reject invalid inputs and clearly communicate unsupported conditions.

### 2.6 Progressive Complexity

The system shall begin with fundamental engineering calculations before introducing advanced thermodynamic models and chemical equilibrium solvers.

More advanced features shall be implemented only when their equations, data requirements, and verification procedures have been established.

## 3. High-Level Architecture

ThermoForge shall initially use a modular, single-application architecture.

The application will run locally during early development. Its interface and calculation engine will operate within the same Python project while remaining logically separated.

The architecture consists of six principal layers:

1. Presentation Layer
2. Application Layer
3. Validation and Unit Management Layer
4. Calculation Engine
5. Thermodynamic Data Layer
6. Testing and Verification Layer

AI integration will be treated as an optional supporting capability rather than a required component of the numerical calculation pipeline.

### 3.1 Architecture Overview

The primary calculation workflow is:

User Input
|
v
Presentation Layer
|
v
Application Layer
|
v
Validation and Unit Management
|
v
Calculation Engine <---- Thermodynamic Data Layer
|
v
Result Validation
|
v
Presentation Layer
|
v
User Receives Results

The Testing and Verification Layer evaluates calculation functions independently of the interface.

AI integration may assist with interpreting user requests or explaining results, but all numerical calculations must pass through the validated calculation engine.

## 4. Component Responsibilities

### 4.1 Presentation Layer

**Proposed technology:** Streamlit

The presentation layer is responsible for interactions between the user and ThermoForge.

Responsibilities:

* Display the application interface.
* Provide navigation between calculators.
* Collect user inputs.
* Display equations and assumptions.
* Present calculated results.
* Display validation errors and warnings.
* Show supported scientific visualizations.

The presentation layer shall not contain the primary scientific calculation logic.

Calculation functions shall remain reusable outside Streamlit.

### 4.2 Application Layer

The application layer coordinates the workflow between the interface and the calculation engine.

Responsibilities:

* Receive calculation requests.
* Identify the requested calculator.
* Prepare validated inputs.
* Select the appropriate calculation model.
* Retrieve required thermodynamic data.
* Execute the calculation.
* Prepare structured results for presentation.

The application layer shall not independently redefine scientific equations.

### 4.3 Validation and Unit Management Layer

This layer checks whether the requested calculation can be performed safely and consistently within the model's defined scope.

Responsibilities:

* Check input types and required fields.
* Validate physical quantities.
* Verify dimensional consistency.
* Normalize supported input units.
* Convert temperatures correctly.
* Check model applicability.
* Identify missing thermodynamic data.
* Return clear errors or warnings.

SI units shall be the preferred internal representation.

Unit conversion shall distinguish absolute temperature from temperature differences.

For example, converting a temperature from degrees Celsius to kelvin requires an offset, whereas converting a temperature difference from degrees Celsius to kelvin does not.

Pressure calculations involving gas laws shall use absolute pressure rather than gauge pressure.

Unit conversion and dimensional validation shall be implemented using explicit, tested rules or a suitable unit-handling library.

### 4.4 Calculation Engine

The calculation engine is the scientific core of ThermoForge.

It shall contain independent Python modules for mathematical and thermodynamic calculations.

Responsibilities:

* Evaluate governing equations.
* Calculate numerical results.
* Return intermediate values where useful.
* Apply documented numerical methods.
* Handle expected numerical errors.
* Report unsupported calculation conditions.

The calculation engine shall not depend on Streamlit.

Each calculation function should accept explicit inputs and return structured results.

Illustrative function interfaces:

* `calculate_ideal_gas(...)`
* `calculate_sensible_heat(...)`
* `calculate_energy_balance(...)`
* `calculate_enthalpy_change(...)`
* `calculate_gibbs_energy(...)`

These interfaces are conceptual examples. Their final arguments and return types shall be defined during implementation.

### 4.5 Thermodynamic Data Layer

This layer stores and retrieves material properties, thermodynamic constants, reaction definitions, and supporting metadata.

Initial storage may use CSV and JSON files.

Responsibilities:

* Store supported property data.
* Store material and species identifiers.
* Store reaction definitions.
* Record units and reference conditions.
* Record phases and temperature ranges.
* Preserve bibliographic sources.
* Support data validation and version tracking.

Thermodynamic data shall remain separate from the calculation logic.

Illustrative data categories include:

* Physical constants.
* Species properties.
* Heat-capacity models.
* Standard enthalpy and entropy data.
* Reaction stoichiometry.
* Standard Gibbs energy data.
* Validated temperature-dependent property models.

A value shall not be treated as authoritative merely because it exists in a local data file.

Its source, units, applicability, and validation status must be documented.

### 4.6 Testing and Verification Layer

The testing layer verifies the correctness and stability of the calculation engine.

Proposed technology: pytest.

Responsibilities:

* Test individual calculation functions.
* Test unit conversions.
* Test boundary conditions.
* Test invalid inputs.
* Verify scientific reference cases.
* Detect unintended changes in existing results.
* Test data integrity.
* Test application integration.

Tests shall be independent of the graphical interface whenever possible.

A successful software test does not automatically prove that a scientific model is valid. Scientific verification must also examine the equations, assumptions, and reference data.

## 5. Proposed Project Structure

The following structure defines the intended organization of the initial project.

ThermoForge/
|
|-- README.md
|
|-- docs/
|   |-- 01_PROJECT_FOUNDATION.md
|   |-- 02_PRODUCT_REQUIREMENTS.md
|   |-- 03_SYSTEM_ARCHITECTURE.md
|   |-- 04_THERMODYNAMIC_MODELS.md
|   |-- 05_DATA_DICTIONARY.md
|   |-- 06_VALIDATION_AND_TESTING.md
|   |-- 07_AI_INTEGRATION.md
|   |-- 08_ROADMAP.md
|
|-- app/
|   |-- main.py
|   |-- pages/
|   |-- components/
|
|-- thermoforge/
|   |-- **init**.py
|   |
|   |-- core/
|   |   |-- **init**.py
|   |   |-- constants.py
|   |   |-- exceptions.py
|   |   |-- results.py
|   |
|   |-- units/
|   |   |-- **init**.py
|   |   |-- converter.py
|   |   |-- validation.py
|   |
|   |-- properties/
|   |   |-- **init**.py
|   |   |-- heat_capacity.py
|   |   |-- enthalpy.py
|   |   |-- entropy.py
|   |
|   |-- calculations/
|   |   |-- **init**.py
|   |   |-- ideal_gas.py
|   |   |-- sensible_heat.py
|   |   |-- energy_balance.py
|   |   |-- gibbs_energy.py
|   |
|   |-- data/
|   |   |-- **init**.py
|   |   |-- loader.py
|   |
|   |-- reactions/
|   |   |-- **init**.py
|   |
|   |-- equilibrium/
|   |   |-- **init**.py
|   |
|   |-- validation/
|       |-- **init**.py
|       |-- scientific_checks.py
|
|-- data/
|   |-- constants/
|   |-- species/
|   |-- reactions/
|   |-- materials/
|
|-- tests/
|   |-- unit/
|   |-- integration/
|   |-- regression/
|   |-- reference_cases/
|
|-- .gitignore
|
|-- requirements.txt

This structure is a target architecture rather than a requirement to create every file immediately.

Modules shall be added as their functionality is implemented. Empty directories and unused abstractions should be avoided during the initial development stage.

## 6. Calculation Interface and Result Representation

Calculation modules should follow a consistent interface.

Each calculation should receive explicit inputs, apply its defined model, and return a structured result.

Where applicable, the result should contain:

* Calculation identifier.
* Numerical result.
* Result unit.
* Governing equation.
* Input values.
* Intermediate values.
* Model assumptions.
* Warnings.
* Data references.
* Model or dataset version.

A calculation should not return only a bare number when additional information is required to interpret the result correctly.

### 6.1 Illustrative Result Structure

A future calculation result may follow this conceptual structure:

{
"calculation_id": "TF-003",
"status": "success",
"value": 12500.0,
"unit": "J",
"model": "constant_heat_capacity",
"assumptions": [
"Constant specific heat capacity",
"No phase transition"
],
"warnings": [],
"data_references": []
}

This example illustrates the proposed information structure. It is not a requirement to use this exact JSON representation internally.

The actual implementation shall use an appropriate Python data structure with validation and consistent field definitions.

## 7. Error Handling

The architecture shall distinguish between different categories of failure.

### 7.1 Input Errors

Examples:

* Missing required values.
* Invalid numerical input.
* Incompatible units.
* Non-physical input values.

These errors should be detected before the calculation is executed.

### 7.2 Model Errors

Examples:

* Unsupported phase.
* Invalid model selection.
* Temperature outside the documented model range.
* Missing parameters required by the governing equation.

These errors should prevent unsupported calculations from being presented as valid results.

### 7.3 Data Errors

Examples:

* Missing species.
* Missing reaction data.
* Invalid units in a dataset.
* Missing or inconsistent source metadata.

These errors should be reported explicitly.

### 7.4 Numerical Errors

Examples:

* Division by zero.
* Non-finite results.
* Failure of a numerical solver.
* Failure to converge within the defined criteria.

The application shall not silently replace numerical failures with plausible-looking values.

## 8. Thermodynamic Model Integration

Thermodynamic models shall be implemented as independent, documented components.

Each model should define:

* Governing equations.
* Required inputs.
* Output quantities and units.
* Assumptions.
* Applicable phases.
* Valid temperature and pressure ranges where known.
* Required material or reaction data.
* Numerical limitations.
* Verification cases.

The initial release shall prioritize simple, independently verifiable models.

Advanced models shall not be added solely because they are mathematically possible. Their data requirements and scientific applicability must also be established.

## 9. Future Metallurgical Architecture

ThermoForge shall be designed to accommodate future metallurgical calculations without prematurely implementing complex solvers.

Potential future modules include:

### 9.1 Reaction Thermodynamics

Responsibilities may include:

* Reaction stoichiometry.
* Standard reaction enthalpy.
* Standard reaction entropy.
* Standard Gibbs free energy.
* Temperature-dependent reaction properties.
* Reaction quotient and equilibrium constant calculations.

### 9.2 Iron Oxide Reduction

Potential species include:

* Hematite, Fe2O3.
* Magnetite, Fe3O4.
* Wüstite, commonly represented as Fe1-xO within its applicable stability range.
* Metallic iron, Fe.

The system shall account for phase stability, applicable thermodynamic data, and reaction definitions.

Wüstite shall not be treated as a universally stable stoichiometric FeO phase at all temperatures and oxygen potentials.

### 9.3 Oxygen Potential Analysis

Potential capabilities include:

* Oxygen partial pressure calculations.
* Oxygen chemical potential calculations.
* Oxygen-potential relationships.
* Temperature-dependent equilibrium relationships.
* T–log(pO2) diagrams for supported reactions.

The system shall define the relevant standard states and thermodynamic conventions before implementing these calculations.

### 9.4 Solar Thermochemical Reduction

Potential capabilities include:

* Thermodynamic feasibility assessment.
* Reaction equilibrium calculations.
* Temperature-dependent property analysis.
* Material mass balance.
* Theoretical oxygen removal.
* Theoretical iron yield.
* Energy demand estimation.
* Sensitivity analysis.

Thermodynamic feasibility shall be distinguished from reaction kinetics, heat-transfer limitations, reactor performance, and practical process efficiency.

A favorable Gibbs free energy does not by itself establish that a reaction will proceed rapidly or that a process is industrially feasible.

## 10. AI Integration Architecture

AI shall operate as an optional assistance layer.

Potential responsibilities include:

* Interpreting natural-language calculation requests.
* Mapping user requests to supported calculator identifiers.
* Asking for missing inputs.
* Explaining equations and assumptions.
* Summarizing calculated results.
* Helping users navigate documentation.
* Assisting with development and debugging.

AI shall not be the authoritative numerical calculation engine.

### 10.1 Controlled Calculation Workflow

The intended workflow is:

1. The user submits a calculation request.
2. The AI or application identifies the intended calculation.
3. Required inputs are collected.
4. The application validates the inputs.
5. The calculation engine executes the supported model.
6. The result and relevant metadata are returned.
7. The AI may explain the verified result.
8. The application presents the numerical result and assumptions.

If the request is unsupported or required data are unavailable, the application shall request clarification or report the limitation.

The AI shall not fabricate missing thermodynamic properties, reaction data, or validation results.

### 10.2 AI Output Constraints

The system should distinguish between:

* Verified numerical results.
* User-provided inputs.
* Retrieved reference data.
* Model assumptions.
* AI-generated explanations.
* Unverified hypotheses.

AI-generated scientific explanations shall not be presented as independently validated facts merely because they are confidently worded.

## 11. Security and Data Integrity

The initial application is expected to run locally.

The following principles shall still apply:

* External AI services shall receive only the data necessary for the requested operation.
* API credentials shall not be hardcoded into source files.
* Secrets shall be stored outside version control.
* External model outputs shall be treated as untrusted inputs.
* Thermodynamic reference data shall not be silently overwritten by AI-generated content.
* Changes to calculation logic shall be reviewed and tested.
* Data provenance shall be preserved where practical.

Any future cloud deployment shall require a separate review of authentication, authorization, data protection, logging, and operational security.

## 12. Technology Stack

The initial technology choices are:

| Component             | Technology         | Purpose                                                |
| --------------------- | ------------------ | ------------------------------------------------------ |
| Programming language  | Python             | Scientific computation and application logic           |
| User interface        | Streamlit          | Initial interactive application                        |
| Numerical computation | NumPy and SciPy    | Mathematical operations and selected numerical methods |
| Data processing       | Pandas             | Structured data handling                               |
| Visualization         | Plotly             | Scientific charts and interactive plots                |
| Unit testing          | pytest             | Automated testing                                      |
| Initial data storage  | CSV and JSON       | Transparent, versionable property data                 |
| Version control       | Git                | Change tracking and collaboration                      |
| Code editor           | Visual Studio Code | Development environment                                |

Additional libraries shall be introduced only when their benefits and dependencies are justified.

A dedicated unit-handling library may be introduced to improve dimensional safety.

Database systems, web APIs, and separate frontend frameworks may be considered when project requirements justify them.

## 13. Performance and Reliability

The initial application shall prioritize correctness and maintainability over premature optimization.

Requirements:

* Basic calculations should execute interactively under normal local operating conditions.
* Numerical operations shall avoid unnecessary repeated computation.
* Large datasets shall be handled with appropriate data-loading strategies.
* Numerical algorithms shall define suitable stopping criteria when iterative methods are used.
* Solver failures shall be reported.
* Important calculations shall be reproducible.
* Changes to numerical models shall be accompanied by relevant regression tests.

Performance targets for large equilibrium systems shall be established when those features are designed.

## 14. Implementation Strategy

Development shall proceed incrementally.

### Phase 1: Foundation

* Establish the Python project.
* Configure the development environment.
* Create the basic Streamlit application.
* Establish shared error handling and result conventions.
* Implement basic unit conversion.
* Configure automated tests.

### Phase 2: Fundamental Calculators

* Implement the ideal gas law.
* Implement sensible heat.
* Implement a basic first-law energy balance.
* Implement enthalpy change.
* Implement the supported Gibbs free energy calculations.
* Verify each calculation independently.

### Phase 3: Scientific Data Management

* Establish data schemas.
* Add source metadata.
* Implement data-loading and validation functions.
* Add regression and integration tests.

### Phase 4: Advanced Thermodynamics

* Introduce temperature-dependent properties.
* Implement supported reaction thermodynamics.
* Add reaction quotient and equilibrium calculations.
* Establish numerical solver validation procedures.

### Phase 5: Metallurgical Applications

* Add supported iron oxide reduction reactions.
* Implement oxygen-potential analysis.
* Generate validated T–log(pO2) diagrams.
* Add mass and energy balance modules.
* Investigate solar thermochemical reduction scenarios.

### Phase 6: AI Assistance

* Define structured AI-to-calculator interfaces.
* Add natural-language request interpretation.
* Connect AI explanations to verified calculation outputs.
* Implement safeguards against unsupported requests and fabricated data.

These phases define the intended direction. They do not imply that later capabilities already exist.

## 15. Architectural Decision Records

Major architectural decisions shall be documented as the project evolves.

Each record should include:

* Decision identifier.
* Date.
* Context.
* Decision.
* Alternatives considered.
* Consequences.
* Validation requirements.

Initial decisions:

**ADR-001: Python as the primary language**

Decision: Use Python for the initial calculation engine.

Reason: Python provides a mature ecosystem for scientific computation, data analysis, testing, and visualization.

**ADR-002: Streamlit as the initial interface**

Decision: Use Streamlit for the initial application.

Reason: It enables rapid development of a usable scientific interface without requiring a separate frontend framework.

**ADR-003: Separate numerical computation from AI**

Decision: Keep scientific calculation functions independent of AI-generated numerical answers.

Reason: Numerical correctness, reproducibility, and traceability must remain under explicit mathematical and software control.

**ADR-004: Separate thermodynamic data from calculation logic**

Decision: Store reference properties and reaction data separately from the functions that use them.

Reason: This improves maintainability, traceability, and the ability to update data without rewriting calculation logic.

## 16. Architecture Acceptance Criteria

The initial architecture shall be considered implemented when:

1. The interface and calculation logic are separated.
2. Core calculation functions can be tested without launching the interface.
3. Input validation occurs before unsupported calculations execute.
4. Results can include units, model assumptions, and relevant metadata.
5. Thermodynamic data can be maintained separately from calculation functions.
6. Automated tests cover the implemented calculations.
7. Errors are reported without silently substituting invented results.
8. The architecture supports the incremental addition of new calculators.
9. AI assistance, if implemented, cannot bypass the defined calculation and validation workflow.

---

**End of Document**
