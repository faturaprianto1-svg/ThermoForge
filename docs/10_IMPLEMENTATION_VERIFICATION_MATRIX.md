# ThermoForge Implementation and Verification Matrix

**Document ID:** TF-IVM-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Implementation and Verification Audit
**Last Updated:** November 17, 2026

## 1. Purpose and Scope

This document records the actual implementation and verification status of ThermoForge engineering calculation modules.

It complements `docs/06_VALIDATION_AND_TESTING.md`.

The validation strategy defines the required testing and verification methodology. This document records the observed implementation status, available test evidence, outstanding requirements, and verification priorities.

The matrix distinguishes software implementation from functional testing, numerical verification, scientific validation, and documentation completeness.

A passing software test suite shall not automatically be interpreted as proof of scientific validity.

## 2. Status Definitions

### 2.1 Implementation Status

| Status | Definition |
|---|---|
| Implemented | The calculation module is present and provides its intended core functionality. |
| Partially Implemented | Some required functionality exists, but the complete specification has not been implemented. |
| Planned | Implementation has not started. |
| In Progress | Implementation work is actively underway. |

### 2.2 Verification Status

| Status | Definition |
|---|---|
| Not Started | No relevant verification evidence is currently available. |
| Partially Verified | Some verification criteria have been tested, but the complete requirements have not been satisfied. |
| Functionally Verified | Relevant software behavior has been tested, but independent numerical verification or scientific validation may remain incomplete. |
| Numerically Verified | Results have been compared against sufficiently independent reference cases within documented tolerances. |
| Scientifically Validated | The model's suitability has been evaluated for its intended physical or chemical application using appropriate evidence. |

These statuses describe different levels of evidence. They shall not be treated as interchangeable.

## 3. Phase 2 Implementation Matrix

Phase 2 covers the Deterministic Calculation Engine.

Its objective is to provide reusable, deterministic engineering calculations independent of the user interface and optional AI functionality.

### 3.1 Summary Matrix

| ID | Calculation Module | Implementation | Functional Testing | Numerical Verification | Scientific Validation | Overall Assessment |
|---|---|---|---|---|---|---|
| TF-001 | Unit Converter | Implemented | Tested | Partially Verified | Not Assessed | Partially Verified |
| TF-002 | Ideal Gas Law | Implemented | Tested | Partially Verified | Not Assessed | Partially Verified |
| TF-003 | Sensible Heat | Implemented | Tested | Partially Verified | Not Assessed | Partially Verified |
| TF-004 | First Law | Planned | Not Started | Not Started | Not Assessed | Not Started |
| TF-005 | Enthalpy Change | Planned | Not Started | Not Started | Not Assessed | Not Started |
| TF-006 | Gibbs Free Energy | Planned | Not Started | Not Started | Not Assessed | Not Started |

Scientific validation is not claimed for the currently implemented modules. Their mathematical assumptions and applicability limitations must be considered separately from software correctness.

### 3.2 TF-001: Unit Converter

**Implementation Status:** Implemented  
**Verification Status:** Partially Verified

Implemented capabilities:

- Unit representation using a dedicated `Unit` data structure.
- Conversion between compatible units.
- Dimensional compatibility checking.
- Support for absolute temperature conversions with affine offsets.
- Separate temperature-difference conversion without affine offsets.
- Rejection of unknown units and invalid numerical inputs.
- Numerical overflow protection.

Currently supported dimensions:

- Length.
- Mass.
- Time.
- Pressure.
- Energy.
- Power.
- Absolute temperature.
- Temperature differences.

Available test evidence:

- 36 functional regression tests in `test/test_units.py`.
- 17 numerical reference cases in `test/test_units_reference.py`.
- 4 explicit absolute-temperature round-trip cases.
- 102 exhaustive round-trip cases across registered units.
- 9 exhaustive temperature-difference round-trip cases.
- Temperature offset conversion.
- Dimensional incompatibility and unsupported-unit rejection.
- Invalid numerical input and overflow handling.
- Full project regression suite: 338 tests passed.

Numerical reference cases use established SI conversion factors
and temperature-scale relationships.

External reference documentation and source traceability for
the 17 listed numerical reference cases are recorded in
`docs/11_UNIT_REFERENCE_TRACEABILITY.md`.

The source-level review is complete for those listed cases.
This evidence does not establish complete independent reference
coverage of every registered conversion pair.

Outstanding requirements:

- Extend round-trip coverage whenever new units or dimensions are introduced.
- Broader independent conversion-factor verification for
  registered units not yet covered by external reference cases.
- More precise source-location references for general SI prefix entries.
- Additional physical dimensions required by future engineering calculations.

### 3.3 TF-002: Ideal Gas Law

**Implementation Status:** Implemented  
**Verification Status:** Partially Verified

Implemented capabilities:

- Pressure calculation.
- Volume calculation.
- Temperature calculation.
- Amount-of-substance calculation.
- Positive finite input validation and numeric normalization.
- Explicit handling of invalid inputs and non-finite results.
- Direct numerical evaluation as the primary calculation path.
- Log-domain fallback when direct evaluation produces overflow,
  underflow to zero, or a non-finite result.
- Final result validation to ensure finite, positive outputs.

Governing equation:

\[
PV=nRT
\]

The implementation uses:

\[
R=8.31446261815324\ \mathrm{J/(mol\cdot K)}
\]

Model assumptions:

- Ideal gas behavior.
- Absolute temperature.
- Consistent SI input quantities.
- No real-gas compressibility or fugacity correction.

Available test evidence:

- 23 functional regression tests in `test/test_ideal_gas.py`.
- 5 numerical reference calculation cases in
  `test/test_ideal_gas_reference.py`.
- 16 inverse-equation consistency cases across the four
  calculation functions.
- 4 extreme finite-input regression cases exercising
  log-domain fallback.
- Invalid, zero, negative, non-finite, and oversized integer
  input handling.
- Numerical overflow and underflow handling.
- Full project regression suite: 363 tests passed.

The numerical reference cases and inverse-consistency tests
provide computational evidence. They do not independently
establish scientific validity or complete external reference
traceability.

Outstanding requirements:

- Broader independently sourced numerical reference cases.
- Systematic dimensional consistency verification.
- Quantitative applicability and validity-range assessment
  for non-ideal gas conditions.
- Additional numerical robustness tests as the supported
  input domain evolves.

### 3.4 TF-003: Sensible Heat

**Implementation Status:** Implemented  
**Verification Status:** Partially Verified

Implemented equation:

\[
Q=mc_p(T_2-T_1)
\]

Implemented capabilities:

- Constant mass-specific heat capacity.
- Heating and cooling calculations.
- Positive and negative heat results according to the implemented equation.
- Validation of physical inputs.
- Handling of zero temperature difference.
- Non-finite result protection.

Model assumptions:

- Constant heat capacity.
- Single-phase material.
- No phase transformation.
- No temperature-dependent heat capacity integration.

Available test evidence:

- Heating calculation.
- Cooling calculation.
- Zero temperature difference.
- Invalid and non-finite input handling.
- Overflow handling.

Outstanding requirements:

- Independent numerical reference cases.
- Explicit sign-convention documentation.
- Verification of equivalent results under supported unit conversions.
- Temperature-dependent heat capacity integration.
- Clear distinction between sensible heat and general enthalpy change.

### 3.5 TF-004: First Law of Thermodynamics

**Implementation Status:** Planned  
**Verification Status:** Not Started

Required initial model:

\[
\Delta U=Q-W
\]

The initial implementation shall define:

- System boundary.
- Heat-transfer sign convention.
- Work sign convention.
- Energy units.
- Neglected kinetic and potential energy terms.
- Applicable assumptions.

Required verification:

- Heat input.
- Heat removal.
- Work performed by the system.
- Work performed on the system.
- Zero heat and work cases.
- Energy balance closure.

### 3.6 TF-005: Enthalpy Change

**Implementation Status:** Planned  
**Verification Status:** Not Started

The intended scope extends beyond constant-heat-capacity sensible heat.

Required capabilities include:

- Stoichiometric reaction enthalpy.
- Standard enthalpy of formation.
- Consistent reference states.
- Phase-specific thermodynamic properties.
- Reaction direction and coefficient conventions.
- Explicit handling of missing thermodynamic data.

Required verification:

- Balanced reaction requirements.
- Stoichiometric sign conventions.
- Phase consistency.
- Reference temperature consistency.
- Independent reaction enthalpy examples.
- Reversed reaction direction.

### 3.7 TF-006: Gibbs Free Energy

**Implementation Status:** Planned  
**Verification Status:** Not Started

Required thermodynamic relationships include:

\[
\Delta G=\Delta H-T\Delta S
\]

and:

\[
\Delta_r G=\Delta_r G^\circ+RT\ln Q_r
\]

Required capabilities include:

- Standard reaction Gibbs energy.
- Reaction quotient.
- Dimensionless activities.
- Temperature consistency.
- Standard-state conventions.
- Equilibrium-related calculations.

Required verification:

- Unit consistency.
- Reaction direction.
- Dimensionless reaction quotient.
- Logarithm domain.
- Equilibrium behavior.
- Independent thermodynamic reference cases.

Thermodynamic favorability shall not be interpreted as reaction rate or kinetic feasibility.

## 4. Verification Evidence

### 4.1 Automated Test Suite

The latest recorded full test execution completed with:

**338 passed in 0.40 seconds.**

This execution includes the expanded Unit Converter reference and
round-trip regression tests.

The test suite includes calculation, simulation, equipment, and export tests.

This result demonstrates successful execution of the recorded automated tests. It does not independently establish scientific validity for every engineering model.

### 4.2 Calculation-Specific Test Files

| Module | Test File |
|---|---|
| Unit Converter | `test/test_units.py` |
| Ideal Gas Law | `test/test_ideal_gas.py` |
| Sensible Heat | `test/test_sensible_heat.py` |

Recorded test coverage:

- Unit Converter functional tests: 36 tests in `test/test_units.py`.
- Unit Converter reference and round-trip tests: 132 tests in
  `test/test_units_reference.py`.
- Ideal Gas Law: 23 tests.
- Sensible Heat: 18 tests.

The Unit Converter reference tests are reported separately from its
functional tests. The full project regression suite contains 338 tests.

### 4.3 Evidence Limitations

Existing tests provide functional checks and selected numerical reference comparisons.

However, the current evidence does not establish:

- Complete independent verification of all supported calculations.
- Scientific validation across all intended engineering conditions.
- Experimental validation against physical equipment.
- Complete uncertainty quantification.
- Complete temperature-dependent thermodynamic property support.

## 5. Outstanding Requirements

The following requirements remain relevant to Phase 2:

1. More comprehensive independent numerical reference cases.
2. Consistent dimensional checking across calculation modules.
3. Shared validation and error-handling conventions.
4. Robustness testing for extreme numerical inputs.
5. Explicit equations, assumptions, units, and applicability documentation.
6. First Law implementation.
7. General enthalpy calculation implementation.
8. Gibbs free energy calculation implementation.
9. Independent verification records for implemented calculators.

## 6. Known Limitations

The current calculation engine is an initial deterministic foundation.

Its limitations include:

- Limited supported physical dimensions.
- No general dimensional-analysis framework.
- No centralized scientific property database.
- No complete temperature-dependent heat-capacity framework.
- No general reaction thermodynamics engine.
- No general equilibrium solver.
- No comprehensive uncertainty propagation.
- No experimental validation framework.

The current ideal gas and sensible heat models shall only be used within their documented assumptions.

## 7. Verification Priorities

The recommended completion sequence is:

1. Complete unit conversion verification.
2. Strengthen ideal gas numerical verification.
3. Strengthen sensible heat numerical verification.
4. Improve shared input validation and numerical robustness.
5. Implement the First Law calculator.
6. Implement general enthalpy change calculations.
7. Implement Gibbs free energy calculations.
8. Establish independent verification records.
9. Review Phase 2 completion criteria.

Verification shall proceed alongside implementation rather than being postponed until the end of Phase 2.

## 8. Update History

| Date | Description |
|---|---|
| November 17, 2026 | Initial implementation and verification matrix created from the available repository evidence. |
