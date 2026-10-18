# ThermoForge Development Roadmap

**Document ID:** TF-ROADMAP-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Development Roadmap
**Last Updated:** October 2026

## 1. Purpose

This document defines the planned development sequence for ThermoForge, from project preparation to a functional scientific calculation application and future metallurgical research capabilities.

The roadmap establishes development priorities, milestones, deliverables, dependencies, and completion criteria.

It is intended to prevent premature implementation of advanced features before the underlying software architecture, numerical calculations, and scientific data have been adequately established.

The roadmap is a living document. Priorities may change when technical constraints, scientific findings, or testing results justify a revision.

## 2. Product Vision

ThermoForge aims to become a modular scientific engineering calculation platform with a strong foundation in thermodynamics and future specialization in metallurgical process analysis.

The long-term direction includes:

* Reliable engineering calculations.
* Transparent mathematical models.
* Traceable scientific data.
* Reproducible numerical results.
* Clear visualization of engineering relationships.
* AI-assisted scientific interpretation.
* Metallurgical thermodynamics.
* Chemical reaction equilibrium.
* Iron oxide reduction analysis.
* Solar thermochemical process modeling.

The initial release shall remain deliberately smaller than the long-term vision.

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

New calculators and scientific domains should be added without requiring unnecessary changes to unrelated modules.

## 4. Development Phases

The project shall be organized into the following phases:

1. Documentation and project preparation.
2. Development environment and application foundation.
3. Shared scientific utilities.
4. Initial calculation modules.
5. Scientific verification and testing.
6. User interface and result presentation.
7. Initial release and documentation.
8. Optional AI integration.
9. Advanced thermodynamics.
10. Metallurgical thermodynamics.
11. Iron oxide reduction analysis.
12. Solar thermochemical process modeling.

The phases describe logical dependencies. Some non-dependent tasks may proceed in parallel, but scientific verification shall remain a requirement before a calculation module is considered complete.

## 5. Phase 1: Documentation and Project Preparation

**Priority:** Critical
**Status:** In progress during the documentation stage

### Objectives

Establish a coherent definition of the product, its architecture, supported models, data requirements, testing strategy, AI boundaries, and development sequence.

### Planned Deliverables

* `01_PROJECT_FOUNDATION.md`
* `02_PRODUCT_REQUIREMENTS.md`
* `03_SYSTEM_ARCHITECTURE.md`
* `04_THERMODYNAMIC_MODELS.md`
* `05_DATA_DICTIONARY.md`
* `06_VALIDATION_AND_TESTING.md`
* `07_AI_INTEGRATION.md`
* `08_ROADMAP.md`

### Completion Criteria

1. The initial product scope is defined.
2. MVP calculation modules are identified.
3. The architecture separates user interface, calculation logic, data, and optional AI.
4. The governing equations and assumptions are documented.
5. Data structures and reference requirements are defined.
6. The testing strategy is documented.
7. AI responsibilities and limitations are documented.
8. The implementation sequence is defined.

The documentation phase shall be considered complete after the documents have been saved and reviewed for consistency.

Completing these documents does not imply that the application has already been implemented or scientifically verified.

## 6. Phase 2: Development Environment and Application Foundation

**Priority:** Critical
**Dependency:** Phase 1

### Objectives

Prepare a minimal Python development environment and create the application structure.

### Planned Technology

* Python for calculation logic.
* Streamlit for the initial web interface.
* NumPy for numerical operations where appropriate.
* SciPy for selected numerical methods when required.
* Pandas for tabular data operations when useful.
* Plotly for interactive visualization.
* pytest for automated testing.
* Git for version control.

Dependencies shall be introduced only when they provide a clear benefit.

### Planned Deliverables

* Project environment configuration.
* Dependency manifest.
* Application entry point.
* Initial application layout.
* Basic navigation or calculator selection.
* Centralized configuration.
* Initial error-handling mechanism.
* Git repository and ignore rules where appropriate.

### Completion Criteria

1. The Python environment can be activated.
2. Required dependencies can be installed reproducibly.
3. The application launches locally.
4. The initial interface renders without critical errors.
5. Project modules can be imported correctly.
6. Secrets and unnecessary generated files are excluded from version control.

No advanced scientific calculation is required to complete this phase.

## 7. Phase 3: Shared Scientific Utilities

**Priority:** Critical
**Dependency:** Phase 2

### Objectives

Implement shared functions used by multiple calculation modules.

### Planned Components

* Input validation.
* Unit conversion.
* Temperature handling.
* Consistent numerical output structures.
* Error reporting.
* Data-loading utilities.
* Shared calculation metadata.

### Implementation Priorities

1. Define internal unit conventions.
2. Implement and test supported unit conversions.
3. Establish consistent handling of absolute temperature and temperature differences.
4. Define calculation input and output structures.
5. Implement common validation functions.
6. Define explicit behavior for missing and invalid values.

### Completion Criteria

1. Unit conversion tests pass.
2. Invalid units are rejected.
3. Temperature offsets are handled correctly.
4. Shared functions have automated tests.
5. Calculation modules can reuse the utilities without duplicating core logic.

This phase establishes the common foundation for subsequent calculations.

## 8. Phase 4: Initial Calculation Modules

**Priority:** Critical
**Dependency:** Phase 3

The initial MVP shall implement six calculation modules.

### 8.1 TF-001: Unit Converter

Objectives:

* Convert supported physical quantities.
* Validate unit compatibility.
* Handle temperature offsets.
* Display converted values with explicit units.

Completion criteria:

* Supported conversions pass verification tests.
* Incompatible units produce clear errors.
* Round-trip conversions satisfy appropriate tolerances.

### 8.2 TF-002: Ideal Gas Law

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

### 8.3 TF-003: Sensible Heat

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

### 8.4 TF-004: First Law of Thermodynamics

Objectives:

* Implement the documented closed-system energy balance.
* Apply a consistent heat and work sign convention.
* Display the energy balance clearly.

Completion criteria:

* Energy balance tests pass.
* Sign conventions are explicit.
* Simplifying assumptions are documented.
* Invalid or incomplete inputs are handled appropriately.

### 8.5 TF-005: Enthalpy Change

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

### 8.6 TF-006: Gibbs Free Energy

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

## 9. Phase 5: Scientific Verification and Testing

**Priority:** Critical
**Dependency:** Calculation modules under Phase 4

### Objectives

Verify the correctness and reliability of implemented calculations.

### Planned Work

* Unit tests.
* Integration tests.
* Regression tests.
* Boundary tests.
* Invalid-input tests.
* Independent reference comparisons.
* Dimensional consistency checks.
* Conservation checks where applicable.

### Completion Criteria

1. Each implemented calculator has relevant automated tests.
2. Core equations have independently checked verification cases.
3. Numerical tolerances are documented.
4. Known defects are recorded and addressed according to severity.
5. Scientific assumptions are visible.
6. Test results can be reproduced.

A successful test suite is necessary but does not establish universal scientific validity.

## 10. Phase 6: User Interface and Result Presentation

**Priority:** High
**Dependency:** Phases 2–5

### Objectives

Provide a usable interface for selecting calculators, entering inputs, reviewing results, and understanding model assumptions.

### Planned Features

* Calculator selection.
* Structured input forms.
* Unit selection where supported.
* Input validation feedback.
* Calculation execution.
* Results with explicit units.
* Equation display.
* Assumption and limitation panels.
* Warnings for unsupported conditions.
* Error messages.
* Optional result export.

### Completion Criteria

1. Users can access implemented calculators.
2. Required inputs are clearly identified.
3. Invalid input is handled without misleading results.
4. Numerical results and units are clearly displayed.
5. Assumptions and relevant limitations are visible.
6. The interface remains usable without an AI connection.

Interface polish shall not take precedence over correctness of the scientific calculation.

## 11. Phase 7: Initial Release

**Priority:** High
**Dependency:** Phases 2–6

### Objectives

Produce a documented and reproducible initial release.

### Planned Deliverables

* Working MVP application.
* Installation instructions.
* User guide.
* Documented calculation assumptions.
* Verification test suite.
* Known limitations.
* Version information.
* Basic troubleshooting guidance.

### Completion Criteria

1. The application can be installed using documented instructions.
2. All released calculators pass their required tests.
3. Known limitations are disclosed.
4. The supported feature set matches the documentation.
5. A new user can run the application without relying on undocumented manual steps.

The initial release shall prioritize reliability and transparency over the number of available features.

## 12. Phase 8: Optional AI Integration

**Priority:** Medium
**Dependency:** Stable calculation interfaces and documented scientific behavior

### Objectives

Add natural-language assistance without compromising the deterministic calculation engine.

### Planned Features

* Interpret supported calculation requests.
* Extract candidate input values and units.
* Identify missing information.
* Recommend supported calculators.
* Explain governing equations.
* Summarize calculation results.
* Identify model limitations.

### Completion Criteria

1. AI-generated requests pass application validation.
2. Unsupported calculations are identified explicitly.
3. Missing scientific data are not fabricated.
4. Numerical outputs originate from the calculation engine.
5. AI explanations are consistent with returned results.
6. The application remains useful when the AI service is unavailable.
7. Credentials are handled securely if an external provider is used.

Advanced autonomous research and unrestricted agent behavior are outside this phase.

## 13. Phase 9: Advanced Thermodynamics

**Priority:** Medium
**Dependency:** Verified MVP foundation

### Objectives

Expand thermodynamic modeling capabilities beyond the initial calculators.

### Candidate Features

* Temperature-dependent heat capacity.
* Numerical integration of thermodynamic properties.
* Temperature-dependent enthalpy.
* Temperature-dependent entropy.
* Standard Gibbs energy functions.
* Reaction quotient calculations.
* Chemical equilibrium calculations.
* Sensitivity analysis.
* Additional material-property models.

### Completion Criteria

Each new model shall have:

1. A documented governing equation.
2. Defined input and output units.
3. Identified data requirements.
4. Explicit assumptions.
5. An applicable operating range.
6. Independent verification cases.
7. Appropriate error handling.

New models shall be prioritized according to scientific value, implementation effort, and availability of reliable data.

## 14. Phase 10: Metallurgical Thermodynamics

**Priority:** High for long-term specialization
**Dependency:** Verified thermodynamic models and appropriate material data

### Objectives

Introduce scientific functionality tailored to metallurgical systems.

### Candidate Features

* Iron oxide thermodynamic properties.
* Reaction enthalpy and Gibbs energy.
* Temperature-dependent reduction reactions.
* Oxygen chemical potential.
* Gas-solid reaction systems.
* Equilibrium relationships.
* Material phase identification.
* Mass and energy balances.
* Comparison of alternative reduction routes.

### Completion Criteria

1. Supported species and phases are documented.
2. Thermodynamic data have traceable sources.
3. Reaction equations are balanced.
4. Models use consistent reference states.
5. Results are verified against appropriate references.
6. Model limitations are disclosed.

This phase shall not assume that every metallurgical system can be represented by a simple idealized reaction.

Complex phase behavior and non-stoichiometric materials may require specialized models and datasets.

## 15. Phase 11: Iron Oxide Reduction Analysis

**Priority:** High for the intended research direction
**Dependency:** Phase 10

### Objectives

Develop a focused analysis workflow for iron oxide reduction under defined thermodynamic conditions.

### Candidate Features

* Iron oxide species selection.
* Balanced reduction reaction formulation.
* Gibbs energy calculations.
* Temperature-dependent property evaluation.
* Gas composition and pressure inputs where relevant.
* Oxygen balance.
* Iron inventory.
* Theoretical metallic iron yield.
* Comparison of selected reduction routes.

### Candidate Reduction Routes

Depending on available data and implemented models, the application may compare:

* Carbon-based reduction.
* Hydrogen-based reduction.
* Selected thermochemical reduction pathways.

These routes shall only be compared under clearly stated and appropriately normalized assumptions.

### Completion Criteria

1. Supported reactions are chemically balanced.
2. Required thermodynamic data are traceable.
3. Reaction conditions are explicitly defined.
4. Mass balance is verified.
5. Gibbs energy and equilibrium calculations are independently checked.
6. Theoretical results are distinguished from actual process performance.

The module shall not imply that a thermodynamically favorable pathway is automatically kinetically achievable or industrially practical.

## 16. Phase 12: Solar Thermochemical Process Modeling

**Priority:** High for long-term research development
**Dependency:** Verified metallurgical thermodynamics and reduction models

### Objectives

Investigate whether selected solar-driven thermochemical pathways can support iron oxide reduction under explicitly defined operating conditions.

### Candidate Features

* Solar thermal input assumptions.
* Target reaction temperatures.
* Temperature-dependent thermodynamic properties.
* Reaction enthalpy requirements.
* Sensible heating requirements.
* Theoretical oxygen removal.
* Theoretical metallic iron yield.
* Thermal energy balance.
* Heat-loss assumptions.
* Redox-cycle mass balance.
* Sensitivity analysis.
* Comparison with selected conventional reduction routes.

### Scientific Boundaries

The initial model shall distinguish among:

1. Thermodynamic feasibility.
2. Required thermal conditions.
3. Theoretical reaction conversion.
4. Heat-transfer performance.
5. Solar energy collection efficiency.
6. Thermal losses.
7. Cycle regeneration.
8. Material durability.
9. Process economics.

These aspects shall not be collapsed into a single unsupported feasibility score.

### Completion Criteria

1. The selected reaction pathway is documented.
2. All required thermodynamic data have traceable sources.
3. Mass and energy balances are defined.
4. Reaction temperature assumptions are explicit.
5. The model's thermodynamic and engineering limitations are documented.
6. Sensitivity analysis is possible for important assumptions.
7. Conclusions are limited to what the implemented model can support.

## 17. Prioritization Framework

Features shall be prioritized using four considerations:

* Scientific value.
* User value.
* Implementation effort.
* Availability and reliability of required data.

A feature with high scientific value but insufficient reliable data may require a preliminary research task before implementation.

A feature that is easy to implement shall not automatically take priority over a more valuable and scientifically necessary capability.

## 18. Release Management

ThermoForge shall use versioned releases.

A proposed versioning convention is:

* Major version: substantial architectural or compatibility changes.
* Minor version: new functionality that remains compatible with the documented interface.
* Patch version: backward-compatible corrections and small improvements.

The initial project may use `0.1.0` as a development version.

Version numbers shall not imply scientific validation beyond the verification work actually completed.

Each release should document:

* Added functionality.
* Changed equations or models.
* Updated data.
* Corrected defects.
* Verification status.
* Known limitations.
* Compatibility changes.

## 19. Risk Management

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

## 20. Roadmap Governance

The roadmap shall be reviewed when:

* A development phase is completed.
* A major requirement changes.
* A scientific model proves unsuitable.
* Required data cannot be obtained reliably.
* Testing reveals a significant architectural issue.
* A new feature materially changes project priorities.

Completed tasks shall be recorded based on demonstrated results rather than intention.

A feature shall not be marked complete solely because its documentation exists.

## 21. Definition of Project Success

The initial project shall be considered successful when ThermoForge provides a usable scientific calculation application with verified core functionality, clear model limitations, and reproducible results.

Long-term success will depend on the application's ability to expand into more advanced engineering and metallurgical models while preserving scientific traceability and numerical reliability.

The ultimate objective is not merely to create more calculators.

It is to establish a trustworthy and extensible scientific computation platform.

---

**End of Document**
