# ThermoForge 0.1

## Project Foundation & Product Vision

**Project Name:** ThermoForge
**Project Version:** 0.1.0
**Project Type:** Scientific Computing and Engineering Software
**Primary Domain:** Thermodynamics and Metallurgical Engineering
**Initial Interface:** Web Application
**Primary Programming Language:** Python
**Initial Framework:** Streamlit
**Project Status:** Initial Planning

---

## 1. project identity

ThermoForge is a modular thermodynamic calculation and engineering analysis platform designed to help users perform, visualize, and interpret thermodynamic calculations through a consistent and scientifically traceable computational environment.

The initial version focuses on fundamental thermodynamics, with a development pathway toward chemical thermodynamics, reaction equilibrium, phase stability analysis, and metallurgical process modeling.

ThermoForge is intended to evolve from an educational calculation tool into a reliable engineering workbench capable of supporting structured calculations, scenario comparisons, and preliminary process analysis.

The project prioritizes computational correctness, transparent assumptions, reproducibility, modular architecture, and traceable thermodynamic data.

## 2. vision

To develop an accessible and extensible computational thermodynamics platform that connects fundamental scientific principles with practical engineering applications.

## 3. mission

ThermoForge aims to:

1. Provide consistent and transparent thermodynamic calculations.
2. Make thermodynamic equations, assumptions, units, and calculation procedures understandable to users.
3. Integrate numerical computation with interactive scientific visualization.
4. Establish a traceable foundation for thermodynamic property data and chemical reaction models.
5. Support the development of advanced engineering modules, particularly in metallurgical thermodynamics.
6. Integrate artificial intelligence as an explanatory and workflow-assistance layer without replacing deterministic numerical calculations.
7. Encourage reproducible engineering analysis through documented inputs, outputs, models, and validation procedures.

## 4. problem statement

Thermodynamic calculations often require users to move between textbooks, reference databases, spreadsheets, scientific software, and manual calculations.

This fragmented workflow can introduce inconsistencies in units, thermodynamic conventions, assumptions, property selection, and interpretation.

A calculation may produce a numerical result without making its underlying assumptions, data sources, or validity range sufficiently clear.

ThermoForge addresses these challenges by providing a modular calculation environment in which supported calculations are accompanied by explicit inputs, equations, units, assumptions, and traceable data sources.

The initial implementation will focus on a limited set of fundamental calculations that can be independently verified before more advanced capabilities are introduced.

## 5. target users

### Primary users

* Undergraduate engineering students.
* Metallurgical engineering students.
* Chemical engineering students.
* Engineering educators.
* Users learning fundamental thermodynamics and chemical thermodynamics.

### Future users

* Researchers working on thermochemical processes.
* Process engineers.
* Metallurgical engineers.
* Materials science researchers.
* Engineering teams conducting preliminary thermodynamic analysis.

Advanced professional use will depend on the implementation and validation of appropriate thermodynamic models, property datasets, and numerical methods.

## 6. product philosophy

ThermoForge will follow five foundational principles.

### 6.1. scientific correctness first

A visually attractive interface must never take priority over scientifically valid calculations.

Every supported calculation must have a documented mathematical basis, defined inputs, consistent units, and appropriate validation tests.

### 6.2. transparent computation

The application must communicate the equations, assumptions, data sources, and applicable limitations associated with its results.

Users should be able to understand how a result was obtained rather than receiving an unexplained numerical output.

### 6.3. modular architecture

Calculation logic, thermodynamic data, user interface components, and validation procedures must remain sufficiently separated to support future development and maintenance.

### 6.4. deterministic numerical calculations

Thermodynamic calculations must be performed by explicit mathematical algorithms or validated scientific computing libraries.

Artificial intelligence may interpret user requests, recommend workflows, and explain results. It must not fabricate thermodynamic properties or substitute unsupported estimates for numerical calculations.

### 6.5. reproducibility and traceability

A calculation should preserve sufficient information about its inputs, model, data source, assumptions, and software version to allow the result to be reproduced.

## 7. initial product scope

ThermoForge 0.1 will establish the computational foundation for a broader thermodynamics platform.

### 7.1. included in the initial development scope

* Ideal gas law calculations.
* Basic first-law energy balances.
* Sensible heat calculations.
* Enthalpy change calculations.
* Gibbs free energy calculations under explicitly defined assumptions.
* Basic entropy calculations for supported process models.
* Unit conversion and dimensional consistency checks.
* Interactive result presentation.
* Basic scientific visualization where appropriate.
* Calculation input validation.
* Automated numerical tests.
* Documentation of equations and assumptions.

### 7.2. planned for subsequent development

* Temperature-dependent thermodynamic properties.
* Chemical reaction thermodynamics.
* Standard Gibbs free energy of reaction.
* Reaction quotient and equilibrium constant calculations.
* Chemical equilibrium solvers.
* Thermodynamic property database integration.
* Temperature-dependent reaction analysis.
* Iron oxide reduction analysis.
* Oxygen potential calculations.
* T–log(pO2) equilibrium diagrams.
* Metallurgical process mass and energy balances.
* Solar thermochemical process feasibility analysis.
* AI-assisted natural-language workflows and result explanations.

### 7.3. explicitly outside the initial scope

ThermoForge 0.1 will not claim to provide:

* Universal chemical equilibrium prediction for arbitrary chemical systems.
* Comprehensive phase diagram calculation.
* Validated industrial process simulation.
* Reaction kinetics prediction.
* Guaranteed experimental conversion or process yield.
* Universal material property coverage.
* Professional design certification or safety-critical engineering decisions.

Such capabilities may be considered in future versions when appropriate models, datasets, and validation procedures are available.

## 8. technology direction

The initial technology stack is defined as follows.

| Component            | Initial Technology | Responsibility                                |
| -------------------- | ------------------ | --------------------------------------------- |
| Programming language | Python             | Numerical computation and application logic   |
| Web interface        | Streamlit          | Interactive user interface                    |
| Numerical computing  | NumPy and SciPy    | Mathematical operations and numerical methods |
| Data processing      | Pandas             | Structured data processing                    |
| Visualization        | Plotly             | Interactive scientific graphs                 |
| Automated testing    | pytest             | Unit and regression testing                   |
| Initial data storage | CSV and JSON       | Structured thermodynamic reference data       |
| Version control      | Git                | Source code history and collaboration         |

The initial architecture should preserve the option to introduce a separate API backend, a dedicated frontend, a relational database, and external thermodynamic libraries when justified by future requirements.

Technology selection does not imply that every listed component must be used in the first release.

## 9. success criteria

ThermoForge 0.1 will be considered ready for an initial release when:

1. Every implemented calculator has a documented mathematical model.
2. Every implemented calculator specifies its input variables, units, and assumptions.
3. Numerical outputs have been checked against independently calculated or authoritative reference results.
4. Automated tests cover normal inputs, boundary conditions, and invalid inputs.
5. Unsupported input conditions are handled explicitly rather than silently producing misleading results.
6. Unit conversion and dimensional consistency are tested.
7. The interface presents results clearly and identifies important limitations.
8. The project can be installed and run using documented instructions.
9. The source code and calculation procedures are sufficiently organized for continued development.
10. No feature is described as scientifically validated beyond the scope of its actual testing.

## 10. development principles

Development decisions will follow these priorities:

1. Correctness before feature quantity.
2. Verified mathematical models before advanced visualization.
3. Traceable data before broad material coverage.
4. Automated testing before major feature expansion.
5. Modular implementation before architectural complexity.
6. Explicit limitations before unsupported claims.
7. User feedback before premature commercialization.

New features should be evaluated according to their scientific value, implementation cost, validation requirements, user benefit, and compatibility with the existing architecture.

## 11. project direction

ThermoForge will initially target educational and exploratory thermodynamic calculations.

Once its numerical foundation has been established, development will progress toward chemical thermodynamics and metallurgical process analysis.

The long-term objective is to provide a modular environment in which thermodynamic calculations, material property data, reaction models, scientific visualization, and AI-assisted interpretation can work together.

The platform will expand only when its underlying calculations and assumptions can be documented and tested appropriately.

## 12. document governance

This document establishes the initial product vision and development principles for ThermoForge.

Detailed requirements, mathematical models, data structures, validation procedures, AI integration, and release planning will be maintained in separate project documents.

Changes to the project scope or foundational architecture should be reflected in the relevant documentation and recorded in version control.

**Document Version:** 1.0
**Applies To:** ThermoForge 0.1.x
**Status:** Initial Foundation Draft
