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

ThermoForge shall evolve into an Integrated Engineering Simulation Platform.

The platform will provide a modular environment for engineering calculations, equipment representation, simulation execution, engineering analysis, visualization, and reporting.

The initial implementation shall retain a modular monolithic architecture within a single Python project.

Architectural components represent logical responsibilities and do not require independent applications, processes, or services.

The platform shall consist of nine principal architectural components:

1. Application Platform
2. Engineering Foundation
3. Engineering Domains
4. Equipment Platform
5. Simulation Platform
6. Data Platform
7. Visualization and Analysis
8. Export and Reporting
9. Verification and Testing

AI integration shall remain an optional supporting capability.

### 3.1 Architecture Overview

The conceptual architecture is organized as follows:

Application Platform
|
+-- Engineering Foundation
|
+-- Engineering Domains
|   |
|   +-- Thermodynamics
|   +-- Heat Transfer
|   +-- Metallurgical Engineering
|   +-- Future Engineering Domains
|
+-- Equipment Platform
|
+-- Data Platform
|
+-- Simulation Platform
|   |
|   +-- Simulation Models
|   +-- Simulation Registry
|   +-- Equipment-Model Mapping
|   +-- Simulation Executor
|   +-- Simulation Results
|
+-- Visualization and Analysis
|
+-- Export and Reporting
|
+-- Verification and Testing

This diagram represents logical responsibilities rather than a strict execution sequence.

Verification and Testing applies across the entire platform.

### 3.2 Application Platform

The Application Platform manages user interaction and application workflows.

It provides the interface through which users access engineering calculators, equipment, simulation workflows, analysis tools, and reports.

The initial implementation shall use Streamlit.

The application layer shall coordinate requests without containing the primary scientific equations.

### 3.3 Engineering Foundation

The Engineering Foundation provides shared capabilities required by multiple engineering domains.

Its responsibilities include:

- Unit management and conversion.
- Input validation.
- Shared physical constants.
- Common exceptions.
- Structured calculation results.
- Common engineering utilities.

Shared components must remain independent of specific user interface implementations.

The foundation shall not become a location for unrelated domain-specific calculations.

### 3.4 Engineering Domains

Engineering Domains contain the scientific and mathematical implementations of engineering disciplines.

Initial domains include:

- Thermodynamics.
- Heat Transfer.
- Metallurgical Engineering.

Future domains may include:

- Fluid Mechanics.
- Chemical Engineering.
- Mechanical Engineering.
- Process Engineering.

Each domain shall maintain its own governing equations, model assumptions, applicable conditions, and scientific verification requirements.

Domain calculations shall remain reusable independently of the application interface.

### 3.5 Equipment Platform

The Equipment Platform represents physical or conceptual engineering equipment.

Responsibilities include:

- Equipment metadata.
- Equipment specifications.
- Equipment identification.
- Equipment registration.
- Equipment library management.
- Equipment-model compatibility references.

Equipment representation and simulation behavior shall remain separate.

An equipment entity does not automatically constitute a validated physical simulation model.

### 3.6 Simulation Platform

The Simulation Platform manages the execution of mathematical models representing engineering systems or processes.

Responsibilities include:

- Simulation model interfaces.
- Simulation model registration.
- Equipment-model mapping.
- Simulation parameter handling.
- Simulation execution.
- Structured simulation results.
- Simulation metadata.

The Simulation Platform may use engineering domain calculations when required.

Simulation execution shall not independently redefine scientific equations already implemented in reusable calculation modules.

### 3.7 Data Platform

The Data Platform manages engineering data required by calculations and simulations.

Data categories may include:

- Physical constants.
- Material properties.
- Thermodynamic properties.
- Chemical species.
- Reaction definitions.
- Equipment specifications.
- Model parameters.
- Experimental reference data.

Data records shall preserve relevant metadata, including units, sources, phases, applicable ranges, reference conditions, and version information.

Data storage shall remain logically separate from calculation and simulation logic.

### 3.8 Visualization and Analysis

Visualization and Analysis transforms structured engineering results into interpretable representations.

Initial capabilities include:

- Temperature-time plots.
- Engineering charts.
- Simulation result visualization.
- Data tables.
- Comparison plots.

Future capabilities may include:

- Interactive equipment visualization.
- Three-dimensional equipment workspaces.
- Component selection.
- Equipment rotation and zoom.
- Cutaway visualization.
- Simulation animation.
- Sensitivity analysis.

Visualization shall consume structured results rather than independently implementing scientific calculations.

A visual representation does not establish the scientific validity of the underlying model.

### 3.9 Export and Reporting

Export and Reporting provides mechanisms to preserve and communicate engineering results.

Initial capabilities include:

- CSV export.
- Structured simulation result export.
- Engineering calculation reports.
- Simulation reports.

Exported results should preserve relevant inputs, units, assumptions, model information, and data provenance whenever available.

### 3.10 Verification and Testing

Verification and Testing evaluates software correctness and scientific reliability across the platform.

Responsibilities include:

- Unit testing.
- Integration testing.
- Regression testing.
- Boundary-condition testing.
- Reference-case verification.
- Data integrity testing.
- Simulation model verification.
- Scientific validation against experimental or industrial reference data.

Software correctness and scientific validity shall be treated as separate requirements.

### 3.11 Computational Architecture

ThermoForge shall distinguish between two primary computational responsibilities.

Calculation Engine:

- Evaluates explicit mathematical and physical equations.
- Performs deterministic engineering calculations.
- Produces structured calculation results.
- Exposes relevant intermediate values and assumptions.

Simulation Engine:

- Executes registered simulation models.
- Coordinates model parameters and equipment compatibility.
- Manages simulation workflows.
- Produces structured simulation results.

Simulation models may call reusable calculation functions.

The Calculation Engine shall not depend on the Simulation Engine.

### 3.12 Architectural Dependency Principles

The following dependency principles shall guide implementation:

1. The presentation layer shall not contain primary scientific calculation logic.
2. Engineering calculations shall not depend on Streamlit.
3. Equipment definitions shall remain independent of simulation implementations.
4. Simulation models shall use explicit interfaces and documented parameters.
5. Visualization shall consume structured results.
6. Export functionality shall consume structured results.
7. Engineering data shall remain separate from computational logic.
8. Shared foundation components shall avoid dependencies on higher-level application components.
9. Verification and Testing shall evaluate components independently wherever practical.

Circular dependencies shall be avoided.

### 3.13 AI Integration Boundary

AI may assist with:

- Natural-language input interpretation.
- Engineering explanations.
- Documentation.
- Workflow guidance.
- Result interpretation.

AI shall not replace authoritative calculation or simulation execution.

All numerical engineering results must originate from implemented computational models with documented assumptions and applicable validation procedures.

## 4. Component Responsibilities

This section defines the responsibilities, boundaries, and implementation requirements of each major architectural component.

The components shall communicate through explicit interfaces and structured data contracts.

### 4.1 Application Platform

**Initial technology:** Streamlit

The Application Platform manages user interaction and coordinates application workflows.

Responsibilities:

- Display the application interface.
- Provide navigation between engineering domains.
- Collect user inputs.
- Present equipment information.
- Initiate calculation and simulation workflows.
- Display results, assumptions, and warnings.
- Present engineering visualizations.
- Provide access to export functionality.

Boundaries:

- Shall not independently implement scientific equations.
- Shall not duplicate calculation logic.
- Shall not directly modify simulation results.
- Shall delegate validation and computation to their responsible components.

The initial Streamlit implementation shall remain replaceable without requiring changes to the underlying scientific calculation modules.

### 4.2 Engineering Foundation

The Engineering Foundation provides reusable technical capabilities shared across engineering domains.

Responsibilities:

- Manage engineering units.
- Perform unit conversions.
- Validate common input types and numerical values.
- Provide shared physical constants.
- Define common exceptions.
- Support structured calculation results.
- Provide reusable engineering utilities.

Unit management shall distinguish between absolute temperatures and temperature differences.

SI units shall be the preferred internal representation.

Dimensional consistency shall be checked wherever the calculation interface supports it.

Boundaries:

- Shall not contain unrelated domain-specific equations.
- Shall not depend on Streamlit.
- Shall not depend on individual equipment implementations.
- Shall remain reusable by multiple engineering domains.

### 4.3 Engineering Domains

Engineering Domains implement scientific equations, physical relationships, and discipline-specific computational methods.

Initial domains:

- Thermodynamics.
- Heat Transfer.
- Metallurgical Engineering.

Future domains may include fluid mechanics, chemical engineering, and process engineering.

Responsibilities:

- Implement governing equations.
- Define model assumptions.
- Validate model applicability.
- Perform engineering calculations.
- Expose intermediate calculation values where relevant.
- Return structured calculation results.
- Maintain scientific reference cases.

Illustrative calculation functions:

- `calculate_ideal_gas(...)`
- `calculate_sensible_heat(...)`
- `calculate_energy_balance(...)`
- `calculate_enthalpy_change(...)`
- `calculate_gibbs_energy(...)`

These interfaces are conceptual examples. Their actual signatures and result contracts shall be defined during implementation.

Boundaries:

- Scientific equations shall remain independent of the user interface.
- Calculation functions shall not require a simulation executor.
- Domain-specific assumptions shall be documented.
- Unsupported physical conditions shall produce explicit errors or warnings.

### 4.4 Equipment Platform

The Equipment Platform represents physical or conceptual engineering equipment.

Responsibilities:

- Define equipment metadata.
- Store equipment specifications.
- Identify equipment through stable identifiers.
- Register equipment instances or definitions.
- Provide equipment lookup and discovery.
- Support equipment-model compatibility references.

An equipment definition should describe what the equipment is, not automatically prescribe how it must be simulated.

Illustrative equipment:

- Blast Furnace.
- Electric Arc Furnace.
- Rotary Kiln.
- Heat Exchanger.
- Industrial Reactor.

Boundaries:

- Equipment definitions shall not embed unrelated simulation algorithms.
- Equipment metadata shall not be treated as experimental validation.
- Equipment specifications shall preserve units and applicable conditions.
- Equipment-specific models shall be associated through explicit compatibility mechanisms.

### 4.5 Simulation Platform

The Simulation Platform manages the execution of registered mathematical models.

Responsibilities:

- Define simulation model interfaces.
- Register simulation models.
- Associate compatible models with equipment.
- Accept and manage model parameters.
- Execute selected simulation models.
- Validate simulation execution requests.
- Return structured simulation results.
- Preserve simulation metadata and assumptions.

The Simulation Platform shall distinguish between model definition, model registration, equipment compatibility, and model execution.

Simulation models may call reusable calculation functions from Engineering Domains.

Boundaries:

- Shall not redefine scientific equations unnecessarily.
- Shall not assume every registered equipment entity has a validated simulation.
- Shall reject incompatible equipment-model assignments.
- Shall expose model assumptions and limitations.
- Shall preserve the original calculation module interfaces where adapters are used.

### 4.6 Data Platform

The Data Platform manages engineering information required by calculation and simulation workflows.

Responsibilities:

- Store engineering constants.
- Store material and species properties.
- Store thermodynamic data.
- Store reaction definitions.
- Store equipment specifications where applicable.
- Manage experimental reference datasets.
- Validate data structures and metadata.
- Preserve data sources and version information.

Each relevant data record should include:

- Identifier.
- Numerical value.
- Unit.
- Source or reference.
- Applicable phase or material condition.
- Temperature and pressure range where relevant.
- Reference state where applicable.
- Dataset version.
- Validation status.

Initial storage may use CSV and JSON.

A stored value shall not automatically be considered authoritative.

Data applicability and provenance must be checked before the value is used in a scientific calculation.

### 4.7 Visualization and Analysis

Visualization and Analysis transforms structured engineering outputs into interpretable representations.

Responsibilities:

- Generate engineering plots.
- Visualize temperature profiles.
- Display simulation outputs.
- Compare engineering results.
- Present numerical tables.
- Support sensitivity analysis when implemented.
- Provide future interactive equipment visualization.

Future capabilities may include:

- Three-dimensional equipment workspaces.
- Equipment rotation and zoom.
- Component selection.
- Cutaway representations.
- Simulation animation.

Boundaries:

- Shall consume structured calculation or simulation results.
- Shall not independently implement governing scientific equations.
- Shall not silently modify numerical results.
- Shall distinguish illustrative representations from physically validated models.

Visualization logic should remain reusable independently of the Streamlit interface wherever practical.

### 4.8 Export and Reporting

Export and Reporting provides structured mechanisms for communicating and preserving engineering results.

Responsibilities:

- Export simulation results.
- Export engineering calculation results.
- Generate structured CSV files.
- Produce engineering reports.
- Preserve calculation and simulation metadata.
- Include relevant units, assumptions, and model information.

Exported results should retain traceability to their inputs, computational methods, and datasets whenever that information is available.

Export functionality shall consume structured results rather than reproduce scientific calculations.

### 4.9 Verification and Testing

Verification and Testing evaluates the software correctness and scientific reliability of the platform.

Responsibilities:

- Unit testing.
- Integration testing.
- Regression testing.
- Input validation testing.
- Boundary-condition testing.
- Numerical stability testing.
- Data integrity testing.
- Scientific reference-case verification.
- Simulation model verification.
- Validation against appropriate experimental or industrial reference data.

Software tests shall be independent of the graphical interface whenever practical.

Scientific verification shall evaluate:

- Governing equations.
- Model assumptions.
- Parameter applicability.
- Reference data.
- Numerical methods.
- Physical consistency.
- Model limitations.

Passing software tests does not automatically establish scientific validity.

Scientific validation claims must be supported by appropriate evidence.

## 5. Proposed Project Structure

ThermoForge shall maintain a modular Python project structure that reflects the separation of responsibilities defined in this architecture.

The repository structure shall evolve incrementally as functionality is implemented.

This section distinguishes between:

1. Implemented modules: functionality currently available in the repository.
2. Planned modules: architectural capabilities intended for subsequent implementation.
3. Future extensions: capabilities that may be introduced as the platform matures.

The presence of a planned component in this document does not imply that its implementation already exists.

### 5.1 Current Repository Structure

The following structure reflects the implemented project organization.

ThermoForge/
|
|-- app/
|   |-- main.py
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
|   |-- 09_ARCHITECTURAL_DECISIONS.md
|
|-- thermoforge/
|   |-- __init__.py
|   |
|   |-- calculators/
|   |   |-- __init__.py
|   |   |-- ideal_gas.py
|   |   |-- sensible_heat.py
|   |
|   |-- core/
|   |   |-- __init__.py
|   |   |-- units.py
|   |
|   |-- equipment/
|   |   |-- __init__.py
|   |   |-- base.py
|   |   |-- blast_furnace.py
|   |   |-- registry.py
|   |   |-- specifications.py
|   |
|   |-- export/
|   |   |-- __init__.py
|   |   |-- simulation_export.py
|   |
|   |-- simulation/
|       |-- __init__.py
|       |-- base.py
|       |-- equipment_mapping.py
|       |-- execution.py
|       |-- heat_transfer.py
|       |-- registry.py
|       |-- result.py
|       |-- thermal_profile.py
|       |-- thermal_visualization.py
|       |
|       |-- models/
|           |-- __init__.py
|           |-- heat_transfer_model.py
|           |-- thermal_profile_model.py
|
|-- test/
|   |-- test_blast_furnace.py
|   |-- test_equipment_mapping.py
|   |-- test_equipment_registry.py
|   |-- test_equipment_simulation_integration.py
|   |-- test_equipment_specifications.py
|   |-- test_heat_transfer.py
|   |-- test_heat_transfer_model.py
|   |-- test_ideal_gas.py
|   |-- test_sensible_heat.py
|   |-- test_simulation_base.py
|   |-- test_simulation_executor.py
|   |-- test_simulation_export.py
|   |-- test_simulation_registry.py
|   |-- test_simulation_result.py
|   |-- test_thermal_profile.py
|   |-- test_thermal_profile_model.py
|   |-- test_units.py
|
|-- .agents/
|-- .claude/

The structure above represents the current functional modules and documented development tooling.

Local backup files, temporary files, virtual environments, and generated cache directories are intentionally excluded from the architectural structure.

### 5.2 Planned Engineering Domain Structure

As the platform expands, engineering calculations shall be organized into reusable domain modules.

A potential future organization is:

thermoforge/
|
|-- domains/
|   |
|   |-- thermodynamics/
|   |   |-- properties/
|   |   |-- reactions/
|   |   |-- equilibrium/
|   |
|   |-- heat_transfer/
|   |
|   |-- metallurgy/
|       |-- ironmaking/
|       |-- reduction/
|       |-- oxidation/
|
|-- data/
|   |-- constants/
|   |-- species/
|   |-- materials/
|   |-- reactions/
|   |-- reference_cases/
|
|-- validation/
|   |-- scientific_checks.py

This structure is conceptual and subject to refinement.

Domain modules shall only be introduced when their responsibilities and interfaces are sufficiently defined.

Existing calculator modules shall remain compatible during any future migration.

### 5.3 Planned Platform Extensions

The following capabilities are architectural targets rather than implemented modules.

**Data Platform**

Potential responsibilities:

- Thermodynamic property database.
- Material property database.
- Chemical species definitions.
- Reaction datasets.
- Experimental reference datasets.
- Data provenance and version management.

**Simulation Platform**

Potential extensions:

- Advanced process simulation.
- Coupled heat and mass transfer.
- Reaction-based simulation.
- Transient and steady-state models.
- Multi-equipment process workflows.

**Visualization and Analysis**

Potential extensions:

- Three-dimensional equipment workspace.
- Interactive equipment components.
- Cutaway visualization.
- Simulation animation.
- Advanced engineering plots.
- Sensitivity and parametric analysis.

**Engineering Domains**

Potential extensions:

- Chemical reaction thermodynamics.
- Chemical equilibrium.
- Iron oxide reduction.
- Oxygen potential analysis.
- Metallurgical process modeling.
- Solar thermochemical process modeling.

### 5.4 Repository Organization Principles

The project structure shall follow these principles:

1. Modules shall be introduced when their functionality is required.
2. Empty directories and speculative abstractions shall be avoided.
3. Existing public interfaces shall remain compatible unless an explicit architectural migration is approved.
4. Domain-specific calculations shall remain separated from application code.
5. Equipment definitions shall remain independent of simulation implementations.
6. Simulation execution shall remain separate from visualization.
7. Data storage shall remain separate from scientific computation.
8. Tests shall reflect the actual repository organization and implemented functionality.
9. Future modules shall be introduced through documented architectural decisions where necessary.

The repository structure is expected to evolve as ThermoForge progresses from its initial computational modules into a broader engineering simulation platform.

## 6. Calculation Interface and Result Representation

ThermoForge shall distinguish between calculation results and simulation results.

Both result types serve different computational responsibilities and shall maintain explicit, consistent data contracts.

### 6.1 Calculation Interface

Calculation modules implement mathematical and physical equations used by engineering domains.

Each calculation should:

- Receive explicit input parameters.
- Validate applicable input conditions.
- Apply a documented governing equation.
- Handle numerical errors explicitly.
- Return deterministic numerical results.
- Document relevant assumptions and limitations.

Calculation functions shall remain independent of the application interface and simulation execution framework.

The current implementation includes calculation modules for ideal gas behavior and sensible heat.

These modules currently return numerical values rather than standardized structured calculation result objects.

### 6.2 Calculation Result Contract

A future Calculation Result contract shall provide a structured representation of individual engineering calculations.

Where applicable, it should contain:

- Calculation identifier.
- Calculation status.
- Numerical outputs.
- Output units.
- Governing equation or computational method.
- Input values.
- Intermediate values.
- Model assumptions.
- Warnings.
- Data references.
- Model or dataset version.

The result structure shall support scientific traceability and reproducibility.

A calculation result may contain multiple outputs when required by the governing method.

The exact Python interface shall be defined during implementation.

The introduction of this contract shall preserve compatibility with existing calculation functions through explicit adapters or other documented integration mechanisms.

### 6.3 Simulation Result Contract

The Simulation Result contract represents the outputs of an executed simulation model.

The current implementation uses a structured Python dataclass with the following fields:

- `simulation_id`
- `model_name`
- `outputs`
- `units`
- `metadata`

Simulation outputs are represented as named numerical sequences.

Each output must have a corresponding unit.

Metadata stores descriptive information about the simulation method, assumptions, parameters, and other relevant execution details.

The current implementation validates identifiers, output structures, numerical values, units, and metadata.

The existing Simulation Result interface shall remain compatible with registered simulation models and export functionality.

### 6.4 Relationship Between Calculation and Simulation Results

Calculation Result and Simulation Result shall remain separate contracts.

A calculation represents an individual computational operation.

A simulation represents the execution of a model that may coordinate multiple computational operations.

Simulation models may invoke reusable calculation functions from one or more engineering domains.

The Simulation Engine shall collect and organize the required outputs into a Simulation Result.

The Simulation Result shall not be treated as a replacement for individual calculation results when detailed calculation traceability is required.

### 6.5 Result Traceability

Both result contracts should support traceability to their computational origins.

Relevant information may include:

- Original input parameters.
- Numerical outputs.
- Units.
- Governing equations or model identifiers.
- Computational assumptions.
- Warnings.
- Data sources.
- Dataset versions.
- Software or model versions.

The level of detail shall reflect the computational method and available information.

Missing provenance information shall not be fabricated.

### 6.6 Result Integrity

Result structures shall validate their required fields and numerical values.

Non-finite numerical outputs shall not be accepted as valid engineering results.

Units shall be explicitly associated with numerical outputs.

Structured results should not silently modify the numerical values produced by calculation or simulation engines.

Any future changes to result contracts shall preserve compatibility or introduce an explicitly documented migration.

### 6.7 Illustrative Calculation Result

The following example illustrates a possible future calculation result:

{
    "calculation_id": "TF-003",
    "status": "success",
    "outputs": {
        "enthalpy_change": 12500.0
    },
    "units": {
        "enthalpy_change": "J"
    },
    "method": "constant_heat_capacity",
    "assumptions": [
        "Constant specific heat capacity",
        "No phase transition"
    ],
    "warnings": [],
    "data_references": []
}

This example is conceptual and does not represent an existing implemented Python class.

The actual implementation shall use an appropriate validated data structure.

## 7. Error Handling

ThermoForge shall implement explicit error handling across its application, engineering, equipment, calculation, and simulation components.

Errors shall be detected as close as possible to their source. Components shall report failures clearly and preserve sufficient context for diagnosis.

The architecture distinguishes between input validation, configuration and registration errors, model execution errors, result integrity errors, data errors, and numerical errors.

The current implementation uses a combination of built-in Python exceptions and domain-specific exceptions. A unified application-wide exception hierarchy has not yet been implemented.

### 7.1 Input Validation Errors

Input validation errors occur when supplied values do not satisfy the requirements of a calculation, simulation, or component.

Examples include:

* Missing required parameters.
* Invalid input types.
* Non-finite numerical values.
* Zero or negative values where the governing equation requires positive quantities.
* Physically invalid input conditions.
* Incompatible units.

The current implementation performs input validation in calculation functions, simulation models, equipment specifications, and unit conversion utilities.

Built-in exceptions such as `TypeError` and `ValueError` are used alongside domain-specific exceptions such as `IdealGasError`, `SensibleHeatError`, and `UnitConversionError`.

Validation requirements shall be documented together with the corresponding calculation or component.

### 7.2 Configuration and Registration Errors

Configuration and registration errors occur when equipment, simulation models, or their relationships are incorrectly defined.

Examples include:

* Registering an object of an unsupported type.
* Registering duplicate equipment or simulation model identifiers.
* Requesting an unknown equipment or simulation model.
* Assigning a simulation model more than once to the same equipment.
* Attempting to execute a model that is not assigned to the selected equipment.

The current equipment and simulation registries validate object types, identifiers, duplicate registrations, and references.

These errors currently use built-in exceptions, primarily `TypeError`, `ValueError`, and `KeyError`.

### 7.3 Model Execution Errors

Model execution errors occur when a calculation or simulation cannot be completed under the supplied conditions.

Examples include:

* Missing parameters required by a model.
* Unsupported physical conditions.
* Violations of model applicability limits.
* Failures raised by an underlying calculation function.
* Unexpected failures during model execution.

The Simulation Executor shall coordinate model execution without concealing errors originating from the calculation or simulation components.

Models shall communicate failures through explicit exceptions. The execution layer shall not silently substitute default results or fabricated values when a model fails.

Model-specific assumptions, applicability limits, and parameter requirements shall be documented.

### 7.4 Result Integrity Errors

Result integrity errors occur when generated results do not satisfy the platform's result contract.

Examples include:

* Missing output variables.
* Mismatched output and unit definitions.
* Empty output sequences.
* Non-finite numerical values.
* Invalid result metadata.
* A simulation model returning an unsupported result object.

The current `SimulationResult` implementation validates output structure, unit correspondence, numerical finiteness, and metadata types.

The Simulation Executor also verifies that simulation models return a valid `SimulationResult` instance.

Result validation shall remain independent of visualization and export operations. Invalid results must not be presented as valid engineering outputs.

### 7.5 Data Errors

Data errors may occur when engineering calculations depend on incomplete, inconsistent, or invalid datasets.

Potential examples include:

* Missing material properties.
* Missing thermodynamic species or reaction data.
* Inconsistent units in external datasets.
* Invalid phase or temperature-range definitions.
* Missing source references or provenance metadata.
* Conflicting property values from different data sources.

The current implementation has basic unit and input validation but does not yet include a comprehensive material-property or thermodynamic database.

Future data components shall validate data structure, units, applicability, provenance, and source consistency before supplying values to engineering calculations.

Missing engineering data shall not be replaced with undocumented assumptions.

### 7.6 Numerical Errors

Numerical errors occur when mathematical operations produce invalid results or numerical procedures fail to satisfy their defined requirements.

Examples include:

* Division by zero.
* Non-finite numerical results.
* Overflow or invalid mathematical operations.
* Numerical instability.
* Failure of an iterative solver.
* Failure to converge within defined criteria.

The current implementation explicitly rejects non-finite values in several calculation, simulation, and result-validation components.

Advanced numerical solver failures and convergence management remain future requirements as the platform introduces more complex thermodynamic and metallurgical models.

Numerical failures shall be reported explicitly. The platform shall not silently replace invalid results with plausible-looking values.

### 7.7 Error Reporting and Diagnostic Context

Error messages shall provide sufficient information to identify the source and nature of a failure.

Where applicable, diagnostic information should include:

* Component or calculation identifier.
* Equipment and simulation model identifiers.
* Relevant input parameters.
* Expected input constraints.
* The nature of the validation or execution failure.
* Additional numerical or solver information when available.

Error reporting shall preserve the distinction between invalid input, unsupported model conditions, missing engineering data, and computational failure.

Detailed diagnostic information may be exposed to development and engineering users, while the application interface may present concise and understandable messages.

### 7.8 Future Exception Architecture

As the platform expands, a consistent exception architecture may be introduced to organize errors across engineering domains.

Potential categories include:

* `ThermoForgeError`: common application-level exception.
* `InputValidationError`: invalid user or model inputs.
* `ConfigurationError`: invalid equipment or simulation configuration.
* `ModelExecutionError`: failure during model execution.
* `DataIntegrityError`: invalid or inconsistent engineering data.
* `NumericalError`: numerical computation failure.

These categories are architectural proposals, not currently implemented exception classes.

The introduction of a shared exception hierarchy shall preserve compatibility with existing exceptions and public calculation interfaces.

## 8. Thermodynamic Model Integration

ThermoForge shall provide a modular architecture for implementing, verifying, and integrating thermodynamic calculation models.

Thermodynamic calculations shall be implemented independently of the application interface. Each calculation component shall define its governing equations, input requirements, output quantities, units, assumptions, and applicable conditions.

The architecture shall distinguish between individual calculation functions, thermodynamic data components, and higher-level simulation models.

The current implementation provides elementary calculation functions and unit conversion utilities. A comprehensive thermodynamic property database and integrated thermodynamic engine remain future development objectives.

### 8.1 Thermodynamic Calculation Architecture

Thermodynamic calculation components shall be organized around clearly defined engineering responsibilities.

The architecture shall support:

* Independent calculation functions.
* Reusable physical constants and engineering data.
* Explicit input and output definitions.
* Consistent unit conventions.
* Input and numerical validation.
* Documented model assumptions and applicability limits.
* Independent verification of calculation results.

Calculation functions shall remain independent of the application interface and visualization components.

The calculation layer shall provide deterministic results for identical valid inputs and model configurations.

Higher-level simulation models may reuse these calculation functions without duplicating their governing equations.

### 8.2 Current Calculation Models

The current calculation foundation includes the following implementations.

#### 8.2.1 Ideal Gas Calculations

The ideal gas calculator provides four functions:

* `calculate_pressure()`
* `calculate_volume()`
* `calculate_temperature()`
* `calculate_amount()`

These functions implement the ideal gas equation:

PV = nRT

The implementation uses the universal gas constant:

R = 8.314462618 J/(mol K)

The calculator expects absolute temperature in kelvin, pressure in pascals, volume in cubic meters, and amount of substance in moles.

The current model assumes ideal gas behavior and does not account for real-gas deviations, intermolecular interactions, or non-ideal equations of state.

#### 8.2.2 Sensible Heat Calculations

The sensible heat calculator implements:

Delta H = m cp (T2 - T1)

The function `calculate_sensible_heat()` returns the enthalpy change in joules.

Its current assumptions include:

* Constant specific heat capacity over the temperature interval.
* No phase transformation.
* Constant material identity and phase.
* Mass and specific heat capacity expressed in compatible SI units.
* Absolute temperatures expressed in kelvin.

The implementation supports both positive and negative enthalpy changes, representing heating and cooling respectively.

Temperature-dependent heat capacity, latent heat, and phase transformation enthalpy are not currently implemented in this calculator.

#### 8.2.3 Unit Conversion

The current unit conversion utility is implemented in `thermoforge/core/units.py`.

It defines registered units through a `Unit` data structure containing:

* Unit symbol.
* Physical dimension.
* Conversion factor.
* Conversion offset.

The current registry supports length, mass, time, pressure, energy, power, and temperature.

Conversions are permitted only between units belonging to the same registered physical dimension.

The unit conversion utility currently operates independently of individual calculation functions. Automatic input normalization and dimensional validation across all calculation interfaces remain future integration requirements.

### 8.3 Governing Equations and Model Assumptions

Each thermodynamic calculation model shall document its governing equation and associated assumptions.

At minimum, documentation shall identify:

* Mathematical formulation.
* Definitions of all variables.
* Required input quantities.
* Output quantities.
* Units and sign conventions.
* Physical assumptions.
* Applicable conditions.
* Known limitations.

Simplified equations shall not be presented as universally applicable physical models.

For example, the ideal gas equation shall not be assumed valid for every gas and operating condition. Likewise, constant-specific-heat calculations shall not be used to represent phase transformations or temperature-dependent heat capacity without an appropriate extension.

When a model requires more advanced physical treatment, the applicable formulation and supporting data shall be established before implementation.

### 8.4 Input Requirements and Unit Consistency

Thermodynamic calculations shall use explicit and consistent unit conventions.

The platform shall progressively establish a common unit-handling approach across calculation components.

Input validation shall address:

* Numerical data types.
* Finite numerical values.
* Required physical constraints.
* Dimensional compatibility where applicable.
* Valid temperature and pressure definitions.
* Required parameter completeness.

Absolute temperature and temperature differences shall be treated according to their physical meaning.

Unit conversion shall not be assumed to occur automatically unless the calculation interface explicitly implements it.

Future calculation interfaces should support validated input quantities and explicit unit definitions to reduce dimensional inconsistency.

### 8.5 Thermodynamic Data Architecture

Advanced thermodynamic calculations require reliable physical-property and reaction data.

The future data architecture shall support:

* Chemical species and phase identification.
* Molecular and molar properties.
* Heat capacity as a function of temperature.
* Enthalpy and entropy data.
* Standard Gibbs free energy data.
* Formation properties and reference states.
* Reaction stoichiometry.
* Temperature-dependent thermodynamic properties.
* Data sources and provenance.
* Applicable temperature and pressure ranges.

Thermodynamic data shall be associated with clearly defined units, reference states, phases, and source information.

Data selection shall account for the applicability of the underlying thermodynamic model and the consistency of the selected dataset.

The current implementation contains the universal gas constant and user-supplied specific heat capacity values, but does not yet provide a comprehensive thermodynamic property database.

### 8.6 Model Applicability and Scientific Limitations

Every calculation model shall define the conditions under which its results are scientifically applicable.

The platform shall distinguish between:

* Mathematical correctness of an implemented equation.
* Numerical correctness of the computed result.
* Physical applicability of the model.
* Reliability of the input data.
* Experimental or literature-based validation.

A calculation returning a finite numerical result does not automatically establish its physical validity.

Models shall not be applied beyond documented assumptions without an appropriate extension or justification.

Where model applicability is uncertain, the application shall communicate the limitation rather than presenting the result as universally valid.

### 8.7 Verification and Validation

Thermodynamic calculation models shall undergo verification before being integrated into the production calculation workflow.

Verification activities may include:

* Analytical reference calculations.
* Literature-based benchmark cases.
* Dimensional consistency checks.
* Limiting-case evaluation.
* Numerical boundary testing.
* Input validation testing.
* Regression testing.

The current ideal gas and sensible heat calculators include tests for expected numerical results and invalid inputs.

The unit conversion utility includes tests for compatible conversions and rejection of incompatible dimensions.

These tests provide implementation-level verification for the supported cases. They do not constitute comprehensive experimental validation of all thermodynamic models.

Future advanced models shall require documented benchmark cases and appropriate scientific validation evidence.

### 8.8 Integration with the Simulation Platform

The Thermodynamic Calculation layer and the Simulation Platform shall remain separate architectural components.

Thermodynamic calculation functions shall provide reusable engineering calculations.

Simulation models shall coordinate multiple calculations, process defined parameters, and produce structured simulation results through the established `SimulationModel` interface.

A simulation model may call one or more thermodynamic calculation functions as part of its execution.

The existing Simulation Platform includes adapters for heat transfer and thermal profile calculations. The ideal gas and sensible heat calculators have not yet been integrated as dedicated simulation models.

Future integration shall preserve existing calculation interfaces and the `SimulationResult` contract.

The application interface shall not directly duplicate governing equations that belong in the calculation layer.

### 8.9 Future Thermodynamic Capabilities

The architecture shall accommodate progressively more advanced thermodynamic calculations.

Potential capabilities include:

* Temperature-dependent heat capacity and enthalpy.
* Thermodynamic properties of pure substances and mixtures.
* Reaction enthalpy and entropy.
* Gibbs free energy calculations.
* Chemical equilibrium calculations.
* Real-gas equations of state.
* Phase stability analysis.
* Oxygen partial pressure and oxygen chemical potential.
* Temperature-dependent reaction equilibrium.
* Thermodynamic property diagrams.

Advanced capabilities shall be introduced only when their governing equations, required data, assumptions, and verification requirements are sufficiently established.

The initial implementation shall prioritize scientifically transparent models with independently verifiable results.

## 9. Future Metallurgical Architecture

ThermoForge shall support a dedicated metallurgical engineering domain built upon the shared Engineering Foundation, Calculation Engine, Data Platform, Equipment Platform, and Simulation Platform.

The Metallurgical Domain shall organize specialized models and workflows for chemical reactions, material properties, metallurgical processes, and process analysis.

Its architecture shall prioritize reusable scientific models rather than isolated application-specific calculations.

The capabilities described in this section represent planned architectural extensions. They shall not be interpreted as currently implemented functionality.

### 9.1 Metallurgical Domain Architecture

The future Metallurgical Domain shall consist of interoperable functional components.

Potential components include:

* Chemical Species and Material System.
* Reaction Definition and Stoichiometry.
* Reaction Thermodynamics.
* Thermodynamic Property Evaluation.
* Chemical Equilibrium.
* Iron Oxide Reduction Models.
* Oxygen Potential and Phase Stability Analysis.
* Metallurgical Mass and Energy Balances.
* Process-Specific Simulation Models.

Each component shall have a defined responsibility and interface.

The domain architecture shall reuse shared platform services wherever possible.

For example:

* Material and species definitions shall use shared data structures and validation mechanisms.
* Reaction models shall reuse thermodynamic property calculations.
* Process models shall reuse reaction and material balance calculations.
* Simulation workflows shall use the established SimulationModel interface.
* Results shall follow established result representation and export conventions.

Metallurgical calculations shall not be implemented directly inside the user interface.

The architecture shall also avoid coupling scientific equations to specific equipment implementations.

### 9.2 Chemical Species and Material System

A future metallurgical data system shall provide consistent representations of chemical species, material phases, and thermodynamic properties.

Potential entity categories include:

* Chemical species.
* Pure substances.
* Solid phases.
* Gas-phase species.
* Liquid phases.
* Non-stoichiometric compounds.
* Multicomponent materials.
* Reaction systems.

Each species or material record should support relevant information such as:

* Unique identifier.
* Chemical formula.
* Chemical composition.
* Physical phase.
* Molar mass.
* Thermodynamic property references.
* Applicable temperature and pressure ranges.
* Standard-state definition.
* Data source and provenance.

Thermodynamic properties may include:

* Heat capacity.
* Enthalpy.
* Entropy.
* Gibbs free energy.
* Formation properties.
* Temperature-dependent property correlations.

Material properties shall be associated with their applicable phases and reference states.

The system shall distinguish between pure stoichiometric compounds and materials with composition-dependent or non-stoichiometric behavior.

For example, wüstite shall support an appropriate non-stoichiometric representation rather than being universally treated as an ideal stoichiometric FeO compound.

The data architecture shall allow future extensions without requiring changes to unrelated calculation modules.

### 9.3 Reaction Thermodynamics

The Reaction Thermodynamics component shall provide reusable calculations for supported chemical reactions.

Potential responsibilities include:

* Reaction definition.
* Stoichiometric coefficient representation.
* Reaction balancing.
* Standard reaction enthalpy.
* Standard reaction entropy.
* Standard reaction Gibbs free energy.
* Non-standard reaction Gibbs free energy.
* Reaction quotient.
* Equilibrium constant.
* Temperature-dependent reaction properties.

Reaction definitions shall identify the participating chemical species, their physical phases, and their stoichiometric coefficients.

Every reaction shall satisfy the applicable elemental balance requirements before thermodynamic evaluation.

The calculation architecture shall distinguish between:

* Standard-state reaction properties.
* Non-standard reaction properties.
* Reaction quotient.
* Chemical equilibrium conditions.

Temperature-dependent reaction properties shall use thermodynamic data and equations that are consistent with the selected reference states and phase definitions.

Where applicable, the relationship between Gibbs free energy and reaction equilibrium shall be represented through explicitly documented thermodynamic formulations.

Reaction calculations shall not silently assume that all participating species are in standard states.

The Reaction Thermodynamics component shall provide reusable results to higher-level metallurgical models.

### 9.4 Iron Oxide Reduction Models

The Iron Oxide Reduction component shall provide specialized models for analyzing the reduction of iron-bearing materials.

Potential chemical species include:

* Hematite, Fe2O3.
* Magnetite, Fe3O4.
* Wüstite, Fe1-xO.
* Metallic iron, Fe.
* Hydrogen, H2.
* Water vapor, H2O.
* Carbon monoxide, CO.
* Carbon dioxide, CO2.
* Solid carbon, C.

Potential reaction pathways include:

* Iron oxide reduction by hydrogen.
* Iron oxide reduction by carbon monoxide.
* Reduction involving solid carbon.
* Supported gas-solid redox reactions.
* Multistage iron oxide reduction pathways.

The model shall define each reaction explicitly and use balanced stoichiometric equations.

Potential analytical capabilities include:

* Reaction Gibbs energy.
* Reaction equilibrium.
* Reduction pathway comparison.
* Oxygen removal.
* Theoretical metallic iron production.
* Reactant and product mass balance.
* Temperature-dependent reaction analysis.

The system shall account for the stability ranges and composition of relevant solid phases.

The existence of an iron oxide species in the material database shall not automatically imply that the phase is stable under every operating condition.

The model shall distinguish thermodynamic reaction feasibility from reaction kinetics and actual reduction conversion.

### 9.5 Oxygen Potential and Phase Stability

The Oxygen Potential component shall support the analysis of oxygen chemical potential and its relationship with equilibrium conditions.

Potential capabilities include:

* Oxygen partial pressure calculations.
* Oxygen chemical potential calculations.
* Oxygen potential relationships.
* Equilibrium oxygen pressure.
* Temperature-dependent phase stability.
* Reduction and oxidation equilibrium analysis.
* Temperature–oxygen potential diagrams.

For supported ideal-gas oxygen models, the chemical potential relationship may be expressed as:

μO2 = μO2°(T) + RT ln(pO2/p°)

The standard-state convention and pressure ratio shall be explicitly defined.

The system shall consistently distinguish between molecular oxygen chemical potential and oxygen chemical potential expressed per mole of oxygen atoms.

Oxygen potential calculations shall reuse the Reaction Thermodynamics and Thermodynamic Property components.

Temperature–logarithmic oxygen partial pressure diagrams shall only be generated when the relevant reactions, thermodynamic data, standard states, and phase assumptions are sufficiently defined.

The architecture shall support phase stability analysis without assuming that a single equilibrium relationship describes every possible metallurgical system.

### 9.6 Solar Thermochemical Process Models

The Solar Thermochemical component shall integrate metallurgical reaction models with process-level mass and energy analysis.

Its initial application may focus on solar-driven iron oxide reduction.

Potential capabilities include:

* Selection of supported reduction pathways.
* Temperature-dependent reaction thermodynamics.
* Equilibrium oxygen potential.
* Theoretical oxygen removal.
* Theoretical iron production.
* Reactant and product mass balance.
* Preliminary energy demand estimation.
* Sensitivity analysis.
* Comparison of selected reduction pathways.

The component shall reuse existing metallurgical capabilities rather than implementing independent versions of reaction thermodynamics, material properties, or equilibrium calculations.

Future process-level models may incorporate:

* Solar thermal energy input.
* Concentrated solar energy assumptions.
* Reactor operating temperature.
* Sensible heating requirements.
* Reaction enthalpy requirements.
* Thermal losses.
* Material conversion assumptions.
* Process energy boundaries.

The architecture shall distinguish between theoretical thermodynamic requirements and actual process energy consumption.

The following concepts shall remain separate:

**Thermodynamic feasibility**

Determines the favorability of a reaction under specified thermodynamic conditions.

**Chemical equilibrium**

Determines the equilibrium state under the assumptions and constraints of the selected model.

**Reaction kinetics**

Describes the rate and mechanism of chemical transformation.

**Heat and mass transfer**

Describes transport processes that influence actual reactor behavior.

**Process performance**

Evaluates practical operation, energy utilization, conversion, and system losses.

A favorable Gibbs free energy does not independently establish acceptable reaction kinetics, sufficient heat transfer, or industrial process feasibility.

### 9.7 Integration with the Engineering Platform

The Metallurgical Domain shall integrate with the broader ThermoForge architecture through defined interfaces.

Its relationship with the platform shall follow these principles:

* The Calculation Engine shall execute reusable mathematical and thermodynamic calculations.
* The Data Platform shall provide validated species, material, and thermodynamic property data.
* The Metallurgical Domain shall organize specialized reaction and process models.
* The Equipment Platform shall represent physical equipment and its specifications.
* The Simulation Platform shall coordinate model execution and produce structured simulation results.
* The Visualization and Analysis components shall present calculated results independently of the underlying equations.

A metallurgical process model may be associated with one or more equipment types when its physical scope and assumptions are compatible.

An equipment definition shall not contain duplicated reaction equations or thermodynamic calculations.

For example, an ironmaking equipment model may use several metallurgical simulation models depending on the intended analysis.

Similarly, a single metallurgical model may be reusable across multiple equipment configurations when the governing physical assumptions remain applicable.

The architecture shall preserve the separation between equipment identity, simulation model identity, and calculation implementation.

### 9.8 Scientific Data and Model Governance

Metallurgical calculations shall follow the scientific integrity and data governance principles established by the platform.

Each implemented model shall document:

* Governing equations.
* Required input quantities.
* Output quantities.
* Unit conventions.
* Thermodynamic reference states.
* Material and phase assumptions.
* Applicable operating conditions.
* Numerical methods where applicable.
* Data sources.
* Known limitations.
* Verification and validation status.

Thermodynamic property datasets shall retain sufficient provenance to support reproducibility.

Where calculations depend on external datasets, results should retain the relevant dataset and model version identifiers.

Missing or unsupported property data shall not be silently replaced with arbitrary values.

The system shall distinguish between:

* Verified scientific data.
* Retrieved reference data.
* User-provided data.
* Estimated parameters.
* Model assumptions.
* Unvalidated calculations.

A model producing a numerical result shall not automatically be considered experimentally validated.

Advanced equilibrium and phase stability calculations shall require suitable scientific benchmarks and documented verification procedures.

### 9.9 Implementation Strategy and Future Extensions

The Metallurgical Domain shall be implemented progressively according to scientific dependencies and platform readiness.

A potential implementation sequence is:

1. Establish chemical species and material representations.
2. Establish reaction definitions and stoichiometric validation.
3. Implement supported thermodynamic property calculations.
4. Implement reaction enthalpy, entropy, and Gibbs free energy.
5. Implement reaction quotient and equilibrium calculations.
6. Establish supported iron oxide reduction pathways.
7. Implement oxygen potential calculations.
8. Develop temperature–oxygen potential diagrams.
9. Integrate metallurgical mass and energy balances.
10. Develop solar thermochemical process analysis.

The implementation sequence may be adjusted according to data availability, verification requirements, and scientific priorities.

Potential future extensions include:

* Multicomponent thermodynamic systems.
* Advanced chemical equilibrium solvers.
* Non-stoichiometric solid solution models.
* Phase stability calculations.
* Gas-solid reaction models.
* Oxygen carrier redox cycles.
* Advanced heat and mass transfer integration.
* Coupled thermodynamic and kinetic simulations.
* Reactor-specific metallurgical process models.

Each extension shall be introduced only when its governing equations, required data, assumptions, and validation strategy are sufficiently established.

The Metallurgical Domain shall remain modular so that new metallurgical applications can be introduced without compromising the shared engineering platform.

## 10. AI Integration Architecture

Artificial intelligence shall be implemented as an optional assistance layer within the ThermoForge platform.

Its purpose is to improve the accessibility and interpretation of engineering capabilities without becoming an authoritative source of numerical calculations, reference properties, or scientific validation.

The AI architecture shall follow the principle:

**AI interprets. Application services coordinate. Engineering models compute. Verified data supports the result. Scientific validation establishes applicability.**

AI integration shall remain modular and shall not be a mandatory dependency of the platform's core engineering functions.

### 10.1 Architectural Position and Responsibilities

The AI integration shall operate above the application service layer through controlled interfaces.

Its potential responsibilities include:

* Interpreting natural-language engineering requests.
* Identifying relevant engineering domains and supported operations.
* Extracting candidate input parameters and units.
* Identifying missing or ambiguous information.
* Requesting clarification from users.
* Explaining documented equations, assumptions, and model limitations.
* Summarizing structured calculation and simulation results.
* Supporting engineering scenario exploration.
* Assisting users with technical documentation and platform navigation.

The AI layer shall not independently execute authoritative engineering calculations or establish the scientific validity of a model.

The platform shall preserve full access to supported engineering functionality when AI services are unavailable or disabled.

### 10.2 Separation of AI and Deterministic Computation

AI services and engineering computation shall remain architecturally independent.

The AI layer may interpret requests and prepare structured inputs, but numerical execution shall be delegated to the appropriate application services and engineering models.

The calculation and simulation layers shall remain responsible for:

* Input and parameter validation.
* Unit and dimensional consistency.
* Model applicability constraints.
* Reference data retrieval.
* Mathematical and numerical execution.
* Structured result generation.
* Error and warning reporting.

AI-generated arithmetic shall not replace deterministic calculation functions.

Likewise, AI-generated explanations shall not be treated as experimental verification, numerical validation, or proof of physical model applicability.

This separation shall allow engineering calculations to remain reproducible, testable, and independently verifiable without requiring an AI provider.

### 10.3 AI Orchestration and Controlled Tool Integration

The AI layer may interact with platform capabilities through explicitly defined application interfaces.

A proposed logical workflow is:

1. The user submits an engineering request.
2. The AI interprets the request and identifies the intended operation.
3. Candidate parameters and units are extracted.
4. The application validates the requested operation and its inputs.
5. The application verifies that the requested model and required data are available.
6. An authorized application service invokes the appropriate calculation or simulation model.
7. The engineering layer returns a structured result.
8. The AI may interpret and explain the returned result.
9. The application presents the result, assumptions, warnings, and relevant metadata.

Permitted AI tool operations may include:

* Listing available calculators, equipment, and simulation models.
* Retrieving documented model requirements.
* Checking supported units.
* Retrieving approved reference properties.
* Requesting supported calculations or simulations.
* Retrieving completed engineering results.

All tool requests shall be treated as untrusted inputs and validated by the application before execution.

The AI layer shall not bypass application services to invoke arbitrary internal functions or directly modify engineering data.

### 10.4 Unsupported Operations and Missing Information

The platform shall distinguish between supported, incomplete, and unsupported engineering requests.

When required inputs are missing or ambiguous, the application or AI layer may request clarification.

When a requested calculation or simulation has not been implemented, the system shall explicitly report that limitation.

The AI may explain the underlying theory, identify required equations and data, or describe the implementation requirements for a future model.

It shall not fabricate an execution result or imply that an unsupported model has been evaluated.

Missing thermodynamic properties, material data, reaction parameters, and validation evidence shall not be invented to complete an analysis.

### 10.5 Scientific Reliability and Output Governance

AI-generated content shall be distinguishable from engineering data and computational results.

The platform should preserve the distinction between:

* User-provided inputs.
* Retrieved reference data and their provenance.
* Deterministic calculation and simulation results.
* Model assumptions and applicability conditions.
* Application-generated warnings and errors.
* AI-generated interpretations and explanations.
* Unverified engineering hypotheses.

AI-generated explanations shall not modify the original numerical result or silently replace its associated metadata.

Scientific claims shall be supported by documented equations, approved data, relevant references, or explicitly stated assumptions where applicable.

The AI layer shall communicate uncertainty and limitations rather than presenting unsupported conclusions as established engineering facts.

Scientific verification and validation shall remain independent responsibilities of the engineering platform.

### 10.6 AI Provider Abstraction

The AI integration shall use a provider-independent architectural boundary.

Provider-specific implementations shall be separated from application services, engineering domains, equipment models, and calculation modules.

A provider interface may support operations such as:

* Natural-language request interpretation.
* Structured input extraction.
* Clarification requests.
* Engineering result explanation.
* Technical documentation assistance.

The initial implementation may use a single AI provider.

However, provider replacement shall not require fundamental changes to the deterministic calculation engine, simulation engine, or engineering domain models.

Multiple providers and advanced orchestration capabilities may be introduced when justified by technical and operational requirements.

### 10.7 Security, Privacy, and Operational Constraints

AI integration shall follow the platform's security and data integrity principles.

The AI layer shall not automatically receive unrestricted access to:

* Arbitrary code execution.
* Local file operations.
* System commands.
* Direct database modification.
* Unrestricted network access.
* External services unrelated to the requested operation.

If an external AI provider is introduced:

* API credentials shall be stored outside source code and version control.
* Secrets shall not appear in application logs or error messages.
* Only information necessary for the requested operation should be transmitted.
* External transmission of user data shall be disclosed appropriately.
* Provider errors, timeouts, and rate limits shall be handled explicitly.
* Provider outputs shall be treated as untrusted external data.

AI service failures shall be isolated from engineering calculation and simulation failures.

AI usage controls, request limits, caching, and cost monitoring may be introduced according to operational requirements.

### 10.8 Implementation Strategy

AI capabilities shall be introduced progressively and shall not delay the development of core engineering functionality.

The implementation sequence should prioritize:

1. Stable calculation, simulation, and data interfaces.
2. Structured engineering requests and results.
3. Application-level input validation and permission boundaries.
4. A provider-independent AI interface.
5. Controlled tool integration for supported operations.
6. Result interpretation and technical assistance.
7. AI evaluation, monitoring, and advanced scientific assistance.

The initial platform shall remain usable without an external AI service.

AI integration shall only be considered operational when its interfaces, permissions, failure handling, and scientific reliability controls have been implemented and tested.

Detailed AI capabilities, provider requirements, privacy controls, and evaluation procedures are specified in `07_AI_INTEGRATION.md`.

## 11. Security and Data Integrity

### 11.1 Security Architectural Principles

Security and data integrity are cross-cutting responsibilities of the
engineering platform. They must be considered across application inputs,
calculation execution, simulation results, data storage, exports, and
external integrations.

The architecture distinguishes three related responsibilities:

1. Security protects the platform against unauthorized access, actions,
   and execution.
2. Data integrity protects information against unauthorized, accidental,
   or unintended modification and corruption.
3. Scientific integrity ensures that engineering data, assumptions,
   calculations, and results remain technically accountable.

These responsibilities are related but must not be treated as
interchangeable.

The initial application operates primarily in a local environment.
Security requirements must evolve as the platform introduces external
services, persistent storage, user accounts, and cloud deployment.

### 11.2 Repository and Secret Management

The repository must not contain credentials, API keys, access tokens,
private certificates, or other sensitive configuration values.

Current implementation:

- The `.gitignore` file excludes `.env` files and Streamlit secrets.
- No active API credential integration has been identified in the
  inspected application and engineering modules.
- No dedicated credentials management service is currently implemented.

Security requirements:

- Credentials must remain outside version control.
- Sensitive configuration must be supplied through an appropriate
  environment or secrets management mechanism.
- Credentials must not appear in application logs, error messages,
  generated reports, or client-side interfaces.
- Repository changes must be reviewed for accidentally introduced
  secrets.
- Ignore rules must not be treated as a replacement for checking
  whether sensitive files are already tracked.

Status: Partially implemented.

### 11.3 Input Validation and Execution Boundaries

All engineering inputs must be validated before they reach calculation
or simulation logic.

Current implementation includes:

- Numeric and physical input validation in thermodynamic calculators.
- Unit compatibility validation in the unit conversion module.
- Equipment metadata and specification validation.
- Simulation result structure and numeric value validation.
- Simulation model registration and execution constraints.
- CSV export validation for numeric values, column lengths, and headers.

The application interface provides input widgets, but interface-level
constraints must not replace validation within engineering modules.

Security requirements:

- Reject invalid types, non-finite values, and unsupported inputs.
- Avoid executing arbitrary user-provided expressions or code.
- Do not introduce unrestricted system command execution.
- Keep calculation and simulation execution within explicitly defined
  interfaces.
- Validate external data before allowing it to enter engineering
  calculations.

The inspected source code does not currently contain identified uses
of dynamic `eval` or `exec`, subprocess execution, or direct operating
system command execution.

Status: Partially implemented.

### 11.4 File Handling and Export Security

File handling must preserve data integrity and prevent unsafe content
from entering or leaving the platform.

Current implementation:

- Simulation results can be exported through a CSV generation module.
- CSV values are validated as finite numeric values.
- Column lengths and duplicate headers are checked.
- The CSV generator returns text rather than writing directly to the
  filesystem.
- The Streamlit application provides a download mechanism for thermal
  profile results.
- No file upload workflow has been identified in the inspected
  application.

Additional requirements:

- User-supplied file uploads must be validated before processing.
- File size, extension, content format, and parsing limits must be
  controlled when upload functionality is introduced.
- Exported data must preserve meaningful column names and units.
- CSV headers must be protected against spreadsheet formula injection.
  CSV quoting alone does not guarantee protection against formula
  interpretation by spreadsheet applications.
- Future report generation must distinguish engineering results from
  explanatory or illustrative content.

Status: Partially implemented.

### 11.5 Engineering Data Integrity

Engineering data must remain consistent, traceable, and protected
against unintended modification.

The architecture requires:

- Explicit units and dimensions for engineering quantities.
- Validation of numerical inputs and outputs.
- Consistent result structures.
- Controlled changes to calculation logic.
- Regression testing after changes to existing models.
- Preservation of compatibility with established calculation
  interfaces where required.

Current implementation provides numeric validation, unit conversion,
structured simulation results, and automated tests.

However, a frozen data structure does not automatically guarantee
deep immutability of nested objects. Future result and data
architectures should consider defensive copying or immutable
representations where necessary.

No persistent engineering database or centralized material property
repository has been implemented at this stage.

Status: Partially implemented.

### 11.6 Data Provenance and Traceability

Engineering results must be reproducible and supported by identifiable
inputs, assumptions, model definitions, and data sources.

Future engineering datasets should record:

- Data source and reference.
- Material or species identification.
- Units and measurement basis.
- Applicable temperature and pressure ranges.
- Data version and revision history.
- Uncertainty or reliability information where available.
- Approval and validation status.

Simulation metadata should provide sufficient context to identify
the model and relevant operating assumptions.

AI-generated information must never silently overwrite approved
engineering reference data.

The current SimulationResult structure supports string-based metadata,
but comprehensive source tracking and dataset version management
remain future capabilities.

Status: Planned.

### 11.7 External Service and AI Security

External services and AI providers introduce additional security,
privacy, and data governance requirements.

No active external AI provider integration or API credential
management has been identified in the inspected application code.

Future requirements include:

- Transmit only information necessary for the requested operation.
- Obtain appropriate authorization before transmitting user data.
- Keep provider credentials outside source code and client-side
  interfaces.
- Treat external responses as untrusted input.
- Validate all returned information before using it in engineering
  workflows.
- Prevent AI systems from modifying approved reference data or
  executing unrestricted system operations.
- Apply appropriate request limits, timeout handling, and error
  isolation.
- Evaluate provider data retention and processing policies.
- Keep AI service failures separate from deterministic calculation
  failures.

AI must not become an authoritative source of engineering constants,
thermodynamic properties, or validated numerical results.

Further AI security requirements are defined in
`07_AI_INTEGRATION.md`.

Status: Planned.

### 11.8 Future Deployment Security

Local execution is the initial deployment approach. Introducing
multi-user access, external services, persistent databases, or cloud
deployment requires a separate security assessment.

Future deployment requirements include:

- Authentication and authorization.
- Role-based access control where appropriate.
- Secure communication and transport encryption.
- Database access restrictions and backup policies.
- Audit logging and security monitoring.
- Protection of user data and engineering records.
- Dependency and vulnerability management.
- Secure configuration and deployment procedures.
- Recovery procedures for data loss or service failure.

Security controls must be introduced according to the actual
deployment environment and associated risks.

The platform must not claim production-grade security or cloud
readiness before these controls have been implemented and verified.

Status: Planned.

## 12. Technology Stack

### 12.1 Technology Selection Principles

Technology selection must support the platform's architectural
principles, including modularity, scientific reproducibility,
maintainability, and controlled complexity.

The platform should prefer:

- Mature and well-maintained technologies.
- Minimal dependencies where standard language capabilities
  are sufficient.
- Reproducible development and execution environments.
- Clear separation between application, computation,
  simulation, and visualization technologies.
- Technologies that can evolve without forcing unnecessary
  changes to established engineering interfaces.

A technology being installed in the development environment
does not automatically mean it is integrated into the application.

This section distinguishes currently used technologies,
installed dependencies, and planned extensions.

### 12.2 Current Programming Environment

The current development environment consists of:

| Component | Technology | Status |
| --- | --- | --- |
| Programming language | Python 3.12.3 | In use |
| Operating environment | Linux through WSL | In use |
| Version control | Git 2.43.0 | In use |
| Code editor | Visual Studio Code | Development environment |

Python is the primary implementation language for engineering
calculations, simulation models, application logic, and testing.

The repository is maintained using Git, with the current
development branch representing the engineering simulation
platform development effort.

### 12.3 Application and Interface Technologies

The current application uses:

| Technology | Purpose | Status |
| --- | --- | --- |
| Streamlit 1.66.0 | Interactive application interface | In use |

Streamlit provides the initial application interface for
engineering calculators, simulation inputs, result presentation,
and interactive workflows.

The application architecture must avoid coupling engineering
calculations directly to Streamlit-specific functionality.

This separation preserves the possibility of introducing
alternative interfaces without rewriting established
calculation and simulation logic.

### 12.4 Scientific Computing and Numerical Technologies

The current engineering implementation primarily uses Python
standard library capabilities.

Examples include:

- `math` for mathematical operations and numerical validation.
- `dataclasses` for structured engineering data.
- `abc` for abstract interfaces.
- `collections.abc` for collection and interface validation.

The development environment also contains the following
scientific computing libraries:

| Library | Installed Version | Current Integration Status |
| --- | --- | --- |
| NumPy | 2.5.4 | Not identified in direct source imports |
| SciPy | 1.18.1 | Not identified in direct source imports |

These libraries may support future numerical algorithms,
matrix operations, optimization, interpolation, and
differential equation solvers.

Their presence in the environment must not be interpreted
as evidence that the application already uses them.

### 12.5 Data Handling and Visualization

Current data and visualization technologies include:

| Technology | Purpose | Status |
| --- | --- | --- |
| Python standard library `csv` | CSV generation | In use |
| Python standard library `io` | In-memory export handling | In use |
| Plotly 7.1.0 | Interactive scientific visualization | In use |
| Pandas 3.0.6 | Structured data processing | Installed; direct integration not identified |

The current export implementation generates CSV content
from simulation data.

CSV export must not be confused with a persistent engineering
database or a validated thermodynamic property repository.

Future data storage technologies must support explicit units,
source attribution, versioning, and traceability.

### 12.6 Testing and Development Tools

Automated testing currently uses:

| Technology | Purpose | Status |
| --- | --- | --- |
| pytest 9.1.1 | Automated testing | In use |
| Python `py_compile` | Syntax compilation checks | Available |

Testing covers engineering calculations, unit conversion,
equipment definitions, simulation interfaces, model execution,
and data export.

Test coverage and successful test execution must be interpreted
according to the scope of the tests. They do not independently
establish experimental validation of engineering models.

### 12.7 Dependency and Environment Management

A dedicated dependency manifest was not identified in the
inspected repository.

The current development environment uses an isolated Python
virtual environment.

Future dependency management must introduce a reproducible
manifest that records:

- Required application dependencies.
- Development and testing dependencies.
- Supported Python versions.
- Compatible dependency versions.
- Installation and environment setup procedures.

Dependency declarations should distinguish mandatory
runtime packages from optional development tools.

New dependencies must be introduced only when their
engineering or architectural benefits justify their
maintenance and compatibility costs.

### 12.8 Planned Technology Extensions

The following technologies may be evaluated as the platform
develops. They are not currently implemented components.

| Technology | Potential Purpose | Architectural Condition |
| --- | --- | --- |
| NumPy | Array-based numerical computation | Introduce when numerical workload justifies it |
| SciPy | Numerical solvers, optimization, and interpolation | Introduce for validated numerical requirements |
| Pint or equivalent | Advanced dimensional analysis | Evaluate when internal unit handling becomes insufficient |
| Database system | Persistent engineering and material data | Introduce with explicit data governance |
| FastAPI | Backend API services | Evaluate when external application integration is required |
| Three.js | Interactive 3D equipment visualization | Introduce as part of the future visualization platform |
| Separate frontend framework | Independent application interface | Evaluate when interface complexity exceeds Streamlit capabilities |

Technology adoption must follow demonstrated platform
requirements rather than speculative complexity.

The calculation engine, simulation engine, and engineering
domain models must remain independent of specific user
interface and visualization technologies.

## 13. Performance and Reliability

### 13.1 Performance Design Principles

The platform shall prioritize computational correctness,
scientific reproducibility, and maintainability over premature
optimization.

Performance engineering must consider:

- Computational complexity.
- Memory consumption.
- Numerical stability.
- Execution time.
- Dataset size.
- Model-specific computational requirements.

Optimization must be based on measurable bottlenecks rather
than speculative complexity.

Performance requirements must be appropriate to the
engineering model and its intended application.

### 13.2 Calculation and Simulation Efficiency

Engineering calculations should minimize unnecessary
computation while preserving numerical correctness.

Current implementation:

- Basic thermodynamic calculators use direct mathematical
  expressions and input validation.
- Lumped-capacitance heat transfer uses an analytical solution
  rather than numerical integration.
- Thermal profile generation uses piecewise linear
  interpolation.
- Simulation models adapt existing computational functions
  rather than duplicating their calculation logic.

These implementations are appropriate for their current
mathematical scope.

Future numerical models may require optimized array operations,
numerical solvers, interpolation, optimization, or other
specialized computational methods.

Such methods must be introduced only when justified by
model requirements.

### 13.3 Simulation Execution and Resource Management

The current SimulationExecutor provides synchronous execution
of registered simulation models.

It verifies equipment-model assignment, passes validated
parameter mappings to the selected model, and checks that
the execution result follows the SimulationResult contract.

Current execution characteristics:

- Synchronous execution.
- In-process model execution.
- Explicit equipment-model association.
- Structured result validation.
- No dedicated background job infrastructure.

Future execution capabilities may include:

- Execution time limits.
- Cancellation mechanisms.
- Background job processing.
- Controlled parallel execution.
- Resource monitoring.
- Execution progress reporting.

These capabilities must preserve deterministic model behavior
and avoid unnecessary complexity for lightweight calculations.

### 13.4 Numerical Stability and Computational Limits

Numerical implementations must define appropriate input
domains, computational limits, and failure conditions.

Current safeguards include:

- Finite numeric input validation.
- Positive parameter validation where physically required.
- Overflow checks in selected calculations.
- Validation of finite simulation outputs.
- A maximum time-step count in the lumped heat-transfer model.

The thermal profile generator currently does not provide an
equivalent explicit maximum time-step limit.

Excessively small time steps or large simulation durations
may therefore produce substantial memory and execution
requirements.

A consistent resource-limit policy should be considered
across simulation models.

Future iterative numerical methods must define suitable
convergence criteria, stopping conditions, and failure
reporting.

Numerical convergence must not be interpreted as proof of
physical model validity.

### 13.5 Reliability and Failure Isolation

The platform must prevent invalid inputs, model failures,
and malformed results from silently producing misleading
engineering outputs.

Current reliability mechanisms include:

- Input validation in calculation functions.
- Type and interface validation in equipment and simulation
  components.
- Explicit registry checks.
- Simulation result validation.
- Automated tests for calculation and simulation behavior.

The current executor propagates exceptions raised by
underlying simulation models. It does not yet provide a
centralized execution recovery or retry mechanism.

Future reliability capabilities may include controlled
failure isolation, diagnostic logging, execution monitoring,
and recovery procedures where technically appropriate.

Retries must not be applied indiscriminately to deterministic
calculation failures or invalid engineering inputs.

### 13.6 Reproducibility and Regression Testing

Engineering calculations must be reproducible when supplied
with identical inputs, model definitions, assumptions,
and reference data.

The current implementation uses deterministic calculation
functions and automated tests.

The test suite covers:

- Thermodynamic calculation functions.
- Unit conversion.
- Equipment definitions and registration.
- Simulation interfaces and registries.
- Equipment-model integration.
- Simulation execution.
- Result validation.
- CSV export.

The currently verified test suite contains 179 passing
tests in the inspected development environment.

This result demonstrates successful execution of the
existing automated tests. It does not establish experimental
validation, large-scale performance, or universal numerical
accuracy.

Changes to calculation logic and simulation models must
include relevant regression tests.

### 13.7 Scalability and Future Optimization

The platform is initially designed as a modular monolith.

Its components should remain independently testable and
should avoid unnecessary coupling between application
interfaces, engineering calculations, simulation execution,
and visualization.

Future scalability improvements may include:

- Efficient handling of large engineering datasets.
- Controlled parallel execution for suitable workloads.
- Numerical acceleration where justified.
- Memory-efficient result storage.
- Background execution for computationally intensive models.
- Separation of application services when deployment
  requirements justify it.

Performance targets for large equilibrium systems,
metallurgical process simulations, and equipment-scale
models must be established when those capabilities are
designed.

Scalability must preserve scientific determinism,
traceability, and verification requirements.

## 14. Implementation Strategy

ThermoForge shall be developed incrementally toward an Integrated Engineering Simulation Platform.

Implementation shall follow architectural dependencies rather than treating every planned capability as an isolated feature. Each phase shall produce components that can be independently tested, reused, and extended without unnecessarily modifying existing modules.

The implementation strategy distinguishes between:

* **Implemented:** The relevant functionality exists in the current codebase.
* **Partially Implemented:** A functional foundation exists, but important capabilities or requirements remain incomplete.
* **Planned:** The functionality is part of the intended architecture but has not yet been implemented.

These statuses describe the documented implementation state at the time of review. They shall be updated when implementation changes.

### 14.1 Phase 1: Project Foundation and Engineering Utilities

**Status: Partially Implemented**

**Objectives**

Establish the software environment, repository organization, application entry point, and reusable engineering utilities.

**Current Capabilities**

* Python-based project environment.
* Streamlit application entry point.
* Modular package structure.
* Shared unit conversion functionality.
* Git repository and ignore configuration.
* Automated testing environment.

**Remaining Work**

* Establish a reproducible dependency manifest.
* Define centralized application configuration where required.
* Review shared validation and error-handling conventions.
* Document environment installation and setup procedures.

**Completion Criteria**

1. The application can be launched using documented instructions.
2. Dependencies can be installed reproducibly.
3. Shared engineering utilities have automated tests.
4. Application and calculation modules remain independently importable.
5. Secrets and generated files are appropriately excluded from version control.

### 14.2 Phase 2: Deterministic Calculation Engine

**Status: Partially Implemented**

**Objectives**

Establish reliable mathematical calculation functions independently of the user interface and simulation orchestration.

**Current Capabilities**

* Ideal gas law calculations.
* Sensible heat calculations.
* Input validation and domain-specific exceptions.
* Standalone unit conversion.
* Automated calculation tests.

**Remaining Work**

* Implement additional supported first-law energy balance calculations.
* Introduce enthalpy and Gibbs energy calculations when their required models and data are defined.
* Establish reusable calculation input and output conventions.
* Expand dimensional consistency and independent verification tests.

**Completion Criteria**

1. Each calculation has a documented governing equation.
2. Inputs and outputs use explicit and consistent units.
3. Invalid and unsupported inputs are rejected.
4. Numerical results are independently verified.
5. Calculation functions do not depend on Streamlit or AI services.
6. Scientific assumptions and applicability limitations are documented.

### 14.3 Phase 3: Equipment Architecture

**Status: Implemented Foundation**

**Objectives**

Establish equipment as independent engineering entities that can be registered, identified, configured, and associated with simulation capabilities.

**Current Capabilities**

* Equipment abstraction through a common base class.
* Equipment metadata.
* Equipment specification representation.
* Equipment registry.
* Initial Blast Furnace equipment definition.

**Remaining Work**

* Expand the equipment catalog.
* Define more comprehensive equipment specifications.
* Introduce equipment configuration and parameter validation where required.
* Establish equipment-specific engineering data requirements.

**Completion Criteria**

1. Equipment instances follow a documented interface.
2. Equipment metadata and specifications are validated.
3. Equipment registration prevents duplicate identifiers.
4. Equipment definitions remain independent of individual simulation models.
5. New equipment can be introduced without modifying unrelated equipment implementations.

### 14.4 Phase 4: Simulation Architecture

**Status: Implemented Foundation**

**Objectives**

Establish a reusable simulation framework that supports multiple simulation models and their execution against compatible equipment.

**Current Capabilities**

* Simulation model abstraction.
* Structured SimulationResult contract.
* Simulation registry.
* Equipment-simulation mapping.
* Simulation executor.
* Lumped-capacitance heat transfer adapter.
* Heating-holding-cooling thermal profile adapter.

**Remaining Work**

* Introduce equipment-specific simulation models.
* Improve simulation parameter schemas and validation.
* Define more comprehensive simulation execution diagnostics.
* Evaluate execution limits and resource management.
* Introduce additional model categories as engineering requirements emerge.

**Completion Criteria**

1. Simulation models implement a consistent interface.
2. Models can be registered and retrieved independently.
3. Equipment-model compatibility is explicitly checked.
4. Simulation execution produces validated structured results.
5. Model execution errors are propagated without silently producing fabricated results.
6. Existing legacy simulation interfaces remain compatible.

### 14.5 Phase 5: Visualization, Analysis, and Export

**Status: Partially Implemented**

**Objectives**

Separate engineering visualization and result analysis from numerical computation and simulation execution.

**Current Capabilities**

* Existing thermal visualization functionality.
* Plotly-based visualization.
* Simulation CSV export.
* Streamlit result presentation.

**Remaining Work**

* Establish reusable visualization interfaces.
* Introduce generalized engineering result analysis.
* Support additional plots and engineering metrics.
* Expand structured table and report generation.
* Improve visualization integration with equipment and simulation results.

**Completion Criteria**

1. Visualization does not independently alter simulation calculations.
2. Plots are generated from identifiable calculation or simulation outputs.
3. Units and relevant metadata are preserved.
4. Exported results remain traceable to their source data.
5. Visualization and export failures do not silently modify numerical results.

### 14.6 Phase 6: Scientific Data and Validation Infrastructure

**Status: Partially Implemented**

**Objectives**

Establish the scientific data and verification foundations required for increasingly complex engineering calculations.

**Current Capabilities**

* Automated unit and integration tests.
* Existing calculation validation.
* Simulation result validation.
* Documented thermodynamic model requirements.
* Documented data dictionary and validation strategy.

**Remaining Work**

* Define reusable scientific data schemas.
* Introduce traceable property datasets.
* Record source references, units, reference states, and applicable ranges.
* Establish data versioning and provenance conventions.
* Expand independent reference comparisons.
* Introduce regression and numerical verification procedures for new models.

**Completion Criteria**

1. Scientific data have identifiable sources and defined units.
2. Data and calculation logic remain independently maintainable.
3. Models reject missing or unsuitable required data.
4. Verification cases have documented expected results and tolerances.
5. Regression tests detect unintended numerical changes.
6. Data updates can be traced to their relevant models and outputs.

### 14.7 Phase 7: Engineering Domain and Equipment-Specific Models

**Status: Planned**

**Objectives**

Develop reusable engineering domain modules and connect them to equipment-specific simulation workflows.

**Candidate Capabilities**

* Engineering domain organization.
* Equipment-specific operating parameters.
* Equipment-specific heat and mass transfer models.
* Industrial process calculations.
* Equipment operating constraints.
* Engineering performance indicators.
* Integration of multiple compatible simulation models.

**Implementation Priorities**

1. Select equipment according to engineering value and data availability.
2. Define the physical system and its operating boundaries.
3. Identify required governing equations and parameters.
4. Implement independent calculation functions.
5. Integrate validated functions into simulation models.
6. Associate simulation models with compatible equipment.
7. Present results through the analysis and visualization platform.

**Completion Criteria**

1. Domain calculations are separated from general platform infrastructure.
2. Equipment-specific assumptions are documented.
3. Models have defined operating conditions and limitations.
4. Simulation results can be traced to their underlying calculations.
5. Equipment and simulation models remain independently extensible.

### 14.8 Phase 8: Metallurgical Engineering Capabilities

**Status: Planned**

**Objectives**

Introduce specialized metallurgical calculations while preserving the general-purpose engineering platform architecture.

**Candidate Capabilities**

* Material and chemical species definitions.
* Thermodynamic property evaluation.
* Reaction stoichiometry.
* Reaction enthalpy and Gibbs energy.
* Temperature-dependent thermodynamic properties.
* Chemical equilibrium calculations.
* Oxygen chemical potential.
* Phase stability analysis.
* Metallurgical mass and energy balances.
* Iron oxide reduction models.

**Implementation Priorities**

1. Establish traceable thermodynamic datasets.
2. Define supported species, phases, and reference states.
3. Implement and verify reaction thermodynamics.
4. Introduce equilibrium and oxygen-potential calculations.
5. Develop iron oxide reduction workflows.
6. Compare supported reduction pathways under explicitly defined conditions.

**Completion Criteria**

1. Chemical reactions are balanced.
2. Thermodynamic properties have traceable sources.
3. Reference states and applicable temperature ranges are defined.
4. Numerical models are independently verified.
5. Thermodynamic predictions are distinguished from kinetic and industrial performance.
6. Missing scientific data are not silently substituted.

### 14.9 Phase 9: Advanced Simulation and 3D Equipment Workspace

**Status: Planned**

**Objectives**

Extend the platform from basic engineering simulations toward more comprehensive equipment representation and interactive engineering analysis.

**Candidate Capabilities**

* Interactive 3D equipment representation.
* Equipment rotation, zooming, and component selection.
* Equipment cutaway visualization.
* Component-level simulation configuration.
* Coupled engineering models.
* Advanced heat and mass transfer.
* Transient and spatially distributed simulation.
* Numerical solvers and convergence diagnostics.
* Sensitivity and scenario analysis.

**Implementation Priorities**

1. Establish the distinction between equipment geometry and simulation models.
2. Define equipment component and configuration representations.
3. Develop visualization independently of numerical computation.
4. Introduce advanced physical models only when their governing equations and required data are available.
5. Evaluate numerical methods against independent verification cases.
6. Introduce computational resource controls where necessary.

**Completion Criteria**

1. Equipment geometry and simulation logic remain separate.
2. Interactive visualization does not imply physical simulation validation.
3. Advanced models have documented numerical methods and assumptions.
4. Computational limits and failure conditions are handled explicitly.
5. Results remain reproducible under documented model configurations.

### 14.10 Phase 10: Optional AI Integration and Platform Extensions

**Status: Planned**

**Objectives**

Introduce optional AI assistance and additional platform services without compromising deterministic engineering computation.

**Candidate Capabilities**

* Natural-language engineering requests.
* Structured input extraction.
* Missing parameter identification.
* Supported model recommendations.
* Explanation of governing equations.
* Interpretation of verified simulation results.
* Documentation assistance.
* Controlled integration with external services.

**Implementation Priorities**

1. Define structured interfaces for supported requests.
2. Validate all AI-generated inputs through application logic.
3. Restrict AI operations to explicitly permitted tools.
4. Retrieve numerical results from deterministic calculation and simulation components.
5. Communicate uncertainty, missing data, and model limitations.
6. Preserve core functionality when AI services are unavailable.

**Completion Criteria**

1. AI cannot bypass calculation validation.
2. AI does not independently determine authoritative numerical results.
3. Unsupported requests are identified explicitly.
4. External service credentials and user data are handled securely.
5. AI failures do not compromise deterministic engineering functionality.

### 14.11 Cross-Phase Engineering Verification

Scientific verification, software testing, and architectural review shall be continuous requirements throughout implementation.

Each new calculation, equipment definition, simulation model, or data component shall be evaluated according to its own requirements.

Verification activities may include:

* Unit and integration tests.
* Independent reference comparisons.
* Dimensional consistency checks.
* Conservation checks where applicable.
* Numerical stability assessment.
* Boundary and invalid-input testing.
* Regression testing.
* Model applicability review.
* Data provenance review.

Passing automated tests establishes that the tested software behavior meets its defined expectations. It does not independently establish experimental or industrial validity.

### 14.12 Implementation Governance and Phase Completion

Implementation priorities shall be determined by:

* Architectural dependencies.
* Scientific value.
* Engineering usefulness.
* Implementation complexity.
* Availability and reliability of required data.
* Verification feasibility.
* Compatibility with existing modules.

A phase shall not be considered complete solely because its documentation or interface has been created.

Completion requires demonstrated functionality, appropriate tests, documented limitations, and consistency with the relevant architectural decisions.

Changes to established interfaces shall be evaluated for backward compatibility. Existing legacy calculation and simulation functions shall remain available unless a deliberate migration strategy is documented and approved.

The detailed scientific development sequence is maintained in `08_ROADMAP.md`. Architectural decisions and their rationale are maintained in `09_ARCHITECTURAL_DECISIONS.md`.

The implementation roadmap and architecture documentation shall be reviewed together whenever significant changes affect project priorities, module boundaries, or development dependencies.

## 15. Architectural Decision Records

Architectural Decision Records (ADRs) document significant decisions that influence the structure, behavior, and long-term evolution of ThermoForge.

The purpose of ADRs is to preserve architectural reasoning, establish consistent implementation boundaries, and provide traceability when future changes are proposed.

### 15.1 ADR Documentation Structure

The authoritative collection of architectural decisions is maintained in:

`docs/09_ARCHITECTURAL_DECISIONS.md`

Each ADR should document, where applicable:

* Decision identifier.
* Decision title.
* Status.
* Date.
* Context and problem statement.
* Decision and rationale.
* Alternatives considered.
* Consequences and trade-offs.
* Implementation considerations.
* Validation requirements.

The ADR document is the primary source for the complete decision records. This section provides an architectural index rather than duplicating their full contents.

### 15.2 Historical Architectural Decisions

The following decisions were established in the original ThermoForge architecture and are preserved as historical architectural records.

| ADR | Decision | Architectural Concern |
|---|---|---|
| ADR-001 | Python as the Primary Programming Language | Scientific computation and software development |
| ADR-002 | Streamlit as the Initial Application Framework | Application interface and initial delivery |
| ADR-003 | Separation of Numerical Computation from AI | Deterministic scientific computation |
| ADR-004 | Separation of Thermodynamic Data from Calculation Logic | Data governance and maintainability |

The complete historical records are maintained in `docs/09_ARCHITECTURAL_DECISIONS.md`. Their original source is preserved in `docs/03_SYSTEM_ARCHITECTURE.pre_platform_20261110.md`.

The historical records retain the information available in the original document. Missing dates, lifecycle statuses, alternatives, and explicit consequences have not been retroactively inferred or assigned.

### 15.3 Platform Architecture Decisions

The following decisions establish the direction of the Integrated Engineering Simulation Platform.

| ADR | Decision | Architectural Concern | Current Status |
|---|---|---|---|
| ADR-005 | Integrated Engineering Simulation Platform | Overall product and platform architecture | Proposed |
| ADR-006 | Separation of Calculation Engine and Simulation Engine | Computational responsibility and execution boundaries | Proposed |
| ADR-007 | Independence of Equipment and Simulation Models | Equipment abstraction and model reusability | Proposed |
| ADR-008 | Separation of Visualization from Computation | Presentation and numerical computation boundaries | Proposed |

The complete records for these proposed platform decisions, including their context, alternatives, consequences, and implementation considerations, are maintained in `docs/09_ARCHITECTURAL_DECISIONS.md`.

### 15.4 Decision Status and Governance

Architectural decisions shall use explicit lifecycle statuses:

* **Proposed:** Recommended but not formally approved.
* **Accepted:** Approved as the governing architectural direction.
* **Deprecated:** No longer recommended for new implementation.
* **Superseded:** Replaced by another documented decision.

A proposed ADR shall not be treated as an approved implementation requirement without appropriate review.

When an architectural decision changes:

1. The relevant ADR shall be updated or superseded.
2. The reason for the change shall be documented.
3. Affected architecture documentation shall be reviewed.
4. Existing implementation compatibility shall be evaluated.
5. Required migration and validation work shall be identified.

Architectural decisions shall remain consistent with the actual capabilities of the codebase. A documented proposal does not establish that its corresponding functionality has already been implemented.

### 15.5 Relationship with Other Technical Documents

The architecture and ADR documents have complementary responsibilities:

* `03_SYSTEM_ARCHITECTURE.md` defines the system structure, component responsibilities, and architectural constraints.
* `09_ARCHITECTURAL_DECISIONS.md` records the reasoning and lifecycle of significant architectural decisions.
* `08_ROADMAP.md` defines development priorities, phases, and completion criteria.
* `06_VALIDATION_AND_TESTING.md` defines verification and testing expectations.

Changes to one document that materially affect the others shall trigger a consistency review.

## 16. Architecture Acceptance Criteria

The ThermoForge architecture shall be evaluated against the following criteria as the platform evolves.

These criteria distinguish between architectural foundations that already exist, capabilities that are partially implemented, and requirements that remain planned.

Passing an architectural criterion requires evidence from the implementation, automated tests, documented design constraints, or an appropriate verification activity.

### 16.1 Architectural Integrity

The platform shall maintain clear separation of responsibilities.

Acceptance criteria:

1. Application interface components are separated from engineering calculations.
2. Engineering calculations can be tested independently of the application interface.
3. Equipment definitions are independent of individual simulation models.
4. Simulation execution is separated from numerical calculation functions.
5. Visualization does not modify the underlying numerical computation.
6. Export and reporting operate on identifiable calculation or simulation results.
7. Optional AI functionality cannot bypass deterministic calculation and validation workflows.
8. New modules can be introduced without unnecessary modifications to unrelated components.

### 16.2 Engineering Calculation Integrity

Engineering calculations shall follow explicit mathematical and computational contracts.

Acceptance criteria:

1. Each implemented calculation has a documented governing equation.
2. Input parameters have defined physical meanings and units.
3. Input validation rejects invalid, non-finite, or unsupported values.
4. Numerical outputs are checked for appropriate validity.
5. Calculation assumptions and applicability limitations are documented.
6. Core calculation functions can be tested independently.
7. Important numerical results have independent verification cases.
8. Existing supported calculation interfaces remain compatible unless a deliberate migration is documented.

### 16.3 Equipment Architecture Integrity

Equipment definitions shall provide reusable representations of engineering systems.

Acceptance criteria:

1. Equipment follows a common documented abstraction.
2. Equipment metadata is validated.
3. Equipment specifications use explicit units and descriptions.
4. Equipment identifiers are unique within the registry.
5. Equipment definitions do not contain unnecessary dependencies on individual simulation implementations.
6. New equipment can be introduced without rewriting existing equipment definitions.

### 16.4 Simulation Architecture Integrity

The simulation platform shall support reusable models and controlled execution.

Acceptance criteria:

1. Simulation models follow a documented interface.
2. Models can be registered and retrieved independently.
3. Equipment-model compatibility is checked before execution.
4. Simulation execution produces structured results.
5. Result outputs, units, and metadata satisfy their defined contracts.
6. Invalid execution requests produce explicit errors.
7. Model failures do not silently generate fabricated results.
8. Legacy simulation functionality remains compatible with the modular simulation architecture.

### 16.5 Visualization, Analysis, and Export Integrity

Engineering results shall remain distinguishable from their presentation.

Acceptance criteria:

1. Visualization is generated from identifiable calculation or simulation outputs.
2. Displayed values retain appropriate units.
3. Analysis functions do not silently modify source results.
4. Exported data preserve the relevant numerical values and identifiers.
5. Export operations validate their input structures.
6. Visualization and export limitations are documented.

### 16.6 Scientific Data and Traceability

Scientific data shall be managed independently from the calculations that consume them.

Acceptance criteria:

1. Required material and thermodynamic properties have identifiable sources.
2. Data entries define units and relevant reference states.
3. Applicable ranges and known limitations are recorded where required.
4. Missing or unsuitable scientific data are handled explicitly.
5. Data updates can be traced to affected calculations and models.
6. Results can identify relevant inputs, model assumptions, and data references.
7. No unsupported scientific properties are silently invented.

### 16.7 Verification and Validation

The platform shall distinguish software correctness from scientific model validity.

Acceptance criteria:

1. Automated tests cover implemented calculation and simulation components.
2. Integration tests verify interactions between platform components.
3. Regression tests detect unintended changes.
4. Independent reference comparisons are used where appropriate.
5. Numerical tolerances and verification conditions are documented.
6. Conservation and dimensional consistency are checked where applicable.
7. Model applicability is evaluated against its intended physical conditions.
8. Experimental or industrial validation claims are made only when supported by appropriate evidence.

Passing an automated test suite does not, by itself, establish experimental or industrial validity.

### 16.8 Security and Operational Integrity

The platform shall maintain controlled execution and protect engineering data.

Acceptance criteria:

1. User inputs are validated before model execution.
2. External services cannot bypass application-level validation.
3. Secrets and credentials are not embedded in source code.
4. File handling and export operations use explicit validation.
5. External service failures do not compromise deterministic calculation functionality.
6. Resource limitations and execution failures are handled explicitly as computational complexity increases.

### 16.9 Extensibility and Compatibility

The architecture shall support future engineering domains and increasing model complexity.

Acceptance criteria:

1. New engineering domains can reuse common platform infrastructure.
2. New equipment can be registered without changing the simulation framework unnecessarily.
3. Multiple simulation models can be associated with compatible equipment.
4. New visualization methods can consume existing structured results.
5. Advanced numerical models can be introduced without replacing unrelated calculation modules.
6. Architectural changes are documented through appropriate ADR updates.
7. Compatibility implications are evaluated before changing established interfaces.

### 16.10 Architecture Maturity and Acceptance

Architecture acceptance shall be evaluated progressively rather than treated as a single binary milestone.

The following maturity distinctions apply:

* **Implemented:** The relevant capability exists and has evidence of working behavior.
* **Partially Implemented:** A functional foundation exists, but one or more acceptance criteria remain incomplete.
* **Planned:** The capability has not yet been implemented.
* **Verified:** The relevant implemented behavior has passed its defined verification requirements.
* **Validated:** The model has been evaluated against appropriate experimental, industrial, or otherwise authoritative evidence for its intended application.

These distinctions shall not be used interchangeably.

A platform component shall not be declared complete solely because its interface or documentation exists.

The architecture shall be reviewed periodically against the current implementation, automated test results, scientific requirements, and documented architectural decisions.

**End of Document**
