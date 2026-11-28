# ThermoForge Development Roadmap

**Document ID:** TF-ROADMAP-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Active Development Roadmap
**Last Updated:** November 17, 2026

## 1. Purpose

This document defines the planned development sequence for ThermoForge, from project preparation to a functional scientific calculation application and future metallurgical research capabilities.

The roadmap establishes development priorities, milestones, deliverables, dependencies, and completion criteria.

It is intended to prevent premature implementation of advanced features before the underlying software architecture, numerical calculations, and scientific data have been adequately established.

The roadmap is a living document. Priorities may change when technical constraints, scientific findings, or testing results justify a revision.

## 2. Product Vision

ThermoForge aims to become a modular Integrated Engineering Simulation Platform for scientific computation, engineering analysis, and equipment-oriented process simulation.

The platform shall provide a reusable engineering foundation while supporting specialized scientific domains, particularly thermodynamics and metallurgical process analysis.

Its architectural direction includes:

* Deterministic engineering calculations.
* Reusable engineering utilities and computational interfaces.
* Independent equipment definitions and simulation models.
* Structured simulation execution and result representation.
* Engineering analysis, visualization, and reporting.
* Traceable scientific data and reproducible numerical results.
* Equipment-specific engineering models.
* Advanced simulation and interactive equipment representation.
* Optional AI-assisted engineering interpretation.

Thermodynamics and metallurgy remain important scientific domains within the broader platform.

Long-term scientific capabilities include:

* Temperature-dependent thermodynamic properties.
* Reaction thermodynamics and chemical equilibrium.
* Oxygen chemical potential and phase stability.
* Metallurgical mass and energy balances.
* Iron oxide reduction analysis.
* Carbon-based and hydrogen-based reduction comparisons.
* Solar thermochemical process modeling.

The platform shall distinguish general engineering infrastructure from domain-specific scientific models. New equipment, simulation models, and engineering domains should be introduced without requiring unnecessary changes to unrelated components.

The initial implementation shall remain deliberately smaller than the long-term vision. Advanced capabilities shall be introduced incrementally according to architectural dependencies, scientific requirements, data availability, and verification feasibility.

## 3. Development Principles

Development shall follow these principles.

### 3.1 Correctness Before Complexity

Core calculations must be implemented and verified before advanced scientific features are introduced.

### 3.2 Small, Testable Increments

Each development phase shall produce a usable or verifiable result.

Large features shall be divided into smaller tasks with clear completion criteria.

### 3.3 Documentation Before Implementation

Requirements, equations, assumptions, and expected behavior shall be documented before implementing significant scientific functionality.

Documentation may be refined as implementation reveals new constraints.

### 3.4 Data Before Conclusions

Thermodynamic conclusions shall only be generated from identified models, defined conditions, and suitable data.

Missing properties shall not be silently invented.

### 3.5 Deterministic Scientific Core

The numerical calculation engine shall remain independent of AI-generated arithmetic.

AI may assist with interpretation, but scientific calculations must originate from implemented and testable functions.

### 3.6 Scientific Traceability

Calculation outputs should identify the models, inputs, units, assumptions, and data sources required to reproduce the result.

### 3.7 Modular Expansion

New engineering calculations, equipment definitions, simulation models, and scientific domains should be added without requiring unnecessary changes to unrelated modules.

### 3.8 Separation of Engineering Responsibilities

Equipment representation, numerical calculation, simulation execution, visualization, and result analysis shall maintain clearly defined responsibilities.

Visualization components shall not independently modify numerical calculations, and equipment definitions shall not be unnecessarily coupled to individual simulation implementations.

### 3.9 Equipment and Model Independence

Equipment definitions and simulation models shall remain independently extensible.

An equipment instance may support multiple compatible simulation models, while a reusable simulation model may be associated with more than one equipment type when its physical assumptions permit such use.

### 3.10 Scientific Verification Throughout Development

Scientific verification shall remain a continuous requirement rather than an activity restricted to a single development phase.

Each calculation, dataset, equipment-specific model, and simulation capability shall have appropriate verification procedures and documented applicability limitations.

### 3.11 Explicit Implementation Status

Documentation, interfaces, and architectural proposals shall not be treated as implemented functionality.

Development status shall reflect demonstrated repository capabilities, automated verification, and documented limitations.

## 4. Development Phases

ThermoForge development shall follow ten major phases organized around the evolution of the engineering platform and its scientific capabilities.

### Engineering Platform Foundation

1. Project Foundation.
2. Deterministic Calculation Engine.
3. Equipment Architecture.
4. Simulation Architecture.
5. Engineering Analysis and Visualization.
6. Scientific Data and Validation Infrastructure.

### Engineering Domains and Advanced Capabilities

7. Engineering Domain Models.
8. Metallurgical Engineering Capabilities.
9. Advanced Simulation and 3D Equipment Workspace.
10. Optional AI Integration.

The phases represent architectural and functional development priorities rather than a strictly sequential release schedule.

Some activities may proceed in parallel when their dependencies are satisfied. Scientific verification, compatibility assessment, and documentation of model limitations shall remain continuous requirements.

The roadmap distinguishes between platform capabilities and scientific domain development. The engineering platform provides reusable infrastructure, while domain-specific implementations provide the governing equations, physical assumptions, material data, and operating constraints required for individual engineering applications.

The detailed phase descriptions define current capabilities, remaining work, implementation priorities, deliverables, dependencies, and completion criteria.

## 5. Phase 1: Project Foundation

**Priority:** Critical

**Status:** Partially Implemented

**Dependencies:** Initial project definition and repository preparation.

### Objectives

Establish the software, documentation, repository, and engineering utility foundations required to support the Integrated Engineering Simulation Platform.

This phase shall provide a reproducible development environment, maintainable repository organization, shared engineering utilities, and documented architectural boundaries.

### Current Capabilities

* Python-based development environment.
* Streamlit application entry point.
* Modular Python package structure.
* Shared unit conversion functionality.
* Git repository and ignore configuration.
* Automated testing environment.
* Initial project and product documentation.
* Documented system architecture and implementation strategy.
* Equipment and simulation architectural foundations.

### Remaining Work

* Establish a reproducible dependency manifest.
* Document environment installation and setup procedures.
* Define centralized application configuration where required.
* Review shared validation and error-handling conventions.
* Review unit conventions and dimensional consistency requirements.
* Establish consistent development and documentation maintenance procedures.

### Implementation Priorities

1. Maintain the existing modular repository structure.
2. Establish reproducible dependency management.
3. Document environment installation and application execution.
4. Review shared engineering utilities and their public interfaces.
5. Define consistent validation and error-reporting conventions.
6. Preserve separation between the application interface and computational modules.
7. Maintain automated testing and version-control practices.

### Planned Deliverables

* Reproducible Python environment configuration.
* Dependency manifest.
* Documented application entry point and startup procedure.
* Shared engineering utility interfaces.
* Documented repository organization.
* Maintained project documentation.
* Automated testing foundation.
* Documented configuration and error-handling conventions.

### Completion Criteria

1. The development environment can be established using documented instructions.
2. Dependencies can be installed reproducibly.
3. The application can be launched using documented procedures.
4. Shared engineering utilities have appropriate automated tests.
5. Application and calculation modules remain independently importable.
6. Configuration and validation responsibilities are documented.
7. Secrets and generated files are appropriately excluded from version control.
8. Existing application functionality and public interfaces remain compatible.

Documentation completion alone does not establish implementation completion. Each capability shall be evaluated according to its demonstrated functionality and verification status.

## 6. Phase 2: Deterministic Calculation Engine

**Priority:** Critical

**Status:** Partially Implemented

**Dependencies:** Phase 1: Project Foundation.

### Objectives

Establish a deterministic, reusable, and independently testable calculation engine that provides the mathematical foundation for engineering applications and future simulation models.

Calculation functions shall remain independent of the application interface and optional AI components.

Each calculation shall have explicitly defined equations, input requirements, units, assumptions, applicable conditions, and error-handling behavior.

The calculation engine and simulation engine shall remain separate architectural components. A calculation performs a defined mathematical or scientific operation, while a simulation model may coordinate multiple calculations to represent the behavior of an engineering system over time or under specified operating conditions.

### Current Capabilities

* Unit conversion through the shared engineering utility module.
* Ideal gas law calculations.
* Sensible heat calculations using a constant heat-capacity model.
* Domain-specific input validation and exceptions.
* Automated tests for existing calculation functions.
* Existing calculation modules that can be reused by future simulation models.

### Remaining Work

* Implement the closed-system First Law of Thermodynamics calculation.
* Implement supported enthalpy change calculations.
* Implement Gibbs free energy calculations.
* Establish consistent calculation interfaces and result conventions where justified.
* Improve dimensional consistency and unit handling across calculation modules.
* Strengthen shared input validation and error-handling conventions.
* Document scientific assumptions, applicability, and data requirements for each calculation.
* Establish independently verifiable reference cases for all implemented calculations.

### Initial Calculation Modules

The initial calculation scope consists of six modules.

#### 6.1 TF-001: Unit Converter

**Status:** Implemented

Objectives:

* Convert supported physical quantities.
* Validate unit compatibility.
* Handle temperature offsets.
* Display converted values with explicit units.

Completion criteria:

* Supported conversions pass verification tests.
* Incompatible units produce clear errors.
* Round-trip conversions satisfy appropriate tolerances.

#### 6.2 TF-002: Ideal Gas Law

**Status:** Implemented

Objectives:

* Implement the ideal gas equation.
* Support calculation of a selected unknown.
* Validate absolute temperature, pressure, volume, and amount of substance.
* Explain the model's assumptions.

Completion criteria:

* Independent verification cases pass.
* Units remain consistent.
* Invalid inputs are handled explicitly.
* Applicability limitations are documented.

#### 6.3 TF-003: Sensible Heat

**Status:** Implemented

Objectives:

* Calculate sensible heat using a constant heat-capacity model.
* Distinguish heating from cooling.
* Establish a clear sign convention.
* Prepare the architecture for temperature-dependent heat capacity.

Completion criteria:

* Independent verification cases pass.
* Temperature differences are handled correctly.
* The constant heat-capacity assumption is explicit.
* Unsupported material-property assumptions are not silently introduced.

#### 6.4 TF-004: First Law of Thermodynamics

**Status:** Planned

Objectives:

* Implement the documented closed-system energy balance.
* Apply a consistent heat and work sign convention.
* Display the energy balance clearly.

Completion criteria:

* Energy balance tests pass.
* Sign conventions are explicit.
* Simplifying assumptions are documented.
* Invalid or incomplete inputs are handled appropriately.

#### 6.5 TF-005: Enthalpy Change

**Status:** Planned

Objectives:

* Calculate enthalpy changes from supported inputs.
* Apply correct stoichiometric signs.
* Support standard enthalpy of formation when suitable data are available.
* Distinguish reference-state calculations from other conditions.

Completion criteria:

* Reaction stoichiometry is validated where applicable.
* Units and reference states are consistent.
* Required data are traceable.
* Independent reference calculations pass.

#### 6.6 TF-006: Gibbs Free Energy

**Status:** Planned

Objectives:

* Calculate Gibbs energy change using a supported model.
* Distinguish standard-state from non-standard-state calculations.
* Prepare for future reaction equilibrium calculations.
* Explain the limitations of thermodynamic favorability.

Completion criteria:

* Independent verification cases pass.
* Temperature and energy units are consistent.
* Reaction direction is explicit.
* Missing thermodynamic properties are handled safely.
* The output does not confuse thermodynamic driving force with reaction kinetics.

### Calculation Architecture Requirements

1. Calculation functions shall be independent of Streamlit and other presentation components.
2. Scientific calculations shall not depend on AI-generated numerical results.
3. Calculation inputs and outputs shall use explicitly documented units.
4. Input validation shall reject invalid numerical values and unsupported conditions.
5. Calculation errors shall be reported explicitly rather than silently converted into plausible-looking results.
6. Existing public calculation interfaces shall remain compatible unless an explicitly reviewed architectural change justifies modification.
7. Reusable calculations may be composed by higher-level simulation models.
8. Scientific data and model assumptions shall be identifiable and traceable.

### Scientific Verification and Testing

Scientific verification is a continuous requirement throughout all development phases.

Planned verification activities include:

* Unit tests.
* Integration tests.
* Regression tests.
* Boundary tests.
* Invalid-input tests.
* Independent reference comparisons.
* Dimensional consistency checks.
* Conservation checks where applicable.
* Numerical tolerance assessment.
* Reproducibility checks.

### Verification Completion Criteria

1. Each implemented calculator has relevant automated tests.
2. Core equations have independently checked verification cases.
3. Numerical tolerances are documented.
4. Known defects are recorded and addressed according to severity.
5. Scientific assumptions are visible.
6. Test results can be reproduced.
7. Changes to shared calculation functions do not silently break dependent modules.
8. Scientific limitations are documented alongside relevant results.

A successful test suite is necessary but does not establish universal scientific validity or experimental validation.

### Planned Deliverables

* Independently testable calculation modules.
* Documented calculation interfaces.
* Verified implementations of the initial calculation scope.
* Explicit unit and sign conventions.
* Documented equations and scientific assumptions.
* Automated unit, integration, regression, and boundary tests.
* Independent reference verification cases.
* Consistent error-handling conventions.

### Completion Criteria

1. The six initial calculation modules are implemented according to their documented scope.
2. Each implemented calculation passes its relevant verification tests.
3. Scientific assumptions, equations, units, and applicability limitations are documented.
4. Calculation functions remain independent of the application interface.
5. Existing public interfaces remain compatible.
6. Numerical results are reproducible for identical supported inputs.
7. Missing or unsupported scientific data are handled explicitly.
8. Calculation outputs are suitable for reuse by future engineering domain models and simulation components.

Implementation status shall be evaluated separately for each calculation module. Completion of the calculation engine architecture does not imply that every planned scientific calculation has been implemented.

## 7. Phase 3: Equipment Architecture

**Priority:** High

**Status:** Implemented Foundation

**Dependencies:** Phase 1: Project Foundation.

### Objectives

Establish a reusable equipment representation architecture that allows engineering equipment to be defined, registered, inspected, and extended independently of individual simulation models.

Equipment definitions shall represent equipment identity, classification, descriptive information, and applicable specifications.

The equipment architecture shall not contain unnecessary dependencies on simulation execution, visualization, or application-specific presentation logic.

### Current Capabilities

* Abstract Equipment base class.
* EquipmentMetadata for equipment identification and classification.
* EquipmentSpecification for structured equipment parameters.
* EquipmentRegistry for equipment registration and retrieval.
* Initial BlastFurnace equipment implementation.
* Validation of equipment metadata and specifications.
* Duplicate equipment identification and specification keys are rejected.
* Automated tests for equipment definitions and registry behavior.

### Remaining Work

* Extend the equipment catalog with additional engineering equipment.
* Define equipment classification and categorization conventions.
* Establish consistent specification metadata and unit conventions.
* Introduce equipment configuration and operating-condition representations where required.
* Define equipment compatibility requirements for future simulation models.
* Establish equipment documentation and data provenance conventions.
* Evaluate equipment-specific validation requirements.

### Initial Equipment Scope

The equipment architecture shall initially support the following equipment categories.

#### 7.1 Blast Furnace

**Status:** Implemented Foundation

Purpose:

Represent blast furnace equipment as an identifiable engineering system that can later be associated with compatible ironmaking and thermal simulation models.

Current capabilities:

* Equipment identity and metadata.
* Ironmaking equipment classification.
* Structured equipment specification interface.
* Registration and retrieval through EquipmentRegistry.

Future capabilities:

* Geometric and dimensional representation.
* Operating parameters and process conditions.
* Burden and material input definitions.
* Gas and thermal boundary conditions.
* Compatible ironmaking simulation models.
* Equipment-specific visualization.

The current BlastFurnace implementation is an architectural representation, not a complete physical or metallurgical blast furnace model.

#### 7.2 Electric Arc Furnace

**Status:** Planned

Future representation of electric steelmaking equipment, including equipment metadata, specifications, operating conditions, and compatible thermal and metallurgical models.

#### 7.3 Rotary Kiln

**Status:** Planned

Future representation of rotary thermal processing equipment, including geometry, operating conditions, material movement, and compatible heat-transfer and reaction models.

#### 7.4 Heat Exchanger

**Status:** Planned

Future representation of heat exchange equipment, including configuration, thermal specifications, operating conditions, and compatible heat-transfer models.

#### 7.5 Industrial Reactor

**Status:** Planned

Future representation of industrial reaction equipment with support for reactor-specific specifications, operating conditions, and compatible reaction models.

Additional equipment categories may be introduced according to engineering requirements and implementation priorities.

### Equipment Architecture Requirements

1. Each equipment type shall have a unique and stable identifier.
2. Equipment metadata shall be explicit and independently accessible.
3. Equipment specifications shall use clearly identified quantities and units.
4. Equipment definitions shall remain independent of individual simulation implementations.
5. Equipment registration shall reject invalid objects and duplicate identifiers.
6. Equipment retrieval shall provide predictable behavior for unknown identifiers.
7. Equipment-specific extensions shall not require unnecessary modifications to unrelated equipment definitions.
8. Equipment data shall distinguish specified, estimated, measured, and validated values where applicable.
9. Missing equipment specifications shall not be silently replaced with invented physical properties.
10. Equipment representations shall remain compatible with future simulation, analysis, and visualization components.

### Planned Deliverables

* Extensible equipment abstraction.
* Equipment metadata and specification interfaces.
* Equipment registry.
* Initial equipment catalog.
* Documented equipment classification conventions.
* Equipment-specific specification conventions.
* Automated equipment architecture tests.
* Documented integration boundaries with the simulation architecture.

### Completion Criteria

1. Equipment definitions can be created and retrieved independently of the application interface.
2. Equipment identifiers and metadata are validated.
3. Equipment specifications have explicit descriptions and units.
4. Duplicate registrations are rejected.
5. Equipment definitions remain independent of simulation model implementations.
6. The initial BlastFurnace representation passes automated tests.
7. New equipment types can be introduced without modifying unrelated equipment implementations.
8. Equipment architecture interfaces are documented.
9. Existing equipment and simulation integrations remain compatible.

The completion of the equipment architecture does not establish that equipment-specific physical models or industrial process simulations have been implemented or validated.

## 8. Phase 4: Simulation Architecture

**Priority:** Critical

**Status:** Implemented Foundation

**Dependencies:** Phase 1: Project Foundation, Phase 2: Deterministic Calculation Engine, and Phase 3: Equipment Architecture.

### Objectives

Establish a modular simulation architecture that enables engineering simulation models to be defined, registered, associated with compatible equipment, executed, and represented through structured simulation results.

The simulation architecture shall coordinate engineering calculations and model-specific logic without coupling simulation execution to application presentation or visualization components.

Equipment definitions and simulation models shall remain independently extensible. Their compatibility shall be managed through an explicit association mechanism.

### Current Capabilities

* Abstract SimulationModel interface.
* Structured SimulationResult representation.
* SimulationRegistry for model registration and retrieval.
* EquipmentSimulationRegistry for equipment-to-model assignment.
* SimulationExecutor for controlled model execution.
* HeatTransferModel adapting the existing lumped-capacitance calculation.
* ThermalProfileModel adapting the existing thermal profile generator.
* Validation of simulation registrations, assignments, and result structures.
* Automated tests for simulation components and equipment-model integration.

### Remaining Work

* Strengthen simulation input and output contracts.
* Establish standardized parameter definitions and unit metadata.
* Improve simulation provenance and reproducibility.
* Introduce model compatibility metadata where required.
* Establish structured simulation status and error reporting.
* Evaluate execution limits and resource management for computationally intensive models.
* Introduce advanced numerical integration and solver infrastructure when required.
* Extend simulation architecture to support equipment-specific engineering models.
* Establish model verification and validation requirements according to physical applicability.

### Simulation Architecture Components

#### 8.1 SimulationModel

**Status:** Implemented Foundation

Defines the abstract interface for executable simulation models.

Responsibilities:

* Provide a stable model identifier.
* Provide a human-readable model name.
* Accept explicitly defined simulation parameters.
* Execute model-specific computational logic.
* Return a structured SimulationResult.

Future extensions may include parameter schemas, model versioning, compatibility metadata, applicability descriptions, and validation status.

#### 8.2 SimulationResult

**Status:** Implemented Foundation

Provides a structured representation of simulation outputs.

Current capabilities:

* Simulation identifier.
* Model name.
* Named output series.
* Output unit mapping.
* String-based metadata.

Future extensions may include richer provenance, structured warnings, validation information, parameter snapshots, and immutable nested result data.

A structured result does not by itself establish the physical validity of the model that generated it.

#### 8.3 SimulationRegistry

**Status:** Implemented Foundation

Provides registration and retrieval of simulation model instances.

Requirements:

* Unique model identifiers.
* Type validation.
* Duplicate registration rejection.
* Predictable retrieval behavior.
* Independent model registration.

#### 8.4 EquipmentSimulationRegistry

**Status:** Implemented Foundation

Associates registered equipment with compatible simulation model identifiers.

Current capabilities:

* Equipment and model registry integration.
* Explicit equipment-model assignment.
* Duplicate assignment rejection.
* Retrieval of assigned model instances.

The association mechanism shall not assume that every simulation model is physically applicable to every equipment type.

Future compatibility checks shall consider model assumptions, required parameters, operating conditions, and physical scope.

#### 8.5 SimulationExecutor

**Status:** Implemented Foundation

Coordinates the execution of an assigned simulation model for a selected equipment identifier.

Current capabilities:

* Equipment identification.
* Model assignment verification.
* Parameter forwarding.
* Simulation model execution.
* SimulationResult type validation.
* Propagation of model execution errors.

Current execution is synchronous and in-process.

The executor does not currently provide background jobs, execution cancellation, timeout management, distributed execution, or concurrent simulation scheduling.

### Initial Simulation Models

#### 8.6 Lumped-Capacitance Heat Transfer

**Status:** Implemented Foundation

Adapts the existing analytical lumped-capacitance heat transfer function into the simulation model architecture.

Current scope:

* Transient object temperature calculation.
* Convective heat transfer representation.
* Exponential temperature response.
* Explicit thermal input parameters.
* Time and temperature output series.

Physical assumptions:

* Uniform object temperature.
* Constant material properties.
* Constant ambient temperature.
* Constant heat transfer coefficient.
* Negligible internal temperature gradients.
* No internal heat generation or phase transformation.

The model shall not be presented as a general-purpose industrial furnace or equipment simulation.

#### 8.7 Heating-Holding-Cooling Thermal Profile

**Status:** Implemented Foundation

Adapts the existing programmed thermal profile generator into the simulation model architecture.

Current scope:

* Linear heating stage.
* Optional holding stage.
* Linear cooling stage.
* Time and temperature output series.
* User-defined target temperature, rates, and durations.

The model represents an idealized programmed temperature profile. It does not independently solve heat transfer, thermal lag, temperature gradients, phase transformations, or equipment energy consumption.

### Simulation Architecture Requirements

1. Simulation models shall implement a clearly defined execution interface.
2. Model identifiers shall be unique and stable.
3. Simulation results shall contain explicitly named outputs and corresponding units.
4. Simulation parameters shall be validated before or during model execution.
5. Equipment-model associations shall be explicit.
6. Simulation execution shall be independent of application presentation logic.
7. Visualization shall consume simulation results without independently modifying computational outputs.
8. Model assumptions and physical applicability shall be documented.
9. Simulation failures shall be reported explicitly.
10. Existing calculation and simulation interfaces shall remain compatible unless an approved architectural change justifies modification.
11. Identical supported inputs and model configurations shall produce reproducible outputs for deterministic models.
12. Model verification status shall remain distinguishable from successful software execution.

### Planned Deliverables

* Reusable simulation model interface.
* Structured simulation result contract.
* Simulation registry.
* Equipment-to-model association mechanism.
* Simulation execution coordinator.
* Initial reusable thermal simulation models.
* Parameter and unit conventions.
* Simulation provenance and error-reporting conventions.
* Automated simulation architecture tests.
* Documented physical assumptions and model limitations.

### Completion Criteria

1. Simulation models can be registered and retrieved independently.
2. Equipment-model assignments are explicit and validated.
3. The executor rejects models that are not assigned to the selected equipment.
4. Simulation results satisfy documented structural and unit requirements.
5. Initial thermal simulation adapters pass automated tests.
6. Simulation execution remains independent of visualization and application presentation.
7. Existing calculation and simulation interfaces remain compatible.
8. Execution behavior and limitations are documented.
9. Deterministic models produce reproducible outputs for identical supported inputs.
10. Model software verification and physical validation status are reported separately.

Completion of the simulation architecture establishes a reusable execution foundation. It does not imply that equipment-specific industrial simulations, advanced numerical solvers, or experimentally validated physical models are already available.

## 9. Phase 5: Engineering Analysis and Visualization

**Priority:** High

**Status:** Partially Implemented

**Dependencies:** Phase 2: Deterministic Calculation Engine, Phase 3: Equipment Architecture, and Phase 4: Simulation Architecture.

### Objectives

Establish a reusable engineering analysis and result-presentation layer that transforms calculation and simulation outputs into interpretable engineering information.

This phase shall provide the infrastructure required to inspect, analyze, visualize, compare, and export engineering results without coupling scientific computation to application presentation logic.

The platform shall distinguish four primary responsibilities:

1. Simulation output: numerical results generated by calculation and simulation models.
2. Engineering analysis: quantitative interpretation and processing of numerical results.
3. Visualization: graphical representation of engineering data.
4. Data export and reporting: structured delivery of engineering results for external use and documentation.

Application presentation shall consume these capabilities without becoming the authoritative location of scientific calculations or engineering analysis logic.

### Current Capabilities

The repository currently provides the following functionality:

**Engineering Interface**

* Streamlit-based scientific computing interface.
* Calculator and simulation navigation.
* Structured input forms.
* Input constraints and validation feedback.
* Numerical result presentation.
* Engineering equations and model-assumption panels.
* Error handling for supported calculator and simulation operations.

**Engineering Metrics**

* Thermal-cycle heating duration.
* Thermal-cycle holding duration.
* Thermal-cycle cooling duration.
* Total thermal-cycle duration.
* Lumped-capacitance time constant.
* Initial, final, and ambient temperatures.
* Simulation data-point counts and duration information.

These metrics are currently calculated or presented within application workflows. A reusable engineering analysis module has not yet been established.

**Visualization**

* Interactive Plotly thermal-cycle visualization.
* Temperature-versus-time representation.
* Thermal-process phase transition markers.
* Target-temperature reference line.
* Interactive transient heat-transfer temperature chart.
* Ambient-temperature reference line.

**Data Export**

* CSV serialization of time-series simulation data.
* Explicit column names and units.
* Multiple output-column support.
* Validation of numerical values, column lengths, and duplicate headers.
* Streamlit download integration for thermal-cycle data.

The existing CSV export utility is not yet integrated as a generic exporter for every SimulationResult.

### Engineering Analysis Architecture

The engineering analysis layer shall be independent of the simulation execution layer and application presentation.

Its responsibilities shall include:

* Processing structured simulation outputs.
* Calculating derived engineering quantities.
* Evaluating simulation output characteristics.
* Comparing numerical results.
* Supporting parameter and scenario analysis.
* Providing analysis outputs with explicit units and documented calculation methods.
* Preserving the relationship between original simulation results and derived analytical quantities.

Analysis functions shall not silently modify original simulation outputs.

Derived quantities shall identify their calculation methods, assumptions, units, and applicable limitations.

### Visualization Architecture

Visualization shall be implemented as a separate presentation responsibility.

Requirements:

* Visualization components shall consume structured calculation or simulation outputs.
* Visualization logic shall not independently modify scientific results.
* Plot configuration shall remain separate from physical calculation logic.
* Axis labels, quantities, and units shall be explicit.
* Interactive visualization shall support engineering inspection where appropriate.
* Visualization components shall be reusable across compatible engineering domains.
* Unsupported or unavailable data shall be handled without generating misleading graphical representations.

Future visualization capabilities may include:

* Temperature and pressure profiles.
* Heat-transfer and energy-flow diagrams.
* Process-variable relationships.
* Spatial temperature distributions.
* Equipment-level visualization.
* Comparative plots across multiple simulation scenarios.
* Three-dimensional engineering visualization.

The advanced 3D equipment workspace is managed under Phase 9.

### Engineering Analysis Capabilities

#### 5.1 Derived Engineering Metrics

**Status:** Partially Implemented

Provide engineering quantities derived from calculation and simulation outputs.

Current capabilities include thermal-cycle durations and selected transient heat-transfer metrics.

Remaining work:

* Establish reusable metric-calculation interfaces.
* Standardize derived quantity definitions and units.
* Document calculation methods and assumptions.
* Support model-specific and domain-specific engineering metrics.
* Preserve numerical precision and reproducibility.

#### 5.2 Statistical and Numerical Analysis

**Status:** Planned

Establish reusable methods for analyzing numerical simulation outputs.

Potential capabilities:

* Minimum and maximum values.
* Mean and other descriptive statistics.
* Standard deviation and distribution characteristics.
* Numerical integration and cumulative quantities.
* Peak and transition-point detection.
* Time-dependent engineering indicators.

Each method shall document its mathematical definition, numerical implementation, applicable data requirements, and limitations.

#### 5.3 Sensitivity Analysis

**Status:** Planned

Evaluate how changes in selected input parameters affect engineering outputs.

Future requirements:

* Parameter variation.
* Controlled parameter ranges.
* Output response evaluation.
* Sensitivity indicators.
* Parameter influence comparison.
* Reproducible scenario configuration.

Sensitivity analysis shall distinguish local and global methods where applicable and shall not imply physical certainty beyond the underlying model.

#### 5.4 Uncertainty Analysis

**Status:** Planned

Establish methods for evaluating the influence of uncertain inputs, parameters, and model assumptions on engineering outputs.

Potential capabilities:

* Input uncertainty representation.
* Uncertainty propagation.
* Scenario-based uncertainty evaluation.
* Statistical sampling methods.
* Output uncertainty intervals.
* Sensitivity of results to uncertain parameters.

Uncertainty analysis shall distinguish numerical uncertainty, input uncertainty, and model-form uncertainty where sufficient information is available.

#### 5.5 Multi-Scenario Comparison

**Status:** Planned

Enable structured comparison of multiple calculation or simulation configurations.

Requirements:

* Store and identify scenario inputs.
* Associate results with their originating configurations.
* Compare compatible output quantities.
* Preserve unit consistency.
* Present numerical and graphical comparisons.
* Identify differences in assumptions and model configurations.

Comparison shall not combine physically incompatible outputs without explicit conversion or justification.

### Visualization and Result Presentation Components

#### 5.6 Interactive Engineering Visualization

**Status:** Partially Implemented

Current implementation includes Plotly-based thermal-cycle and transient heat-transfer charts.

Remaining work:

* Establish reusable visualization interfaces.
* Standardize chart metadata and axis conventions.
* Support generic SimulationResult outputs.
* Expand supported engineering chart types.
* Separate visualization configuration from application workflows.
* Introduce validation for visualization inputs.

#### 5.7 Engineering Result Presentation

**Status:** Partially Implemented

The current application presents numerical outputs, selected engineering metrics, equations, assumptions, and limitations.

Remaining work:

* Establish consistent result presentation components.
* Standardize engineering units and significant figures.
* Present warnings and applicability information consistently.
* Support structured tables and comparative results.
* Distinguish calculated, derived, estimated, and experimentally measured quantities.
* Display model verification and physical validation information where available.

### Data Export and Engineering Reporting

#### 5.8 Structured Data Export

**Status:** Partially Implemented

The current CSV utility supports validated time-series export with explicit units.

Remaining work:

* Integrate export directly with structured SimulationResult objects.
* Support multiple output series and compatible result structures.
* Preserve simulation identifiers and relevant metadata.
* Define standardized export conventions.
* Evaluate additional formats where justified.
* Address spreadsheet formula injection risks in exported textual fields.
* Establish export tests for supported data structures.

Export functionality shall preserve numerical values and units without introducing undocumented transformations.

#### 5.9 Engineering Report Generation

**Status:** Planned

Establish a reporting capability for documenting engineering calculations and simulation results.

Potential report contents:

* Project and simulation identification.
* Equipment and model identification.
* Input parameters and units.
* Calculation and simulation outputs.
* Derived engineering metrics.
* Visualizations.
* Governing equations.
* Model assumptions and limitations.
* Data sources and references.
* Verification and validation status.
* Execution metadata and reproducibility information.

Reports shall distinguish model predictions from experimental observations and shall not imply experimental validation without supporting evidence.

### Application Presentation Requirements

1. Users shall be able to access implemented calculators and simulation workflows through the application interface.
2. Required inputs and supported units shall be clearly identified.
3. Invalid inputs shall be handled without producing misleading results.
4. Numerical outputs shall be presented with explicit units.
5. Relevant engineering equations, assumptions, and limitations shall be accessible.
6. Visualization shall represent the underlying numerical data accurately.
7. Application presentation shall remain independent of scientific calculation logic.
8. Core calculation and simulation functionality shall remain available without an AI connection.
9. Errors and unsupported conditions shall be communicated explicitly.
10. Existing application functionality shall remain compatible during architectural expansion.

### Planned Deliverables

* Reusable engineering analysis architecture.
* Standardized derived engineering metrics.
* Statistical and numerical analysis utilities.
* Sensitivity analysis infrastructure.
* Uncertainty analysis infrastructure.
* Multi-scenario comparison capabilities.
* Reusable engineering visualization interfaces.
* Structured engineering result presentation components.
* Generic SimulationResult export integration.
* Standardized export conventions.
* Engineering report generation infrastructure.
* Automated tests for analysis, visualization interfaces, and export functionality.
* Documentation of mathematical methods, assumptions, and limitations.

### Completion Criteria

1. Engineering analysis responsibilities are separated from simulation execution and application presentation.
2. Derived engineering quantities have documented equations, units, and assumptions.
3. Analysis operations preserve original simulation outputs.
4. Reusable analysis functions can process supported numerical outputs.
5. Visualization components consume structured engineering data without modifying scientific results.
6. Relevant engineering plots display explicit quantities, units, and reference information.
7. Structured simulation outputs can be exported through documented interfaces.
8. Exported data preserve numerical values and unit information.
9. Engineering result presentation consistently communicates assumptions and limitations.
10. Analysis and visualization components pass automated tests.
11. Existing calculator and simulation workflows remain compatible.
12. Numerical and engineering interpretations remain traceable to their originating inputs and models.

Completion of this phase establishes reusable engineering analysis and result-presentation infrastructure. It does not imply that advanced sensitivity analysis, uncertainty analysis, multi-scenario analysis, or automated engineering reporting have already been implemented.


## 10. Phase 6: Scientific Data and Validation Infrastructure

**Status:** Partially Implemented Foundation

**Priority:** Critical

**Dependencies:** Phases 1–5

### Objectives

Establish a scientific data infrastructure that provides consistent, traceable, versioned, and verifiable reference data for ThermoForge calculation and simulation models.

This phase shall establish the separation between scientific reference data, calculation logic, simulation execution, and engineering result presentation.

The infrastructure shall support the current engineering platform while providing a foundation for future chemical thermodynamics, metallurgical engineering, iron oxide reduction, and solar thermochemical process modeling.

The data architecture shall define reusable structures and interfaces rather than requiring every future scientific dataset to be populated immediately.

### Current Capabilities

The repository currently provides:

* Python-based numerical calculation modules.
* Centralized unit definitions and conversion utilities.
* Input validation in selected calculation modules.
* Pytest-based unit and integration testing.
* Numerical comparisons using defined tolerances in selected tests.
* Documentation of data structures and scientific verification requirements.
* Documentation of uncertainty, reproducibility, and data management principles.

The existing implementation does not yet provide a dedicated scientific data repository, chemical species database, material property database, reference data management system, or scientific validation record infrastructure.

The universal gas constant is currently defined within the ideal gas calculator rather than maintained through a centralized physical constants repository.

Installed packages such as NumPy, SciPy, Pandas, and jsonschema provide potential implementation capabilities. Their presence in the development environment does not establish that they are formal project dependencies or that the corresponding data infrastructure has been implemented.

### Remaining Work

The following capabilities remain to be implemented:

* Centralized scientific data architecture.
* Physical constants repository.
* Chemical species data structures and repository interfaces.
* Material property data structures and repository interfaces.
* Temperature-dependent property model records.
* Chemical reaction and stoichiometric data structures.
* Thermodynamic reference data management.
* Data provenance and source traceability.
* Dataset schema validation and integrity checking.
* Dataset versioning and update management.
* Independent scientific reference comparison.
* Reusable numerical verification infrastructure.
* Scientific validation record management.
* Calculation reproducibility records.
* Uncertainty metadata and reporting conventions.

### 6.1 Scientific Data Architecture

ThermoForge shall maintain a dedicated scientific data layer independent of calculation and simulation implementations.

The architecture shall distinguish:

1. Scientific reference data.
2. User-provided input data.
3. Derived or calculated data.
4. Illustrative or demonstration data.
5. Verification and validation reference datasets.

The system shall not treat these data categories as interchangeable.

The scientific data layer shall provide controlled access to data through documented interfaces.

Calculation and simulation modules shall obtain reference data through appropriate interfaces rather than embedding material properties or reference datasets directly within calculation functions.

The architecture should support independent updates to scientific datasets without requiring unnecessary modifications to calculation logic.

Planned components include:

* Scientific data repository interfaces.
* Data record definitions.
* Data loading and validation services.
* Data source and provenance records.
* Dataset metadata and version information.
* Data integrity verification.

The initial implementation shall remain appropriately simple and shall not introduce unnecessary infrastructure before its requirements are established.

### 6.2 Physical Constants and Reference Data

Physical constants shall be maintained through a centralized and authoritative definition.

The existing universal gas constant shall be migrated from its current calculator-specific definition when the centralized repository is implemented.

The system shall support additional constants when required by implemented scientific models.

Each constant record should identify:

* Constant identifier.
* Name and scientific symbol.
* Numerical value.
* Unit and dimensional convention.
* Reference source.
* Applicable definition or convention.
* Dataset or record version.
* Additional scientific notes where necessary.

Reference data shall preserve their original definitions and applicable conventions.

Standard-state conventions, reference temperatures, standard pressures, and other thermodynamic conventions shall be explicitly documented where relevant.

A numerical value shall not be considered interchangeable with another value merely because both represent a similarly named physical quantity.

### 6.3 Chemical Species and Material Properties

The data architecture shall support chemical species and material property records.

Initial species architecture shall accommodate:

* Elemental species.
* Molecular species.
* Solid compounds.
* Liquid compounds.
* Gas-phase species.
* Aqueous species where supported.
* Additional material states required by future models.

Species records should identify:

* Stable species identifier.
* Name and chemical formula.
* Physical phase or state.
* Molar mass and its unit where available.
* Electrical charge where applicable.
* Supporting reference identifiers.
* Data validation status.

Material property records should identify:

* Associated species or material.
* Property identifier and name.
* Numerical value and unit.
* Reference temperature and pressure where applicable.
* Applicable phase and composition.
* Supporting source.
* Validation status.
* Additional applicability conditions.

Missing values shall remain explicitly missing.

A missing property shall never be interpreted as a physically meaningful zero.

The architecture shall distinguish pure chemical species from composition-dependent materials, solid solutions, and non-stoichiometric phases.

Additional representations shall be introduced when simple species records cannot adequately describe the physical system.

### 6.4 Temperature-Dependent Property Models

ThermoForge shall support explicit temperature-dependent property models.

Potential property models include:

* Specific heat capacity.
* Molar heat capacity.
* Enthalpy.
* Entropy.
* Gibbs free energy.
* Thermal conductivity.
* Other properties required by documented engineering models.

Each property model shall define:

* Model identifier.
* Associated species or material.
* Property represented.
* Governing equation or correlation.
* Coefficient definitions.
* Coefficient units.
* Output units.
* Applicable temperature range.
* Applicable phase.
* Reference source.
* Validation status.
* Numerical method where integration or iterative evaluation is required.

The implementation shall enforce or clearly communicate the applicability limits of a property model.

The application shall not silently extrapolate a correlation outside its documented temperature range.

A property correlation shall not be treated as universally valid across different material phases or incompatible equation conventions.

Phase transitions and discontinuities shall be handled explicitly when required by the underlying physical model.

### 6.5 Data Provenance and Traceability

Every scientific reference record shall retain sufficient information to identify its origin and applicable conditions.

Reference metadata should include:

* Source identifier.
* Authors or issuing organization.
* Publication or dataset title.
* Publication year or release version.
* Publisher or issuing institution.
* DOI or stable source identifier where available.
* Source URL where available.
* Retrieval date where applicable.
* Relevant table, equation, figure, page, or dataset location.
* Additional bibliographic information.

Scientific property records shall retain their relationship to the corresponding source.

Where available, provenance records should also identify:

* Original property definition.
* Original unit.
* Converted unit.
* Reference temperature.
* Reference pressure.
* Material phase.
* Composition.
* Standard-state convention.
* Reported uncertainty.
* Data transformation or derivation.
* Curator or reviewer information.

Source quality shall be evaluated according to relevance and reliability for the specific property and operating conditions.

Potential sources include peer-reviewed publications, established thermodynamic databases, authoritative handbooks, government or recognized scientific institutions, primary experimental studies, and validated reference datasets.

Accessibility or citation frequency alone shall not establish source authority.

A property without a traceable source shall be explicitly classified as user-provided, illustrative, or unverified as appropriate.

### 6.6 Data Storage, Integrity, and Versioning

The initial data architecture may support structured formats such as CSV and JSON.

CSV may be used for tabular records with consistent schemas.

JSON may be used for structured records containing nested objects, arrays, reaction coefficients, and model configurations.

A structured database backend such as SQLite may be considered when relationships, querying, transactional updates, or dataset management requirements justify it.

The storage implementation shall be selected according to actual data requirements rather than introducing database complexity prematurely.

Data loading shall validate:

* Required fields.
* Field types.
* Numerical validity.
* Unique identifiers.
* Unit definitions.
* Species and reaction references.
* Stoichiometric coefficient formats.
* Temperature and pressure ranges.
* Property model definitions.
* Data provenance.
* Validation status.

Invalid records shall produce explicit errors.

The application shall not silently discard invalid records or substitute fabricated values.

Dataset versioning shall preserve sufficient information to identify which data were used by a calculation.

Where appropriate, records shall retain:

* Dataset identifier.
* Dataset version.
* Source information.
* Retrieval or modification date.
* Validation status.
* Modification history.
* Related model version.

Deprecated records shall remain traceable for reproducibility but shall not be selected by default for new calculations.

### 6.7 Scientific Verification Infrastructure

Scientific verification shall be implemented as a reusable capability supporting calculation models, property correlations, and simulation models.

The verification infrastructure shall distinguish:

1. Software testing.
2. Numerical verification.
3. Independent scientific reference comparison.
4. Scientific model review.
5. Experimental or industrial validation.

These activities provide different forms of evidence and shall not be treated as equivalent.

Each implemented model should have a verification record containing:

* Model identifier.
* Governing equation.
* Reference input values.
* Reference conditions.
* Expected result.
* Calculated result.
* Output units.
* Reference source.
* Comparison tolerance.
* Absolute or relative error where applicable.
* Test outcome.
* Known limitations.

Verification references shall be sufficiently independent to provide meaningful comparisons.

Expected results shall not be generated exclusively by the same implementation being tested.

The infrastructure shall support appropriate numerical tolerances, dimensional consistency checks, and conservation checks.

Where applicable, verification shall consider:

* Mass conservation.
* Elemental conservation.
* Energy conservation.
* Electrical charge conservation.
* Numerical convergence.
* Thermodynamic consistency.
* Applicable physical constraints.

A passing software test suite shall not automatically establish scientific validity.

### 6.8 Validation Records and Reproducibility

ThermoForge shall maintain explicit records describing the verification and review status of data and models.

Data validation status and model validation status shall be distinguishable.

Initial data status categories shall include:

* `unverified`
* `source_verified`
* `numerically_verified`
* `scientifically_reviewed`
* `deprecated`

These categories shall describe the level of review actually completed.

They shall not imply experimental validation unless supporting experimental evidence exists.

Calculation records should retain sufficient information to reproduce the result.

Where applicable, calculation provenance shall include:

* Calculation identifier.
* Calculation timestamp.
* Calculator or model identifier.
* Model version.
* Input values and units.
* Converted internal values.
* Data source identifiers.
* Dataset version.
* Calculation assumptions.
* Numerical method.
* Output values and units.
* Warnings.
* Relevant verification status.

The system shall preserve the relationship between a calculated result, its input data, the scientific model, and the reference dataset used.

Changes to scientific data or model implementations shall trigger relevant regression tests.

Historical calculation results should remain interpretable even when reference datasets are updated.

### 6.9 Uncertainty and Scientific Limitations

Scientific data and model records shall preserve uncertainty information where available.

The architecture shall distinguish:

* Measurement or experimental uncertainty.
* Reference data uncertainty.
* Input uncertainty.
* Numerical uncertainty.
* Model-form uncertainty.

Uncertainty propagation shall be implemented only when its mathematical method and required input information are sufficiently defined.

When uncertainty propagation is unavailable, the application shall not claim a fully quantified uncertainty interval.

Numerical presentation precision shall not imply greater scientific accuracy than supported by the input data and model.

Rounding shall occur during presentation rather than prematurely during intermediate calculations.

The system shall communicate unsupported conditions, missing data, and model applicability limitations explicitly.

### Implementation Priorities

The implementation shall follow a dependency-aware sequence:

1. Establish scientific data architecture and record conventions.
2. Centralize existing physical constants.
3. Define reusable data schemas and validation rules.
4. Implement source metadata and provenance records.
5. Implement basic structured data loading and integrity checks.
6. Establish repository interfaces for physical constants and reference properties.
7. Introduce chemical species and material property records.
8. Introduce temperature-dependent property model records.
9. Implement independent numerical verification records.
10. Establish dataset versioning and calculation reproducibility.
11. Introduce model-specific scientific validation records.
12. Expand uncertainty support according to implemented model requirements.

The sequence may be adjusted when implementation dependencies or verification findings require it.

Advanced thermodynamic and metallurgical datasets shall not be populated before their scientific definitions and source requirements are established.

### Planned Deliverables

* Scientific data architecture documentation.
* Centralized physical constants repository.
* Chemical species data structures.
* Material property data structures.
* Temperature-dependent property model structures.
* Chemical reaction and stoichiometric data structures.
* Scientific reference metadata structures.
* Data provenance and traceability interfaces.
* Structured data loading and validation utilities.
* Dataset integrity checks.
* Dataset versioning conventions.
* Scientific verification record architecture.
* Independent reference comparison utilities.
* Calculation reproducibility metadata.
* Validation status conventions.
* Uncertainty metadata conventions.
* Automated tests for data integrity and scientific verification infrastructure.
* Documentation of data sources, conventions, applicability, and limitations.

### Completion Criteria

1. Scientific data structures are separated from calculation and simulation logic.
2. Physical constants are maintained through a centralized and consistent definition.
3. Core data entities have documented identifiers, fields, types, and units.
4. Chemical species and material property records support explicit phase and applicability information.
5. Temperature-dependent property records define equations, coefficients, units, and valid ranges.
6. Scientific reference records preserve traceable source information.
7. Data loading validates required fields, identifiers, types, units, and applicable relationships.
8. Missing or invalid data cannot silently become plausible numerical values.
9. Dataset version information can be retained for reproducible calculations.
10. Data provenance is distinguishable from numerical verification and scientific review.
11. Independent reference comparisons can be represented through documented verification records.
12. Verification records preserve reference conditions, expected results, calculated results, and tolerances.
13. Relevant regression tests can detect unintended changes to scientific calculations.
14. Calculation records can identify the models and datasets used to generate results.
15. Uncertainty and unsupported model conditions are communicated without implying unjustified precision.
16. Automated tests cover implemented data structures, loading, integrity checks, and verification utilities.
17. Existing calculation, equipment, simulation, and analysis functionality remains compatible.

Completion of this phase establishes scientific data and validation infrastructure. It does not imply that all thermodynamic datasets have been populated, all scientific models have been independently verified, or all models have undergone experimental or industrial validation.

Scientific verification remains a continuous requirement across subsequent development phases.


## 11. Phase 7: Engineering Domain Models

**Status:** Planned

**Priority:** Critical

**Dependencies:** Phases 1–6

### 7.1 Purpose

Establish reusable engineering domain models that represent the physical, chemical, and mathematical concepts required by engineering calculations and simulations.

This phase introduces domain-specific representations and model interfaces without duplicating the responsibilities of the Deterministic Calculation Engine, Simulation Engine, or Scientific Data Infrastructure.

Engineering domain models shall use shared calculation capabilities and traceable scientific data while maintaining clear separation between domain definitions, numerical computation, and application interfaces.

### 7.2 Engineering Domain Architecture

The domain architecture should support the gradual introduction of:

- Thermodynamic models.
- Heat-transfer models.
- Fluid-mechanics models.
- Chemical engineering models.
- Metallurgical engineering models.
- Mechanical and process engineering models where justified.

Domain modules should have explicit responsibilities, documented interfaces, and defined dependencies.

Domain models must not introduce hidden dependencies on the user interface.

### 7.3 Physical and Chemical Representations

The architecture should support structured representations of:

- Physical quantities and units.
- Chemical species and molecular formulas.
- Material phases and phase identifiers.
- Material properties.
- Chemical reactions.
- Stoichiometric coefficients.
- Reaction direction.
- Reference states.
- Model parameters and applicability conditions.

Chemical reaction representations must support element-balance verification and charge balance where ionic species are involved.

A balanced reaction does not automatically establish thermodynamic feasibility.

### 7.4 Material Property Models

Domain models should support:

- Constant material properties.
- Temperature-dependent properties.
- Explicit property units.
- Applicable temperature and pressure ranges.
- Phase-specific property definitions.
- Property source references.
- Validity and uncertainty information.

Temperature-dependent property models must document their mathematical form, input range, units, and limitations.

Property models must use traceable data from the Scientific Data and Validation Infrastructure.

### 7.5 Reaction and Thermodynamic Model Foundations

The domain architecture should provide reusable representations for:

- Chemical reaction stoichiometry.
- Standard-state thermodynamic properties.
- Reaction enthalpy.
- Reaction entropy.
- Reaction Gibbs free energy.
- Reaction quotient.
- Equilibrium relationships.

The following thermodynamic relationships must use consistent definitions and standard states:

- Reaction Gibbs energy.
- Standard reaction Gibbs energy.
- Equilibrium constant.
- Activities and dimensionless equilibrium expressions.

For equilibrium relationships, the implementation must respect:

\[
\Delta_r G = 0
\]

at equilibrium and:

\[
\Delta_r G^\circ = -RT\ln K
\]

The equilibrium constant must be defined using dimensionless activities and explicitly documented standard states.

The value of an equilibrium constant alone is insufficient to determine an arbitrary equilibrium composition. Additional information may include initial composition, elemental balances, phase constraints, activity models, and equations of state.

A general-purpose equilibrium solver is not required for the initial release.

### 7.6 Model Interfaces and Applicability

Every domain model should expose or document:

- Model identifier.
- Model name and description.
- Governing equations.
- Required inputs.
- Output quantities and units.
- Scientific assumptions.
- Applicable conditions.
- Required data dependencies.
- Numerical method where applicable.
- Known limitations.
- Verification status.

Unsupported conditions must be rejected or clearly identified rather than silently extrapolated.

### 7.7 Numerical Method Requirements

Where numerical methods are required, each implementation must document:

- Numerical algorithm.
- Convergence criteria.
- Iteration limits.
- Numerical tolerances.
- Failure handling.
- Verification cases.

The use of a numerical solver does not replace verification of the governing equations and input data.

### 7.8 Deliverables

Expected deliverables include:

- Reusable engineering domain package structure.
- Chemical species and reaction representations.
- Material property model interfaces.
- Domain model contracts.
- Applicability and assumption definitions.
- Integration with the deterministic calculation and scientific data layers.
- Unit and integration tests.
- Model documentation and verification records.

### 7.9 Completion Criteria

This phase may be considered complete when:

1. Domain responsibilities and interfaces are documented.
2. Domain models can use shared calculation capabilities without duplicating their implementation.
3. Chemical species and reaction representations support the required validation.
4. Material property models expose units, sources, and applicable conditions.
5. Numerical methods have documented convergence and failure behavior.
6. Domain models can be tested independently of the user interface.
7. Scientific assumptions and limitations are explicit.
8. The implementation is consistent with the architectural decisions.

---

## 12. Phase 8: Metallurgical Engineering Capabilities

**Status:** Planned

**Priority:** High

**Dependencies:** Phases 1–7

### 8.1 Purpose

Develop specialized metallurgical thermodynamics and process-analysis capabilities on top of the shared engineering platform.

This phase preserves the original scientific objectives of ThermoForge while integrating them into the broader Integrated Engineering Simulation Platform.

The development sequence must follow scientific dependencies. Advanced metallurgical calculations must not bypass the required property data, reaction definitions, thermodynamic relationships, or verification procedures.

### 8.2 Advanced Thermodynamics

The platform should progressively support:

- Temperature-dependent heat capacity.
- Numerical integration of heat capacity.
- Temperature-dependent enthalpy.
- Entropy calculations.
- Temperature-dependent Gibbs free energy.
- Reaction Gibbs energy.
- Reaction quotient.
- Chemical equilibrium relationships.
- Additional material properties where supported by reliable data.

The implementation should distinguish constant-property approximations from temperature-dependent models.

Every model must document its equations, units, data sources, assumptions, operating range, verification procedure, and limitations.

### 8.3 Metallurgical Thermodynamics

Metallurgical thermodynamic capabilities should include:

- Iron oxide thermodynamic properties.
- Reaction enthalpy and Gibbs energy.
- Temperature-dependent reaction properties.
- Oxygen chemical potential.
- Gas-solid reaction relationships.
- Phase identification and stability analysis.
- Material and elemental balances.
- Energy balances.
- Comparison of supported reduction routes.

The initial iron oxide system should consider:

- Hematite, Fe2O3.
- Magnetite, Fe3O4.
- Wüstite, Fe1-xO, within its applicable stability range.
- Metallic iron, Fe.
- Relevant gaseous reductants and products.

The stability of an iron oxide phase depends on temperature, oxygen potential, composition, and the selected thermodynamic model.

Wüstite must not be treated as universally stable under all conditions.

### 8.4 Oxygen Chemical Potential and Phase Relationships

The platform should support oxygen chemical potential calculations and, when sufficient data are available, temperature-oxygen partial pressure relationships.

For an ideal gas representation:

\[
\mu_{O_2} =
\mu_{O_2}^{\circ}(T)
+ RT\ln\left(\frac{p_{O_2}}{p^\circ}\right)
\]

The pressure ratio must be dimensionless.

The implementation must maintain consistent conventions when expressing oxygen chemical potential per mole of molecular oxygen or per mole of oxygen atoms.

Any temperature-logarithmic oxygen partial pressure diagram must document:

- Reaction definitions.
- Standard states.
- Thermodynamic data sources.
- Phase assumptions.
- Applicable temperature range.
- Numerical methods.
- Interpretation of phase boundaries.
- Known limitations.

Authoritative phase diagrams must not be generated from incomplete or unverified data.

### 8.5 Iron Oxide Reduction Analysis

Reduction models should progressively support:

- Species and phase selection.
- Balanced reaction formulation.
- Standard and non-standard Gibbs energy.
- Temperature-dependent thermodynamic properties.
- Gas composition and pressure.
- Oxygen balance.
- Iron inventory.
- Theoretical iron yield.
- Comparison of hydrogen-based reduction.
- Comparison of carbon monoxide-based reduction.
- Comparison of solid-carbon reduction where supported.

The analysis must distinguish:

1. Reaction stoichiometry.
2. Standard-state thermodynamic feasibility.
3. Non-standard reaction Gibbs energy.
4. Chemical equilibrium.
5. Theoretical material balance.
6. Process performance.

Calculations should identify the initial material inventory, reaction conditions, assumed conversion basis, and mass-balance boundaries.

A thermodynamically favorable reaction does not automatically establish that the reaction is kinetically achievable or industrially practical.

### 8.6 Solar Thermochemical Process Modeling

Solar thermochemical reduction analysis should progressively include:

- Solar thermal process assumptions.
- Target reaction temperatures.
- Thermodynamic properties of reactants and products.
- Reaction enthalpy.
- Sensible heating requirements.
- Oxygen removal.
- Theoretical iron production.
- Preliminary thermal energy balance.
- Thermal losses.
- Redox-cycle mass balance.
- Sensitivity analysis.
- Comparison with conventional reduction routes.

The analysis must distinguish:

- Thermodynamic feasibility.
- Required thermal conditions.
- Theoretical chemical conversion.
- Heat-transfer performance.
- Solar collection efficiency.
- Thermal losses.
- Redox-cycle regeneration.
- Material durability.
- Economic feasibility.

These quantities must not be collapsed into a single unsupported feasibility score.

The system boundary, solar input assumptions, reaction pathway, temperature assumptions, material inventory, energy requirements, and loss estimates must be explicitly documented.

### 8.7 Scientific Data and Verification Requirements

Metallurgical models must use traceable and applicable thermodynamic data.

Verification should include:

- Balanced reaction checks.
- Unit consistency.
- Reference-state consistency.
- Independent Gibbs energy calculations.
- Mass-balance checks.
- Energy-balance checks where applicable.
- Numerical convergence checks.
- Sensitivity to uncertain or estimated input data.

Metallurgical models should reuse the engineering analysis infrastructure established in Phase 5 for sensitivity and uncertainty analysis where applicable. Domain-specific implementations must preserve the underlying analysis methodology while defining relevant parameters, uncertainty sources, and engineering interpretations.

Sensitivity and uncertainty analysis capabilities must not be considered implemented until their corresponding methods, numerical behavior, and verification requirements have been satisfied.

The absence of reliable data must be treated as a scientific limitation and may require a preliminary research task.

### 8.8 Implementation Dependency Order

Development must remain consistent with the implementation priority defined in `04_THERMODYNAMIC_MODELS.md`.

The progression includes:

1. Temperature and unit conversion.
2. Ideal gas law.
3. Sensible heat.
4. Basic closed-system first-law energy balance.
5. Enthalpy change using constant heat capacity.
6. Gibbs free energy using explicitly defined supported models.
7. Temperature-dependent properties.
8. Reaction stoichiometry.
9. Reaction thermodynamics and equilibrium relationships.
10. Iron oxide reduction models.
11. Oxygen potential calculations and diagrams.
12. Solar thermochemical reduction analysis.

The first six foundations are addressed by the earlier calculation-engine roadmap and their actual implementation status must be verified independently.

Changes to this order require documented technical justification when dependencies or verification results reveal a necessary adjustment.

### 8.9 Deliverables

Expected deliverables include:

- Advanced thermodynamic calculation models.
- Metallurgical thermodynamic data integration.
- Iron oxide reaction models.
- Oxygen potential calculation capabilities.
- Reduction-route comparison tools.
- Material and energy balance analysis.
- Solar thermochemical process models.
- Scientific verification records.
- Sensitivity and limitation documentation.

### 8.10 Completion Criteria

This phase may be considered complete when:

1. Implemented models use traceable and applicable scientific data.
2. Reaction equations are balanced.
3. Thermodynamic calculations use consistent units and reference states.
4. Applicable phase stability limitations are documented.
5. Iron oxide reduction calculations have independently verified reference cases.
6. Material balances are consistent within documented tolerances.
7. Solar thermochemical calculations expose their energy boundaries and assumptions.
8. Sensitivity and uncertainty are reported where relevant.
9. Thermodynamic feasibility is not presented as proof of kinetic or industrial feasibility.
10. Scientific limitations are visible and reproducible.

---

## 13. Phase 9: Advanced Simulation and 3D Equipment Workspace

**Status:** Planned

**Priority:** High

**Dependencies:** Phases 1–8

### 9.1 Purpose

Expand the Simulation Platform from its initial model execution foundation into a more capable engineering simulation environment.

This phase connects equipment representations, mathematical simulation models, engineering analysis, and interactive equipment visualization without conflating their responsibilities.

### 9.2 Advanced Simulation Capabilities

Future simulation capabilities may include:

- Steady-state simulation.
- Transient simulation.
- Coupled engineering models.
- Multi-component process simulation.
- Equipment-specific mathematical models.
- Multi-stage simulation workflows.
- Model parameter management.
- Scenario comparison.
- Sensitivity and uncertainty integration.
- Structured simulation result management.

Simulation execution must remain independent of the user interface.

The simulation architecture should support explicit model compatibility, parameter validation, reproducible execution, and structured results.

### 9.3 Equipment-Specific Simulation Models

Equipment representations may progressively support dedicated mathematical models for:

- Blast Furnace.
- Electric Arc Furnace.
- Rotary Kiln.
- Heat Exchanger.
- Industrial Reactor.
- Other equipment where justified by engineering requirements.

An equipment object is not automatically a physical simulation model.

One equipment type may support multiple simulation models, and a simulation model may apply to multiple compatible equipment types.

Compatibility must be explicit and scientifically justified.

### 9.4 Simulation Execution and Reliability

Advanced simulation execution should consider:

- Execution lifecycle management.
- Input and parameter validation.
- Solver configuration.
- Numerical stability.
- Convergence monitoring.
- Failure reporting.
- Execution status.
- Reproducibility.
- Model and data version tracking.
- Appropriate resource management.

Background execution, cancellation, timeout management, parallel execution, and distributed execution may be introduced when demonstrated requirements justify them.

### 9.5 Engineering Analysis Integration

Simulation outputs should integrate with the Engineering Analysis and Visualization capabilities.

Potential capabilities include:

- Simulation result inspection.
- Process variable comparison.
- Time-series analysis.
- Parameter sensitivity.
- Scenario comparison.
- Uncertainty visualization.
- Engineering performance indicators.
- Structured result export.

Analysis must consume simulation outputs without silently changing the underlying computational results.

### 9.6 3D Equipment Workspace

The platform should progressively introduce an interactive 3D equipment workspace.

Expected capabilities include:

- Equipment 3D representation.
- Rotate and zoom interaction.
- Component selection.
- Equipment cutaway views.
- Component-level inspection.
- Visual process representation.
- Animation where appropriate.
- Connection between equipment components and supported engineering models.

The 3D workspace is a visualization and interaction layer. It must not become the source of scientific calculations.

### 9.7 Visualization and Scientific Classification

ThermoForge must preserve the distinction between:

- Illustrative Visualization.
- Mathematical Simulation.
- Validated Simulation.

A visually realistic equipment model does not establish scientific validity.

Visualization must consume structured computational results and must not introduce undocumented physical assumptions.

A simulation may only be classified as validated when appropriate experimental or industrial reference evidence has been evaluated and documented.

### 9.8 Deliverables

Expected deliverables include:

- Advanced simulation execution capabilities.
- Equipment-specific mathematical model interfaces.
- Expanded simulation workflows.
- Structured engineering analysis integration.
- Interactive 3D equipment workspace.
- Component-level visualization.
- Simulation and visualization traceability.
- Verification and validation documentation.

### 9.9 Completion Criteria

This phase may be considered complete when:

1. Advanced simulations execute through defined model interfaces.
2. Equipment and simulation models remain independently represented.
3. Model compatibility is explicitly managed.
4. Simulation results retain their inputs, assumptions, and model metadata.
5. Numerical failures and convergence issues are reported.
6. Engineering analysis consumes structured results consistently.
7. The 3D workspace supports its documented interactions.
8. Visualization does not alter scientific calculations.
9. Simulation classification accurately reflects its verification and validation evidence.

---

## 14. Phase 10: Optional AI Integration

**Status:** Planned

**Priority:** Medium

**Dependencies:** Phases 1–9, with AI-independent core functionality maintained

### 10.1 Purpose

Introduce optional AI capabilities to improve accessibility, engineering workflow guidance, documentation, and interpretation.

AI is an assisting layer and must not become an authoritative calculation engine or a mandatory dependency for core functionality.

### 10.2 Supported AI Capabilities

Potential capabilities include:

- Interpreting supported engineering calculation requests.
- Extracting candidate input values and units.
- Identifying missing or ambiguous information.
- Recommending supported calculators or simulation models.
- Explaining governing equations.
- Summarizing computational results.
- Explaining model assumptions and limitations.
- Guiding users through supported engineering workflows.
- Assisting with technical documentation.

### 10.3 AI and Deterministic Computation Boundary

All numerical engineering results must originate from the deterministic calculation or simulation engines.

AI may prepare candidate inputs, but those inputs must pass the relevant validation procedures before computation.

AI-generated explanations must remain consistent with the actual equations, inputs, outputs, assumptions, and limitations.

AI must not:

- Fabricate material properties.
- Invent scientific references.
- Generate unsupported numerical results.
- Bypass engineering input validation.
- Replace authoritative computational outputs.
- Present unsupported models as validated.
- Conceal uncertainty or model limitations.

### 10.4 Reliability and Security

AI integration should consider:

- Optional availability.
- Graceful failure.
- Secure credential handling.
- External service dependency management.
- User input validation.
- Clear separation between generated explanations and computational results.

The platform must remain useful when AI services are unavailable.

Autonomous unrestricted research agents and unsupervised engineering decisions are outside the initial scope.

### 10.5 Deliverables

Expected deliverables include:

- Optional AI integration interface.
- Supported engineering request interpretation.
- Input extraction and validation workflow.
- Calculator and model recommendation.
- Result explanation interface.
- AI limitation and security documentation.
- Tests for AI-independent core functionality.

### 10.6 Completion Criteria

This phase may be considered complete when:

1. AI functionality remains optional.
2. Numerical results originate exclusively from authoritative computational engines.
3. Candidate inputs pass engineering validation.
4. Unsupported requests are explicitly identified.
5. AI explanations remain consistent with computational results.
6. Scientific data and references are not fabricated.
7. Credentials are handled securely.
8. The core application remains operational without AI services.

---

## 15. Prioritization Framework

Features shall be prioritized using four considerations:

* Scientific value.
* User value.
* Implementation effort.
* Availability and reliability of required data.

A feature with high scientific value but insufficient reliable data may require a preliminary research task before implementation.

A feature that is easy to implement shall not automatically take priority over a more valuable and scientifically necessary capability.

## 16. Release Management

ThermoForge shall use versioned releases and explicit release criteria.

Release milestones represent product delivery points. They are not development phases and do not replace the engineering and scientific work defined in the roadmap.

### 16.1 Versioning Convention

A proposed versioning convention is:

- Major version: substantial architectural or compatibility changes.
- Minor version: new functionality that remains compatible with the documented interface.
- Patch version: backward-compatible corrections and small improvements.

The initial project may use `0.1.0` as a development version.

Version numbers shall not imply scientific validation beyond the verification and validation work actually completed.

### 16.2 Initial Release Milestone

The Initial Release is a product milestone managed under Release Management, not a separate development phase.

Its purpose is to deliver a usable, reproducible, documented, and verifiable initial version of ThermoForge.

The initial release scope should prioritize reliability, transparency, and reproducibility over feature count.

Expected deliverables include:

- Working initial application.
- Reproducible installation instructions.
- User guide.
- Documentation of supported calculations and models.
- Governing equations and assumptions.
- Scientific verification test suite for supported calculations.
- Known limitations.
- Version information.
- Troubleshooting guidance.

### 16.3 Initial Release Completion Criteria

The Initial Release milestone may be achieved when:

1. Installation and execution instructions are documented and reproducible.
2. Supported calculators pass their defined software and numerical verification tests.
3. Implemented functionality is consistent with the published documentation.
4. Equations, units, assumptions, and limitations are disclosed.
5. Known defects and unsupported capabilities are documented.
6. A new user can install and run the application without undocumented steps.
7. Release contents and compatibility information are recorded.

A feature must not be included as completed solely because its documentation exists.

Scientific claims must reflect the actual verification evidence available at release time.

### 16.4 Release Documentation

Each release should document:

- Added functionality.
- Changed equations or models.
- Updated scientific data.
- Corrected defects.
- Verification and validation status.
- Known limitations.
- Compatibility changes.
- Relevant model and data versions.

### 16.5 Release Readiness

Release readiness should be reviewed against the actual implementation, test results, documentation, and known limitations.

The achievement of the Initial Release milestone does not imply that all long-term roadmap phases are complete.

## 17. Risk Management

The project shall monitor the following risks.

### 19.1 Scientific Errors

Risk: Incorrect equations, assumptions, or data produce misleading results.

Mitigation: Independent verification, traceable sources, unit tests, and explicit model limitations.

### 19.2 Scope Expansion

Risk: Advanced features delay completion of a usable initial application.

Mitigation: Maintain a limited MVP and introduce advanced models incrementally.

### 19.3 Missing Data

Risk: Required thermodynamic properties are unavailable or inconsistent.

Mitigation: Conduct data feasibility checks before implementing data-dependent models.

### 19.4 Excessive AI Dependence

Risk: The application becomes dependent on generated explanations or external AI services.

Mitigation: Maintain a deterministic calculation engine and independent core functionality.

### 19.5 Poor Reproducibility

Risk: Results cannot be reproduced after code or data changes.

Mitigation: Record model versions, inputs, units, assumptions, and relevant data identifiers.

### 19.6 Implementation Complexity

Risk: Premature abstraction or unnecessary dependencies increase development difficulty.

Mitigation: Introduce architecture and dependencies in response to demonstrated requirements.

## 18. Roadmap Governance

The roadmap shall be reviewed when:

* A development phase is completed.
* A major requirement changes.
* A scientific model proves unsuitable.
* Required data cannot be obtained reliably.
* Testing reveals a significant architectural issue.
* A new feature materially changes project priorities.

Completed tasks shall be recorded based on demonstrated results rather than intention.

A feature shall not be marked complete solely because its documentation exists.

## 19. Definition of Project Success

The initial project shall be considered successful when ThermoForge provides a usable scientific calculation application with verified core functionality, clear model limitations, and reproducible results.

Long-term success will depend on the application's ability to expand into more advanced engineering and metallurgical models while preserving scientific traceability and numerical reliability.

The ultimate objective is not merely to create more calculators.

It is to establish a trustworthy and extensible scientific computation platform.

---

**End of Document**
