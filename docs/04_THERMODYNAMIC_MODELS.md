# ThermoForge Thermodynamic Models

**Document ID:** TF-MODEL-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Scientific Model Specification
**Last Updated:** October 2026

## 1. Purpose

This document defines the scientific and mathematical models intended for ThermoForge.

It establishes the governing equations, required inputs, output quantities, assumptions, unit conventions, applicability limits, and verification requirements for each supported calculation.

The purpose is to ensure that ThermoForge produces transparent, reproducible, and scientifically defensible results.

The models defined in this document are specifications for implementation. Their inclusion does not mean that they have already been implemented or experimentally validated.

## 2. Scientific Modeling Principles

ThermoForge shall follow the following principles.

### 2.1 Explicit Equations

Every calculation shall use a documented governing equation.

The application shall identify the equation and relevant input quantities used to produce a result.

### 2.2 Defined Assumptions

Every model shall state the assumptions under which its equations are applicable.

The application shall not present an approximate model as universally valid.

### 2.3 Consistent Units

All calculations shall use dimensionally consistent equations.

SI units shall be preferred for internal calculations.

Unit conversions shall occur before numerical calculations are performed.

### 2.4 Traceable Properties

Material properties and thermodynamic data shall have documented sources, units, reference conditions, and applicability ranges where available.

Illustrative values shall not be presented as verified reference data.

### 2.5 Independent Verification

Each implemented model shall be tested against independently calculated reference cases or authoritative reference data.

Passing a software test does not, by itself, establish the scientific validity of a model.

### 2.6 Model Limitations

If the necessary data are unavailable or the calculation conditions fall outside the documented scope, ThermoForge shall report the limitation instead of silently producing an unsupported result.

## 3. Fundamental Units and Constants

The preferred internal units are:

| Quantity               | Symbol        | SI Unit   |
| ---------------------- | ------------- | --------- |
| Temperature            | T             | K         |
| Pressure               | P             | Pa        |
| Volume                 | V             | m³        |
| Mass                   | m             | kg        |
| Amount of substance    | n             | mol       |
| Energy                 | Q, W, U, H, G | J         |
| Molar energy           | ΔG, ΔH        | J/mol     |
| Specific energy        | q, h          | J/kg      |
| Entropy                | S             | J/K       |
| Molar entropy          | Sₘ            | J/(mol·K) |
| Specific heat capacity | cp            | J/(kg·K)  |
| Molar heat capacity    | Cp,m          | J/(mol·K) |

The exact symbol and unit used for each property shall be defined consistently within the corresponding module.

The symbol Q may represent heat transfer in an energy balance or a reaction quotient in chemical thermodynamics. These meanings must be distinguished by context and variable naming in the implementation.

### 3.1 Universal Gas Constant

The universal gas constant shall use the following value when expressed in SI molar units:

R = 8.31446261815324 J/(mol·K)

The implementation shall define the constant centrally rather than duplicating it throughout the source code.

## 4. Temperature Handling

Temperature conversions must distinguish between absolute temperatures and temperature differences.

### 4.1 Celsius to Kelvin

T(K) = T(°C) + 273.15

### 4.2 Kelvin to Celsius

T(°C) = T(K) - 273.15

### 4.3 Temperature Differences

For temperature differences:

ΔT(K) = ΔT(°C)

A temperature difference of 10 °C is equivalent in magnitude to a temperature difference of 10 K.

The offset of 273.15 shall not be added when converting a temperature difference.

### 4.4 Validity Requirements

Absolute thermodynamic temperature must be expressed in kelvin and must be greater than zero for models requiring positive absolute temperature.

A model may impose additional temperature limits based on the available property data.

## 5. Model TF-M01: Ideal Gas Law

### 5.1 Objective

Calculate the relationship between pressure, volume, temperature, and amount of substance for an ideal gas.

### 5.2 Governing Equation

PV = nRT

Where:

* P = absolute pressure in Pa.
* V = volume in m³.
* n = amount of substance in mol.
* R = universal gas constant.
* T = absolute temperature in K.

### 5.3 Derived Equations

Pressure:

P = nRT/V

Volume:

V = nRT/P

Amount of substance:

n = PV/(RT)

Temperature:

T = PV/(nR)

### 5.4 Assumptions

* The gas follows the ideal gas equation of state.
* The state variables describe the same thermodynamic state.
* Absolute pressure is used.
* Temperature is expressed in kelvin.
* Gas non-ideality is neglected.

### 5.5 Limitations

The ideal gas model may become inaccurate at high pressures, near condensation, or under conditions where intermolecular interactions are significant.

ThermoForge shall identify this model as an ideal-gas approximation.

### 5.6 Verification Requirements

Tests shall include:

* Independently calculated reference cases.
* Unit conversion cases.
* Invalid pressure and volume inputs.
* Invalid absolute temperatures.
* Missing state variables.
* Numerical consistency when solving for different unknown variables.

## 6. Model TF-M02: Sensible Heat

### 6.1 Objective

Calculate the sensible energy change associated with a temperature change in a material.

### 6.2 Constant Specific Heat Capacity

For a material of mass m:

ΔH ≈ m × cp × (T2 - T1)

Where:

* ΔH = approximate sensible enthalpy change in J.
* m = mass in kg.
* cp = specific heat capacity in J/(kg·K).
* T1 = initial temperature.
* T2 = final temperature.

For this model, the numerical value of the temperature difference may be expressed in K or °C.

### 6.3 Molar Formulation

For a specified amount of substance:

ΔH ≈ n × Cp,m × (T2 - T1)

Where:

* n = amount of substance in mol.
* Cp,m = molar heat capacity in J/(mol·K).

The mass-based and molar formulations shall not be mixed without a consistent conversion.

### 6.4 Assumptions

* The material remains in the same phase.
* Specific heat capacity is approximately constant over the temperature interval.
* The selected heat capacity applies to the material and its state.
* The result represents a sensible enthalpy change under the stated assumptions.

### 6.5 Important Distinction

The calculated enthalpy change is not automatically equal to heat transfer in every physical system.

For a closed system undergoing only pressure-volume work, the first law relates heat transfer to changes in internal energy and work. For a suitable constant-pressure process with only pressure-volume work, heat transfer may equal the enthalpy change.

The application shall state the intended interpretation of the calculated quantity.

### 6.6 Verification Requirements

Tests shall include:

* Positive and negative temperature changes.
* Different compatible mass and heat capacity units.
* Zero temperature difference.
* Invalid mass or heat capacity values.
* Reference calculations using the constant-property model.

## 7. Model TF-M03: First-Law Energy Balance

### 7.1 Objective

Provide a basic energy balance for a defined thermodynamic system.

### 7.2 Closed-System Formulation

For a closed system, neglecting kinetic and potential energy changes:

ΔU = Q - W

Where:

* ΔU = change in internal energy.
* Q = net heat transferred into the system.
* W = net work performed by the system.

The sign convention is:

* Q > 0 when heat enters the system.
* W > 0 when work is performed by the system.

### 7.3 Expanded Formulation

When kinetic and potential energy changes are relevant:

ΔU + ΔKE + ΔPE = Q - W

Where:

* ΔKE = change in kinetic energy.
* ΔPE = change in potential energy.

The application shall only use this formulation when the required quantities and assumptions are defined.

### 7.4 Assumptions

The basic model assumes:

* A clearly defined closed-system boundary.
* No mass crosses the system boundary.
* The specified heat and work terms follow the documented sign convention.
* Neglected energy contributions are identified explicitly.

### 7.5 Limitations

This simplified formulation shall not be used as a universal equation for open systems.

Open-system balances require the appropriate treatment of mass flow, enthalpy transport, and other relevant energy terms.

### 7.6 Verification Requirements

Tests shall verify:

* Sign conventions.
* Energy conservation.
* Consistency between rearranged forms of the equation.
* Invalid or missing inputs.
* Cases involving positive, negative, and zero net heat or work.

## 8. Model TF-M04: Enthalpy Change

### 8.1 Objective

Calculate enthalpy changes using an explicitly defined property model.

### 8.2 Constant Heat Capacity

For a single phase with approximately constant molar heat capacity:

ΔH ≈ n × Cp,m × (T2 - T1)

For a mass-based model:

ΔH ≈ m × cp × (T2 - T1)

The selected formulation shall match the units of the supplied heat capacity.

### 8.3 Temperature-Dependent Heat Capacity

When a validated heat-capacity function is available:

ΔH = n × integral of Cp,m(T) dT from T1 to T2

For a mass-based formulation:

ΔH = m × integral of cp(T) dT from T1 to T2

The integral shall be evaluated using an appropriate analytical or numerical method.

### 8.4 Phase Changes

If the temperature interval crosses a phase transition, a single-phase sensible heat calculation is generally insufficient.

The calculation must account for the applicable phases, property models, and transition enthalpies.

ThermoForge shall not silently extrapolate a single-phase heat capacity model through a phase transition.

### 8.5 Required Data

Depending on the selected model:

* Initial temperature.
* Final temperature.
* Material mass or amount of substance.
* Heat capacity or heat-capacity function.
* Material phase.
* Property model and source.
* Applicable temperature range.

### 8.6 Verification Requirements

Temperature-dependent models shall be tested against analytical solutions where available or independently verified numerical integration results.

## 9. Model TF-M05: Gibbs Free Energy

### 9.1 Objective

Calculate Gibbs free energy changes for supported thermodynamic models.

### 9.2 Standard Gibbs Energy Change

For a reaction at a specified temperature:

ΔrG°(T) = ΔrH°(T) - TΔrS°(T)

Where:

* ΔrG° = standard reaction Gibbs energy.
* ΔrH° = standard reaction enthalpy.
* ΔrS° = standard reaction entropy.
* T = absolute temperature.

All quantities must refer to compatible reaction definitions, phases, standard states, and units.

### 9.3 Approximate Temperature Model

A simplified calculation may use constant standard reaction enthalpy and entropy:

ΔrG°(T) ≈ ΔrH°(Tref) - TΔrS°(Tref)

This approximation must be identified explicitly.

It shall not be treated as generally accurate over a broad temperature interval without verification.

### 9.4 Temperature-Dependent Reaction Properties

When suitable heat-capacity data are available, temperature-dependent reaction properties may be calculated from a reference temperature.

For a reaction with consistently defined standard states:

ΔrH°(T) = ΔrH°(Tref) + integral of ΔrCp°(T) dT from Tref to T

ΔrS°(T) = ΔrS°(Tref) + integral of ΔrCp°(T)/T dT from Tref to T

Where ΔrCp° is the stoichiometrically weighted difference between product and reactant heat capacities.

The integration must account for applicable phase transitions and changes in the validity of property models.

### 9.5 Non-Standard Reaction Gibbs Energy

For a reaction under specified conditions:

ΔrG = ΔrG° + RT ln Q

Where:

* ΔrG = reaction Gibbs energy under the specified conditions.
* R = universal gas constant.
* T = absolute temperature.
* Q = dimensionless reaction quotient.

The reaction quotient shall be constructed using thermodynamically consistent activities or fugacities and the reaction stoichiometry.

Pure solids and pure liquids may have unit activity under their defined standard-state conventions when they constitute separate pure phases.

Gas partial pressures must be normalized using the applicable standard pressure when constructing dimensionless activities.

### 9.6 Interpretation

Under the specified conditions:

* ΔrG < 0 indicates that the forward reaction is thermodynamically favorable in the direction represented by the reaction equation.
* ΔrG > 0 indicates that the reverse direction is thermodynamically favorable.
* ΔrG = 0 indicates equilibrium for the specified reaction under the modeled conditions.

These statements do not establish reaction rate, conversion, or industrial feasibility.

### 9.7 Limitations

A Gibbs free energy calculation alone does not determine:

* Reaction kinetics.
* Activation energy.
* Mass-transfer limitations.
* Heat-transfer limitations.
* Product yield.
* Reactor performance.
* Overall process efficiency.

### 9.8 Verification Requirements

Tests shall verify:

* Consistent units.
* Correct reaction stoichiometry.
* Standard-state definitions.
* Reaction quotient calculations.
* Temperature handling.
* Agreement with independently verified reference cases.

## 10. Model TF-M06: Chemical Reaction Stoichiometry

### 10.1 Objective

Establish a consistent mathematical representation of supported chemical reactions.

### 10.2 Reaction Representation

A reaction shall be represented using a defined list of reactants and products, each associated with a chemical species identifier and stoichiometric coefficient.

For example:

aA + bB → cC + dD

Where a, b, c, and d are stoichiometric coefficients.

The convention for reaction coefficients shall be documented consistently throughout the implementation.

### 10.3 Requirements

The reaction representation shall support:

* Species identifiers.
* Chemical formulas.
* Phases.
* Stoichiometric coefficients.
* Reaction direction.
* Reaction data references.

Chemical reaction balancing shall conserve each chemical element.

Charge conservation shall also be enforced where ionic species and charged reactions are supported.

### 10.4 Limitations

Reaction balancing does not establish thermodynamic feasibility.

Thermodynamic calculations require additional property data and appropriate standard-state definitions.

## 11. Model TF-M07: Reaction Equilibrium

### 11.1 Objective

Provide a foundation for future calculations involving equilibrium constants and reaction quotients.

### 11.2 Equilibrium Condition

For a supported reaction at equilibrium:

ΔrG = 0

Therefore:

ΔrG° = -RT ln K

Where:

* K = dimensionless thermodynamic equilibrium constant.

Equivalently:

ln K = -ΔrG°/(RT)

### 11.3 Requirements

* Reaction stoichiometry shall be defined.
* The reaction Gibbs energy model shall be supported and verified.
* The equilibrium constant shall use dimensionless activities consistent with the standard-state conventions.
* The temperature shall be positive and expressed in kelvin.
* The implementation shall avoid unnecessary overflow or underflow when evaluating exponential relationships.

### 11.4 Limitations

An equilibrium constant does not directly provide the equilibrium composition of an arbitrary reacting system.

Equilibrium composition calculations may additionally require:

* Initial composition.
* Elemental balances.
* Phase constraints.
* Activity models.
* Gas equations of state.
* Additional equilibrium reactions.

A general chemical equilibrium solver is outside the initial release scope.

## 12. Future Model: Iron Oxide Reduction Thermodynamics

### 12.1 Objective

Establish a future module for analyzing supported iron oxide reduction reactions.

Potential species include:

* Hematite: Fe2O3.
* Magnetite: Fe3O4.
* Wüstite: Fe1-xO within its applicable stability range.
* Metallic iron: Fe.
* Gaseous reductants and products when supported by the selected reaction model.

### 12.2 Potential Reactions

Illustrative reaction classes include:

* Iron oxide reduction by hydrogen.
* Iron oxide reduction by carbon monoxide.
* Reduction reactions involving solid carbon where the selected reaction definition is appropriate.
* Supported gas-solid redox reactions involving specified oxygen carriers.

Every implemented reaction shall be balanced and associated with traceable thermodynamic data.

### 12.3 Scientific Requirements

The model shall distinguish between:

* Reaction stoichiometry.
* Standard Gibbs energy.
* Non-standard reaction Gibbs energy.
* Equilibrium conditions.
* Reaction kinetics.
* Material and energy balances.

The stability of iron oxide phases depends on temperature, oxygen potential, composition, and the relevant thermodynamic model.

Wüstite shall not be treated as universally stable across all temperatures and oxygen potentials.

### 12.4 Oxygen Potential

Future calculations may relate oxygen chemical potential to oxygen partial pressure for a defined gas standard state.

For an ideal-gas oxygen model:

μO2 = μO2°(T) + RT ln(pO2/p°)

Where:

* μO2 = chemical potential of molecular oxygen.
* μO2° = standard chemical potential.
* pO2 = oxygen partial pressure.
* p° = standard pressure.

The ratio pO2/p° is dimensionless.

The conversion between molecular oxygen chemical potential and oxygen chemical potential per mole of oxygen atoms must be handled consistently.

### 12.5 Temperature–Oxygen Potential Diagrams

A future module may calculate equilibrium relationships between temperature and oxygen partial pressure for supported reactions.

The implementation shall document:

* Reaction definitions.
* Standard-state conventions.
* Thermodynamic data sources.
* Phase assumptions.
* Applicable temperature ranges.
* Numerical methods.
* Interpretation of stability boundaries.

The system shall not generate a scientifically authoritative diagram from incomplete or unverified property data.

## 13. Future Model: Solar Thermochemical Reduction

### 13.1 Objective

Investigate the thermodynamic feasibility of selected iron oxide reduction routes involving solar-derived thermal energy.

### 13.2 Scope

Potential capabilities include:

* Reaction Gibbs energy as a function of temperature.
* Equilibrium oxygen potential.
* Comparison of selected reduction pathways.
* Stoichiometric mass balance.
* Theoretical oxygen removal.
* Theoretical iron production.
* Sensitivity analysis.
* Preliminary thermal energy requirements.

### 13.3 Scientific Distinctions

The following concepts must remain separate:

**Thermodynamic feasibility**

Determines whether a reaction direction is favorable under specified conditions.

**Chemical equilibrium**

Determines the equilibrium state under the assumptions and constraints of the selected model.

**Reaction kinetics**

Determines how quickly a reaction proceeds.

**Heat and mass transfer**

Describe transport limitations that can affect actual process behavior.

**Process efficiency**

Requires a broader analysis of energy input, losses, conversion, and system boundaries.

A favorable reaction Gibbs energy does not by itself establish that a solar thermochemical process is practical.

### 13.4 Validation Requirements

Future solar thermochemical models shall document:

* Selected reaction pathways.
* Thermodynamic property sources.
* Temperature ranges.
* Oxygen removal assumptions.
* Energy balance boundaries.
* Relevant process losses.
* Sensitivity to uncertain parameters.
* Differences between theoretical and practical performance.

## 14. Model Selection and Applicability

Each implemented model shall include a documented applicability definition.

At minimum, this definition should identify:

* Supported input quantities.
* Required material properties.
* Valid temperature and pressure ranges where known.
* Phase assumptions.
* Standard-state conventions where applicable.
* Known approximations.
* Conditions that trigger a warning or rejection.

When the application cannot establish whether a model is applicable, it shall report the uncertainty rather than claim universal validity.

## 15. Numerical Methods

Numerical methods shall be selected according to the model and its mathematical requirements.

Potential methods include:

* Direct analytical evaluation.
* Numerical integration.
* Root-finding.
* Nonlinear equation solving.
* Constrained optimization for future equilibrium calculations.

Every iterative method shall define appropriate:

* Convergence criteria.
* Iteration limits.
* Numerical tolerances.
* Failure handling.
* Verification cases.

The use of a numerical solver does not replace the need to validate the governing equations and input data.

## 16. Scientific Verification Framework

Every implemented model shall be accompanied by a verification record.

The record should contain:

* Model identifier.
* Governing equation.
* Reference input values.
* Expected result.
* Units.
* Reference calculation or source.
* Comparison tolerance.
* Test outcome.
* Known limitations.

Where possible, verification shall use independent calculations rather than simply comparing a function against itself.

Reference data shall not be fabricated to make tests pass.

## 17. Implementation Priority

The initial implementation order shall be:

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

The order may change when testing reveals a dependency, but advanced calculations shall not bypass their required scientific foundations.

---

**End of Document**
