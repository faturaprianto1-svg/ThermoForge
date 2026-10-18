# ThermoForge Product Requirements

**Document ID:** TF-PRD-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Specification
**Last Updated:** October 2026

## 1. Purpose

This document defines the functional and non-functional requirements for ThermoForge version 0.1.0.

ThermoForge is a modular thermodynamic calculation platform designed to support engineering education, scientific calculations, and future metallurgical engineering applications.

This specification establishes the initial features, expected behavior, input and output requirements, validation rules, and acceptance criteria.

## 2. Product Objectives

ThermoForge aims to:

1. Provide reliable and reproducible thermodynamic calculations.
2. Make equations, assumptions, units, and calculation procedures transparent.
3. Reduce errors caused by incorrect unit conversions and invalid inputs.
4. Provide clear numerical results and scientific visualizations.
5. Establish a modular foundation for advanced thermodynamic and metallurgical calculations.
6. Support future AI-assisted workflows without compromising numerical accuracy.

## 3. Target Users

The initial target users are:

* Metallurgical engineering students.
* Chemical engineering students.
* Mechanical and materials engineering students.
* Engineering educators.
* Researchers working with thermodynamic calculations.
* Process engineers requiring preliminary engineering calculations.

The initial release is intended primarily for educational and preliminary engineering applications. It is not a certified industrial process simulator.

## 4. Product Scope

### 4.1 Included in Version 0.1.0

The initial release will include:

* Unit conversion for supported physical quantities.
* Ideal gas law calculations.
* Sensible heat calculations.
* Basic first-law energy balance calculations.
* Enthalpy change calculations using explicitly defined property models.
* Gibbs free energy calculations using explicitly defined thermodynamic models.
* Input validation and error handling.
* Display of equations and calculation assumptions.
* SI-based internal calculations.
* Clear presentation of results and units.
* Automated testing of calculation functions.
* Basic scientific visualization where appropriate.

### 4.2 Excluded from Version 0.1.0

The initial release will not claim to support:

* Universal chemical equilibrium calculations.
* Universal thermodynamic property prediction.
* Comprehensive multicomponent phase equilibrium.
* Industrial process simulation validated for commercial operation.
* Metallurgical reaction kinetics.
* Guaranteed industrial production yields.
* Safety-critical equipment design.
* Arbitrary chemical reactions without validated thermodynamic data.

These capabilities may be introduced in future versions after appropriate models, data sources, and validation procedures have been established.

## 5. Functional Requirements

### TF-001: Unit Converter

**Description**

The system shall convert supported physical quantities between compatible units.

**Initial supported quantities**

* Temperature.
* Pressure.
* Energy.
* Specific energy.
* Mass.
* Amount of substance.
* Volume.
* Time.

**Requirements**

* The user shall select the physical quantity.
* The user shall enter a numerical value.
* The user shall select the source and target units.
* The system shall display the converted value and target unit.
* Incompatible unit conversions shall be rejected.
* Temperature conversions shall correctly handle absolute and temperature-difference quantities where relevant.

**Acceptance criteria**

* Conversion results agree with independently verified reference values within an appropriate numerical tolerance.
* Incompatible conversions return a clear validation message.
* Supported conversions are covered by automated tests.

### TF-002: Ideal Gas Law

**Description**

The system shall calculate the relationship between pressure, volume, temperature, and amount of substance for an ideal gas.

**Governing equation**

PV = nRT

Where:

* P = absolute pressure.
* V = gas volume.
* n = amount of substance.
* R = universal gas constant.
* T = absolute temperature in kelvin.

**Requirements**

* The user shall provide three independent state variables and select the unknown variable.
* The system shall convert compatible input units into a consistent internal unit system.
* Temperature must be expressed as an absolute temperature.
* Absolute pressure must be used.
* The system shall display the governing equation, substituted values, result, and units.
* The system shall identify the calculation as an ideal-gas approximation.

**Acceptance criteria**

* The calculation is verified against independently calculated reference cases.
* Non-positive absolute temperature, pressure, volume, or amount of substance is rejected where physically required.
* Missing or incompatible inputs produce clear error messages.

### TF-003: Sensible Heat

**Description**

The system shall calculate the energy required to change the temperature of a material without explicitly modeling a phase transition.

**Initial governing equation**

Q = m × cp × (T2 - T1)

Where:

* Q = sensible heat transfer.
* m = material mass.
* cp = specific heat capacity.
* T1 = initial temperature.
* T2 = final temperature.

**Model assumptions**

* Specific heat capacity is assumed constant over the temperature interval.
* No phase transition occurs within the modeled interval.
* The selected specific heat capacity is applicable to the material and temperature range.
* The sign convention is positive for an increase in the material's internal sensible energy.

**Requirements**

* The user shall enter mass, initial temperature, final temperature, and specific heat capacity.
* The system shall support compatible units.
* The system shall calculate the signed energy change.
* The system shall display the equation and assumptions.
* The system shall distinguish energy change from heat transfer when the physical system requires a more detailed energy balance.

**Acceptance criteria**

* Results agree with independently verified reference calculations.
* Reversing the initial and final temperatures reverses the sign of the calculated energy change.
* Invalid mass or specific heat capacity inputs are rejected.

### TF-004: First-Law Energy Balance

**Description**

The system shall provide a basic energy balance for a clearly defined system.

**Governing principle**

Energy cannot be created or destroyed. The balance depends on the selected system boundary and the energy-transfer terms included in the model.

For a closed system, a simplified formulation is:

ΔU = Q - W

Where:

* ΔU = change in internal energy.
* Q = heat transferred into the system.
* W = work performed by the system.

**Requirements**

* The user shall select or specify the unknown energy term.
* The system shall use a clearly documented sign convention.
* The system shall display the governing equation and calculated result.
* The system shall state whether kinetic energy, potential energy, and other contributions are neglected.
* More complex open-system balances shall only be implemented when their assumptions and governing equations are explicitly defined.

**Acceptance criteria**

* The calculation follows the documented sign convention.
* Independently verified reference cases pass.
* The system does not present the simplified closed-system equation as a universal energy balance.

### TF-005: Enthalpy Change

**Description**

The system shall calculate enthalpy changes using supported thermodynamic property models.

**Initial constant-heat-capacity model**

For a single phase with constant specific heat capacity:

Δh = cp × (T2 - T1)

For a material of mass m:

ΔH = m × cp × (T2 - T1)

**Future temperature-dependent model**

When a validated temperature-dependent heat-capacity function is available:

Δh = integral of cp(T) dT from T1 to T2

**Requirements**

* The user shall select the supported calculation model.
* The system shall identify whether heat capacity is constant or temperature-dependent.
* Temperature units shall be converted consistently.
* The system shall distinguish specific enthalpy change from total enthalpy change.
* The system shall not extrapolate material properties beyond their validated ranges without an explicit warning.

**Acceptance criteria**

* Constant-property calculations match independent reference calculations.
* Temperature-dependent calculations are tested against verified numerical integration results.
* The selected model and applicable assumptions are displayed.

### TF-006: Gibbs Free Energy

**Description**

The system shall calculate Gibbs free energy changes using explicitly defined thermodynamic relationships.

**Initial supported model**

For a specified reaction at a defined temperature, when the required standard-state data are available:

ΔG° = ΔH° - TΔS°

Where:

* ΔG° = standard Gibbs free energy change.
* ΔH° = standard enthalpy change.
* T = absolute temperature in kelvin.
* ΔS° = standard entropy change.

**Reaction Gibbs energy**

For a supported reaction under specified conditions:

ΔG = ΔG° + RT ln Q

Where:

* ΔG = Gibbs free energy change under the specified conditions.
* R = universal gas constant.
* T = absolute temperature.
* Q = dimensionless reaction quotient.

**Requirements**

* The user shall specify the calculation model.
* Temperature must be expressed as an absolute temperature.
* All input quantities shall use compatible energy and molar units.
* The system shall distinguish standard Gibbs free energy from Gibbs free energy under non-standard conditions.
* The system shall only calculate reaction Gibbs energy when the required reaction data and reaction quotient are available.
* The reaction quotient shall be dimensionless and consistent with the selected thermodynamic standard states.
* The system shall disclose assumptions, data sources, and limitations.
* The system shall not assume that standard enthalpy and entropy remain constant over a broad temperature range without stating this approximation.

**Acceptance criteria**

* Results agree with independently verified calculations.
* Invalid temperatures and inconsistent units are rejected.
* Missing reaction data are reported rather than replaced with invented values.
* The displayed result identifies whether it represents standard-state or non-standard-state conditions.

## 6. User Interface Requirements

The initial interface shall prioritize clarity, usability, and scientific transparency.

The application shall include:

* A home page introducing ThermoForge.
* A navigation area for available calculators.
* Clearly labeled input fields.
* Unit selectors where applicable.
* A calculation or submission action.
* A dedicated results section.
* An equation and assumptions section.
* Input validation messages.
* A section for data sources where applicable.

The interface shall not display unsupported features as operational.

## 7. Calculation Engine Requirements

The calculation engine shall be separated from the user interface.

Requirements:

1. Numerical calculations shall be implemented in reusable Python functions.
2. Calculation functions shall not depend on Streamlit interface components.
3. Inputs shall be validated before calculation.
4. Units shall be normalized to a consistent internal representation.
5. Unsupported conditions shall produce explicit errors or warnings.
6. Calculation outputs shall be deterministic for identical inputs and model versions.
7. Intermediate values shall be available when needed for verification.
8. Numerical tolerances shall be defined according to the calculation being tested.

## 8. Thermodynamic Data Requirements

Thermodynamic data shall be handled separately from calculation logic wherever practical.

Each property or reaction dataset should include:

* Species or material identifier.
* Property name.
* Numerical value or model coefficients.
* Units.
* Reference temperature or applicable temperature range.
* Phase or material state where relevant.
* Standard-state definition where applicable.
* Data source and bibliographic reference.
* Data version or retrieval date where appropriate.
* Known limitations.

The system shall distinguish verified reference data from illustrative or user-provided values.

Missing data shall never be silently replaced with fabricated values.

## 9. Validation and Error Handling

The system shall validate:

* Missing inputs.
* Non-numeric inputs.
* Invalid physical quantities.
* Incompatible units.
* Invalid temperature ranges.
* Unsupported calculation models.
* Missing thermodynamic data.
* Numerical failures.
* Values outside the documented applicability range.

Errors shall be explained in language that helps the user correct the input.

The system shall not silently produce a result when the underlying model is invalid or the required data are unavailable.

## 10. Non-Functional Requirements

### NFR-001: Scientific Accuracy

Every implemented calculation shall have a documented governing equation and at least one independently verified reference case.

### NFR-002: Reproducibility

The same inputs, model version, and dataset version shall produce consistent results within the defined numerical tolerance.

### NFR-003: Modularity

The application shall separate user interface, calculation logic, data management, and validation.

### NFR-004: Maintainability

Functions and modules shall use clear names, appropriate documentation, and consistent coding conventions.

### NFR-005: Usability

Users shall be able to identify required inputs, understand results, and review assumptions without inspecting the source code.

### NFR-006: Extensibility

The architecture shall allow future thermodynamic and metallurgical modules to be added without unnecessarily rewriting existing calculation functions.

### NFR-007: Transparency

The system shall disclose equations, units, assumptions, data sources, and applicable limitations.

### NFR-008: Testing

Automated tests shall cover normal cases, boundary conditions, invalid inputs, and regression cases.

## 11. Testing Strategy

Testing shall be performed at several levels.

**Unit testing**

Tests individual conversion and calculation functions.

**Integration testing**

Tests the interaction between input handling, unit conversion, calculation logic, and result presentation.

**Regression testing**

Ensures that changes do not unintentionally alter previously verified results.

**Scientific verification**

Compares results with independently calculated values, authoritative references, or validated software where appropriate.

Test cases shall include:

* Typical valid inputs.
* Boundary conditions.
* Invalid physical quantities.
* Unit conversion cases.
* Sign-convention cases.
* Missing-data cases.
* Temperature-dependent property cases when implemented.

## 12. Acceptance Criteria for Version 0.1.0

The initial release shall be considered ready for preliminary use when:

1. All six specified calculator modules are implemented or their status is explicitly identified as incomplete.
2. Each implemented module has documented equations and assumptions.
3. Unit conversion and input validation are operational.
4. Every implemented calculation has independently verified reference cases.
5. Automated tests pass.
6. Unsupported inputs and missing data are handled transparently.
7. Results include units and relevant calculation details.
8. The application can be installed and run using documented instructions.
9. The source code is organized into maintainable modules.
10. No feature is represented as scientifically validated beyond the evidence available.

## 13. Future Development Priorities

After the initial release, development may proceed toward:

1. Temperature-dependent thermodynamic properties.
2. Standard reaction enthalpy, entropy, and Gibbs energy calculations.
3. Chemical reaction balancing and stoichiometric calculations.
4. Reaction quotient and equilibrium constant calculations.
5. Chemical equilibrium solvers for explicitly supported systems.
6. Thermodynamic databases with traceable references.
7. Iron oxide reduction thermodynamics.
8. Oxygen partial pressure and oxygen chemical potential calculations.
9. Temperature–log oxygen partial pressure diagrams.
10. Metallurgical process mass and energy balances.
11. Solar thermochemical reduction feasibility analysis.
12. AI-assisted natural-language input and result interpretation.

Each advanced capability shall be introduced only after its mathematical model, data requirements, numerical method, and validation strategy have been defined.

## 14. Change Management

Changes to this specification shall be documented when they affect:

* Calculation equations.
* Scientific assumptions.
* Input or output definitions.
* Supported units.
* Thermodynamic data requirements.
* Validation procedures.
* User-facing capabilities.
* Acceptance criteria.

Major changes shall be reviewed before implementation to preserve scientific consistency and architectural integrity.

---

**End of Document**
