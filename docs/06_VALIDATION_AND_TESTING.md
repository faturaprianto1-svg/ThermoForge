# ThermoForge Validation and Testing Strategy

**Document ID:** TF-TEST-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Testing Specification
**Last Updated:** October 2026

## 1. Purpose

This document defines the testing, numerical verification, scientific validation, and quality assurance strategy for ThermoForge.

The objective is to ensure that implemented calculations are mathematically correct, dimensionally consistent, numerically reliable, and scientifically appropriate for their intended applications.

ThermoForge shall distinguish between software testing and scientific validation.

A calculation may execute successfully without producing a scientifically valid result. Therefore, successful execution alone shall not be considered sufficient evidence of correctness.

## 2. Quality Objectives

ThermoForge shall pursue the following quality objectives:

1. Mathematical correctness.
2. Dimensional consistency.
3. Numerical stability.
4. Appropriate handling of invalid inputs.
5. Explicit model assumptions.
6. Traceable thermodynamic data.
7. Reproducible calculation results.
8. Transparent reporting of uncertainty and limitations.
9. Verification against independent reference results where available.
10. Prevention of silent errors during data processing and calculation.

These objectives shall apply to both the initial MVP and future metallurgical modules.

## 3. Testing and Verification Levels

ThermoForge shall use multiple levels of testing.

### 3.1 Unit Testing

Unit tests shall verify individual functions independently.

Examples include:

* Temperature conversion.
* Pressure conversion.
* Ideal gas calculations.
* Sensible heat calculations.
* Enthalpy calculations.
* Gibbs free energy calculations.
* Stoichiometric balance checks.

Each test shall use defined inputs and expected behavior.

### 3.2 Integration Testing

Integration tests shall verify that different application components work together correctly.

Examples include:

* Input validation followed by calculation.
* Unit conversion followed by thermodynamic evaluation.
* Data loading followed by property retrieval.
* Reaction parsing followed by stoichiometric validation.
* Calculation execution followed by result formatting.

### 3.3 Scientific Verification

Scientific verification shall determine whether an implemented mathematical model correctly represents its documented equations and assumptions.

Methods may include:

* Independent hand calculations.
* Comparison with published worked examples.
* Comparison with trusted reference datasets.
* Analytical solutions for simplified cases.
* Conservation-law checks.
* Limiting-case analysis.

### 3.4 Scientific Validation

Scientific validation shall assess whether a model is suitable for representing the intended physical or chemical system.

For example, the ideal gas law may be implemented correctly but may not adequately describe a gas under conditions where non-ideal behavior is significant.

Similarly, a constant heat-capacity model may be mathematically correct but unsuitable over a temperature interval where heat capacity changes substantially.

Scientific validation shall therefore consider the intended material, phase, temperature, pressure, composition, and process conditions.

### 3.5 User Interface Testing

User interface tests shall verify that:

* Required inputs are visible.
* Units are clearly labeled.
* Invalid inputs produce understandable errors.
* Results are displayed with appropriate units.
* Model limitations are communicated.
* Calculation failures do not appear as valid numerical results.

## 4. Test Categories

### 4.1 Positive Tests

Positive tests use valid inputs and verify that the application returns the expected results.

Example:

Calculate the final temperature of a fixed mass of material using a valid sensible heat model.

### 4.2 Negative Tests

Negative tests use invalid or unsupported inputs.

Examples:

* Missing required values.
* Non-numeric input.
* Negative absolute temperature.
* Zero denominator.
* Unknown species identifier.
* Unrecognized unit.
* Invalid reaction coefficients.
* Temperature outside a model's applicable range.

The application shall reject invalid inputs or handle them through an explicitly documented policy.

It shall not silently substitute arbitrary values.

### 4.3 Boundary Tests

Boundary tests evaluate behavior at or near important limits.

Examples:

* Temperature at the lower model limit.
* Temperature at the upper model limit.
* Pressure approaching zero.
* Zero reaction extent.
* Zero mass.
* Very small and very large numerical values.

Boundary behavior shall be consistent with the governing equations and documented model restrictions.

### 4.4 Regression Tests

Regression tests shall ensure that previously verified behavior remains correct after code changes.

Every discovered calculation defect should, where practical, lead to a reproducible regression test.

Changes to equations, constants, property datasets, or numerical methods shall trigger appropriate regression tests.

### 4.5 Property-Based Tests

Where useful, property-based tests shall verify general mathematical relationships rather than isolated examples.

Potential properties include:

* Converting a supported unit to another unit and back should recover the original value within an appropriate tolerance.
* Increasing sensible heat input should increase temperature under a suitable positive constant-heat-capacity model.
* Reversing a reaction direction should reverse the sign of the corresponding reaction Gibbs energy when all other conventions remain consistent.
* A balanced chemical reaction should conserve the quantity of each chemical element.
* Equivalent inputs expressed in different supported units should produce equivalent physical results.

Property-based tests shall respect model assumptions and applicable domains.

## 5. Numerical Tolerances

Floating-point calculations may produce small differences because of numerical precision and the order of operations.

Tests shall therefore use appropriate numerical tolerances rather than requiring exact equality for every floating-point result.

Two common measures are absolute tolerance and relative tolerance.

Absolute tolerance is useful when the expected value is near zero.

Relative tolerance is useful when the magnitude of the expected value varies substantially.

A comparison may use the following form:

$$
|x_{\mathrm{computed}}-x_{\mathrm{reference}}|
\leq
\mathrm{atol}+\mathrm{rtol}|x_{\mathrm{reference}}|
$$

Where:

* \(x_{\mathrm{computed}}\) is the calculated result.
* \(x_{\mathrm{reference}}\) is the reference result.
* \(\mathrm{atol}\) is the absolute tolerance.
* \(\mathrm{rtol}\) is the relative tolerance.

Tolerance values shall be selected according to the numerical method, model, units, and expected accuracy.

They shall not be increased merely to make an incorrect calculation pass.

## 6. Dimensional Consistency

All calculation modules shall follow dimensional consistency.

The application shall distinguish quantities that may share numerical representations but have different physical dimensions.

Examples include:

* Energy and power.
* Mass and molar mass.
* Temperature and temperature difference.
* Pressure and dimensionless activity.
* Molar quantities and mass-specific quantities.

### 6.1 Unit Conversion Tests

Unit conversion tests shall verify:

* Conversion factors.
* Dimensional compatibility.
* Round-trip conversion.
* Correct handling of offset units.
* Rejection of incompatible units.

Temperature conversion requires particular attention because Celsius and Fahrenheit have offsets relative to absolute temperature scales.

Temperature differences shall not be treated as absolute temperatures.

### 6.2 Internal Unit Conventions

ThermoForge shall adopt consistent internal units for each calculation module.

Initial preferred SI conventions include:

| Quantity                    | Preferred Unit |
| --------------------------- | -------------- |
| Temperature                 | K              |
| Pressure                    | Pa             |
| Mass                        | kg             |
| Amount of substance         | mol            |
| Energy                      | J              |
| Power                       | W              |
| Time                        | s              |
| Length                      | m              |
| Molar energy                | J/mol          |
| Specific energy             | J/kg           |
| Molar heat capacity         | J/(mol·K)      |
| Mass-specific heat capacity | J/(kg·K)       |

Alternative units may be accepted at the user interface when conversion is explicitly supported.

## 7. MVP Calculation Verification

The following tests define the initial verification requirements.

### 7.1 TF-001: Unit Converter

The unit converter shall be tested for:

* Correct conversion factors.
* Supported and unsupported unit combinations.
* Round-trip consistency.
* Temperature offsets.
* Dimensional incompatibility.
* Precision and rounding behavior.

Acceptance criteria:

1. Supported conversions agree with independently established conversion factors within an appropriate tolerance.
2. Unsupported conversions produce clear errors.
3. Offset units are handled correctly.
4. Display rounding does not alter the underlying calculation value.

### 7.2 TF-002: Ideal Gas Law

The ideal gas law is:

$$
PV=nRT
$$

Where:

* \(P\) is absolute pressure.
* \(V\) is volume.
* \(n\) is amount of substance.
* \(R\) is the universal gas constant.
* \(T\) is absolute temperature.

The module shall be tested for:

* Correct calculation of each supported unknown.
* Dimensional consistency.
* Positive absolute temperature.
* Appropriate handling of zero or invalid denominators.
* Unit conversion.
* Agreement with independent calculations.

Acceptance criteria:

1. Calculations satisfy the ideal gas equation within the selected numerical tolerance.
2. Temperature is represented as an absolute temperature.
3. Pressure is interpreted as absolute pressure unless a clearly documented conversion is applied.
4. Model limitations are communicated.
5. Inputs outside the supported domain are rejected.

The ideal gas equation shall not be presented as universally accurate for every pressure, temperature, or gas composition.

### 7.3 TF-003: Sensible Heat

For a constant mass-specific heat capacity:

$$
Q=mc_p(T_2-T_1)
$$

Where:

* \(Q\) is sensible heat transfer.
* \(m\) is mass.
* \(c_p\) is mass-specific heat capacity.
* \(T_1\) is initial temperature.
* \(T_2\) is final temperature.

The module shall be tested for:

* Heating and cooling.
* Positive and negative heat quantities under the declared sign convention.
* Mass and heat-capacity units.
* Temperature differences.
* Zero temperature change.
* Constant versus temperature-dependent heat-capacity models.

Acceptance criteria:

1. The result agrees with the governing equation.
2. The sign convention is explicit.
3. A zero temperature difference produces zero sensible heat under the stated assumptions.
4. Constant heat capacity is used only as an explicit model assumption.
5. Temperature-dependent heat capacity is integrated when that model is selected.

For a temperature-dependent heat capacity:

$$
Q=m\int_{T_1}^{T_2}c_p(T)\,dT
$$

The implementation shall use an appropriate analytical or numerical integration method.

### 7.4 TF-004: First Law of Thermodynamics

The initial first-law calculator shall define its system boundary and sign convention.

For a closed system, neglecting kinetic and potential energy changes:

$$
\Delta U=Q-W
$$

Where:

* \(\Delta U\) is the change in internal energy.
* \(Q\) is heat transferred into the system.
* \(W\) is work performed by the system.

The module shall be tested for:

* Positive heat input.
* Heat removal.
* Work performed by the system.
* Work performed on the system.
* Zero heat transfer.
* Zero work.
* Energy conservation.

Acceptance criteria:

1. The selected sign convention is applied consistently.
2. The energy balance closes within numerical tolerance.
3. Inputs and outputs use compatible energy units.
4. The calculation states the assumptions under which kinetic energy, potential energy, and other energy terms are neglected.

The simplified equation shall not be used when omitted energy terms are significant.

### 7.5 TF-005: Enthalpy Change

For a reaction:

$$
\Delta H_{\mathrm{rxn}}
=
\sum_i \nu_i H_i
$$

Here, products have positive stoichiometric coefficients and reactants have negative stoichiometric coefficients.

When standard molar enthalpies of formation are used:

$$
\Delta H^\circ_{\mathrm{rxn}}
=
\sum_i \nu_i \Delta H^\circ_{f,i}
$$

The reference temperature, phases, and standard-state conventions shall be consistent.

The module shall be tested for:

* Stoichiometric signs.
* Reaction balancing.
* Molar units.
* Reference temperature.
* Phase consistency.
* Missing properties.
* Reversed reaction direction.
* Independent reference examples.

Acceptance criteria:

1. Products and reactants contribute with the correct signs.
2. Unbalanced reactions are rejected for calculations that require balanced stoichiometry.
3. Missing required data produce explicit errors.
4. The output identifies the basis of calculation, such as per mole of reaction as written.
5. The output distinguishes standard reaction enthalpy from enthalpy under other conditions.

### 7.6 TF-006: Gibbs Free Energy

For a reaction under a defined standard-state convention:

$$
\Delta G=\Delta H-T\Delta S
$$

This form requires enthalpy, entropy, and temperature to refer to compatible states and conventions.

For a reaction at non-standard conditions:

$$
\Delta_r G=\Delta_r G^\circ+RT\ln Q_r
$$

Where:

* \(\Delta_r G\) is the reaction Gibbs energy.
* \(\Delta_r G^\circ\) is the standard reaction Gibbs energy at the same temperature.
* \(R\) is the universal gas constant.
* \(T\) is absolute temperature.
* \(Q_r\) is the dimensionless reaction quotient.

The reaction quotient shall be constructed using activities consistent with the selected standard-state convention.

For an ideal gas, activity may be represented using the gas partial pressure divided by the standard pressure.

The module shall be tested for:

* Temperature dependence.
* Consistent enthalpy and entropy units.
* Standard-state consistency.
* Reaction direction.
* Reaction quotient construction.
* Logarithm domain.
* Equilibrium behavior.
* Missing thermodynamic properties.

Acceptance criteria:

1. All terms use compatible units.
2. Temperature is absolute.
3. The reaction quotient is dimensionless.
4. Invalid activities or logarithm arguments are rejected.
5. The output distinguishes standard reaction Gibbs energy from reaction Gibbs energy at specified conditions.
6. Thermodynamic favorability is not confused with reaction rate or kinetic feasibility.

A negative reaction Gibbs energy indicates a thermodynamic driving force in the defined forward direction under the stated conditions. It does not, by itself, establish that the reaction proceeds rapidly or through a practical industrial process.

## 8. Chemical and Stoichiometric Verification

Future reaction modules shall verify elemental conservation.

For each chemical element, the total stoichiometric amount on the reactant side shall equal the total amount on the product side for a balanced reaction.

The verification procedure shall:

1. Parse or receive the species composition.
2. Read the stoichiometric coefficients.
3. Calculate the elemental inventory on each side.
4. Compare the inventories.
5. Report any imbalance.

Charged reactions shall also be checked for charge conservation when relevant.

The application shall distinguish chemical balancing from thermodynamic evaluation.

A balanced reaction may still be thermodynamically unfavorable, kinetically slow, or operationally impractical.

## 9. Data and Model Verification

Thermodynamic data and property models shall be reviewed independently of the software implementation.

The verification process shall consider:

* Source reliability.
* Property definitions.
* Units.
* Reference states.
* Material phase.
* Temperature range.
* Pressure range where applicable.
* Composition dependence.
* Uncertainty and significant figures.
* Consistency with other reference data.

### 9.1 Independent Reference Comparison

When a reliable reference result exists, the implementation shall be compared against it.

The comparison record should include:

* Reference identity.
* Reference conditions.
* Input values.
* Model assumptions.
* Reference result.
* Calculated result.
* Difference.
* Applied tolerance.
* Review status.

The reference result shall be independent enough to provide meaningful verification.

Comparing a function against the same code or equation used to generate its expected result is not sufficient as the sole verification method.

### 9.2 Conservation Checks

Where applicable, calculations shall verify conservation of:

* Mass.
* Chemical elements.
* Energy.
* Electrical charge.

Conservation checks shall be performed using the appropriate system boundary and model assumptions.

## 10. Metallurgical Model Verification

Future metallurgical modules require additional verification because thermodynamic calculations may depend on phase stability, chemical potentials, reaction stoichiometry, and temperature-dependent material properties.

### 10.1 Iron Oxide Reduction

Future iron oxide reduction calculations shall verify:

* Balanced reaction equations.
* Correct phase assignments.
* Consistent reference states.
* Temperature-dependent thermodynamic properties.
* Correct reaction direction.
* Appropriate pressure or activity terms.
* Mass balance.
* Iron inventory.
* Oxygen inventory.
* Comparison with independent thermodynamic references.

A positive or negative Gibbs energy result shall be interpreted only for the specified reaction and conditions.

### 10.2 Oxygen Potential

Future oxygen-potential calculations shall verify:

* The definition of oxygen potential used.
* The relationship between oxygen chemical potential and oxygen activity or partial pressure.
* Temperature units.
* Standard pressure conventions.
* Applicable phase equilibria.
* Numerical domain restrictions.

When oxygen potential is represented through a logarithm of oxygen partial pressure, the pressure ratio must be dimensionless.

### 10.3 Solar Thermochemical Reduction

Future solar thermochemical calculations shall separate thermodynamic feasibility from process performance.

Verification may include:

* Reaction stoichiometry.
* Oxidation-state consistency.
* Oxygen balance.
* Metal balance.
* Reaction enthalpy.
* Gibbs energy.
* Required reaction temperature.
* Heat input.
* Sensible heating requirements.
* Heat losses.
* Thermal storage assumptions.
* Cycle conversion and regeneration.
* Iron yield and mass balance.

A thermodynamically favorable reaction shall not automatically be classified as technically feasible or economically competitive.

Process-level claims require additional assumptions, performance models, and evidence.

## 11. Error Handling

Errors shall be explicit, informative, and actionable.

The application shall distinguish among:

1. Invalid user input.
2. Unsupported units.
3. Missing thermodynamic data.
4. Invalid chemical reactions.
5. Unsupported model conditions.
6. Numerical convergence failure.
7. Internal software defects.

Error messages should explain what failed and, where practical, how to correct the input.

The application shall not convert a failed calculation into a zero value or a plausible-looking result.

## 12. Uncertainty and Significant Figures

ThermoForge shall avoid implying greater precision than the data and models justify.

Where uncertainty information is available, the application should preserve and report it appropriately.

When uncertainty propagation is not implemented, the application shall avoid claiming a fully quantified uncertainty interval.

Displayed numerical precision shall be separated from the precision of the internal calculation.

Rounding shall occur for presentation rather than prematurely during intermediate calculations.

The number of displayed digits shall be selected according to the model, input data, and intended use.

## 13. Reproducibility

A calculation record should retain sufficient information to reproduce the result.

Where appropriate, the record shall include:

* Calculator identifier.
* Calculation timestamp.
* Input values.
* Input units.
* Converted internal values.
* Model identifier.
* Model version.
* Data source identifiers.
* Dataset version.
* Calculation result.
* Output units.
* Assumptions.
* Warnings.
* Validation status.

Sensitive user data shall not be collected unless required for a clearly defined feature.

## 14. Testing Tools and Implementation

The initial testing framework shall use pytest.

Numerical comparisons may use NumPy testing utilities or equivalent assertion methods.

Tests should be organized by functional module.

A proposed test directory is:

tests/

* test_units.py
* test_ideal_gas.py
* test_sensible_heat.py
* test_first_law.py
* test_enthalpy.py
* test_gibbs.py
* test_reaction_balance.py
* test_data_integrity.py

This is a target structure for a future implementation, not a requirement to create these files during the documentation stage.

Tests shall be runnable independently and should not require manual interaction with the user interface unless explicitly designed as interface tests.

## 15. Continuous Quality Checks

As development progresses, the project should introduce automated checks for:

* Test execution.
* Code formatting.
* Static analysis.
* Type consistency where applicable.
* Dependency compatibility.
* Data schema integrity.
* Regression detection.

A code change that modifies scientific calculations shall trigger the relevant tests.

Changes to thermodynamic data shall trigger tests that depend on the affected records.

## 16. Acceptance Criteria for Release

A release candidate shall satisfy the following minimum requirements:

1. All implemented MVP calculation modules have defined unit tests.
2. Core calculations have independent verification cases.
3. Unit conversion tests pass.
4. Invalid inputs are handled explicitly.
5. Model applicability restrictions are enforced or clearly communicated.
6. Required data references are traceable.
7. Numerical tolerances are documented.
8. Regression tests cover previously discovered calculation defects.
9. No known critical calculation defect remains unresolved.
10. Release notes identify important model limitations and changes.

A passing test suite does not prove that a model is universally valid. Release decisions shall also consider the scientific limitations of the implemented models.

## 17. Future Improvements

Future verification capabilities may include:

* Automated property-based testing.
* Uncertainty propagation.
* Sensitivity analysis.
* Independent thermodynamic database comparisons.
* Phase-equilibrium verification.
* Reaction equilibrium verification.
* Mass and energy balance closure reports.
* Model-specific validation datasets.
* Automated scientific regression reports.

These capabilities shall be introduced as the corresponding scientific models are implemented.

---

**End of Document**
