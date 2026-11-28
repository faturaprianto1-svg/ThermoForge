# THERMOFORGE ARCHITECTURAL DECISIONS

**Document ID:** TF-ADR-001  
**Version:** 1.0  
**Date:** 2026-11-10  
**Status:** Historical Records and Initial Proposals  
**Project:** ThermoForge

---

## 1. Purpose

This document records significant architectural decisions that define the long-term technical direction of ThermoForge.

The purpose of Architectural Decision Records (ADR) is to:

- Maintain architectural consistency.
- Document the reasoning behind important technical decisions.
- Prevent conflicting implementations.
- Preserve compatibility with existing modules.
- Provide a reference for future development.
- Establish clear boundaries between software components.

Each ADR documents its context, decision, alternatives, consequences, and implementation considerations.

## 2. Decision Status

The following statuses are used:

- Proposed: A decision has been recommended but requires formal confirmation.
- Accepted: The decision has been approved for implementation.
- Deprecated: The decision is no longer recommended.
- Superseded: The decision has been replaced by another ADR.

## 3. Historical Architectural Decisions

The following architectural decisions were recovered from the original system architecture document:

`docs/03_SYSTEM_ARCHITECTURE.pre_platform_20261110.md`

The original records documented the decision and its rationale but did not specify formal lifecycle status, decision dates, alternatives, or explicit consequences.

These records are therefore preserved as historical decisions. Their missing metadata is intentionally not inferred or retroactively assigned.

The complete historical records are maintained below.

---

# ADR-001: Python as the Primary Programming Language

**Status:** Historical decision; formal lifecycle status not recorded  
**Date:** Not recorded in the original document

## Context

ThermoForge required a programming language for its initial engineering calculation engine.

## Decision

Use Python for the initial calculation engine.

## Original Rationale

The original architecture document identified Python's mature ecosystem for:

- Scientific computation.
- Data analysis.
- Software testing.
- Data visualization.

## Historical Record Limitations

The original record did not document alternatives, explicit consequences, or formal approval status.

These details shall not be reconstructed without additional historical evidence.

---

# ADR-002: Streamlit as the Initial Application Framework

**Status:** Historical decision; formal lifecycle status not recorded  
**Date:** Not recorded in the original document

## Context

ThermoForge required an initial application interface for accessing engineering calculations.

## Decision

Use Streamlit for the initial application.

## Original Rationale

The original architecture document identified Streamlit's ability to support rapid development of a usable scientific interface without requiring a separate frontend framework.

## Historical Record Limitations

The original record did not document alternatives, explicit consequences, or formal approval status.

These details shall not be reconstructed without additional historical evidence.

---

# ADR-003: Separation of Numerical Computation from AI

**Status:** Historical decision; formal lifecycle status not recorded  
**Date:** Not recorded in the original document

## Context

ThermoForge required scientific calculations to remain under explicit mathematical and software control.

## Decision

Keep scientific calculation functions independent of AI-generated numerical answers.

## Original Rationale

The original architecture document established numerical correctness, reproducibility, and traceability as responsibilities that must remain under explicit mathematical and software control.

## Historical Record Limitations

The original record did not document alternatives, explicit consequences, or formal approval status.

These details shall not be reconstructed without additional historical evidence.

---

# ADR-004: Separation of Thermodynamic Data from Calculation Logic

**Status:** Historical decision; formal lifecycle status not recorded  
**Date:** Not recorded in the original document

## Context

Thermodynamic reference properties and reaction data require independent maintenance from the calculation functions that consume them.

## Decision

Store reference properties and reaction data separately from the functions that use them.

## Original Rationale

The original architecture document identified the following benefits:

- Improved maintainability.
- Improved data traceability.
- The ability to update data without rewriting calculation logic.

## Historical Record Limitations

The original record did not document alternatives, explicit consequences, or formal approval status.

These details shall not be reconstructed without additional historical evidence.

---

# ADR-005: Integrated Engineering Simulation Platform

**Status:** Proposed  
**Date:** 2026-11-10

## Context

ThermoForge initially focused on computational thermodynamics and metallurgical calculations.

However, engineering problems frequently require multiple interconnected capabilities, including:

- Thermodynamic calculations.
- Heat transfer analysis.
- Fluid mechanics.
- Material properties.
- Equipment specifications.
- Engineering simulations.
- Data visualization.
- Engineering reporting.

A calculator-oriented architecture may become restrictive as the project expands into more complex engineering workflows.

ThermoForge therefore requires a broader architectural direction without abandoning its scientific and metallurgical foundation.

## Decision

ThermoForge will evolve into an Integrated Engineering Simulation Platform.

The platform will provide a modular environment for engineering calculations, equipment representation, simulation execution, analysis, and visualization.

The initial engineering domains will include:

1. Thermodynamics.
2. Heat Transfer.
3. Metallurgical Engineering.

Future domains may include:

4. Fluid Mechanics.
5. Chemical Engineering.
6. Mechanical and Process Engineering.

The platform will prioritize modularity so that new engineering domains can be introduced without requiring fundamental changes to existing components.

## Conceptual Platform Architecture

The platform is organized into the following major components:

1. Application Platform
   - User interface.
   - Navigation.
   - Workflow orchestration.

2. Engineering Foundation
   - Unit management.
   - Input validation.
   - Constants.
   - Exceptions.
   - Shared engineering utilities.

3. Engineering Domains
   - Thermodynamics.
   - Heat transfer.
   - Fluid mechanics.
   - Metallurgical engineering.
   - Other future domains.

4. Equipment Platform
   - Equipment library.
   - Equipment registry.
   - Equipment metadata.
   - Equipment specifications.

5. Simulation Platform
   - Simulation models.
   - Model registry.
   - Equipment-model mapping.
   - Simulation execution.
   - Simulation results.

6. Data Platform
   - Material properties.
   - Thermodynamic databases.
   - Equipment data.
   - Data provenance and versioning.

7. Visualization and Analysis
   - Engineering plots.
   - Data visualization.
   - Sensitivity analysis.
   - Future 3D equipment workspace.

8. Export and Reporting
   - CSV export.
   - Engineering reports.
   - Simulation reports.

9. Verification and Testing
   - Unit testing.
   - Integration testing.
   - Regression testing.
   - Scientific verification.

These components represent logical architectural boundaries. They do not require separate applications or services.

## Alternatives Considered

- Maintaining ThermoForge exclusively as a thermodynamics calculator.
- Building independent applications for each engineering domain.
- Building a monolithic application with tightly coupled components.

## Consequences

Positive:

- Supports long-term expansion.
- Encourages reusable engineering components.
- Enables multiple engineering domains to coexist.
- Provides a foundation for equipment-oriented simulation workflows.

Challenges:

- Requires clear component boundaries.
- Increases architectural planning requirements.
- Requires careful management of dependencies.

## Implementation Considerations

The existing Python and Streamlit implementation will remain the initial technology foundation.

Architecture expansion must be incremental.

Existing modules and public APIs must remain compatible unless a deliberate migration decision is approved.

---

# ADR-006: Separation of Calculation Engine and Simulation Engine

**Status:** Proposed  
**Date:** 2026-11-10

## Context

Engineering calculations and engineering simulations are related but represent different computational responsibilities.

A calculation typically evaluates a defined mathematical or physical relationship using explicit inputs.

A simulation executes a model representing the behavior of a system, process, or equipment under specified conditions.

Combining these responsibilities into one computational component may create unnecessary coupling.

## Decision

ThermoForge will maintain separate Calculation Engine and Simulation Engine responsibilities.

### Calculation Engine

Responsible for:

- Deterministic engineering calculations.
- Mathematical equations.
- Thermodynamic calculations.
- Unit-aware calculations.
- Intermediate values.
- Calculation assumptions.
- Data provenance.
- Calculation validation.

### Simulation Engine

Responsible for:

- Simulation model execution.
- Model parameter handling.
- Equipment-model compatibility.
- Simulation workflow orchestration.
- Simulation result management.
- Simulation metadata.

Simulation models may internally use calculation modules when required.

However, the Calculation Engine must not depend on the Simulation Engine.

## Alternatives Considered

- Combining all calculations and simulations into a single engine.
- Implementing independent mathematical logic inside every simulation model.

## Consequences

Positive:

- Improves reusability of engineering calculations.
- Simplifies independent testing.
- Supports increasingly complex simulation models.
- Preserves a clear computational architecture.

Challenges:

- Requires consistent interfaces between components.
- Requires clear responsibility boundaries.

## Implementation Considerations

Existing thermodynamic and heat transfer calculation modules must remain usable independently.

The current simulation adapters may call existing calculation functions without modifying their original APIs.

Scientific equations must remain explicit and independently testable.

---

# ADR-007: Independence of Equipment and Simulation Models

**Status:** Proposed  
**Date:** 2026-11-10

## Context

Industrial equipment can be analyzed using multiple mathematical and physical models.

For example, a blast furnace may require:

- Heat transfer analysis.
- Energy balance calculations.
- Thermodynamic equilibrium analysis.
- Gas-solid reduction models.
- Mass balance calculations.
- More advanced coupled process simulations.

Conversely, a heat transfer model may be applicable to several different types of equipment.

Therefore, equipment identity and simulation model identity must not be treated as the same concept.

## Decision

Equipment and Simulation Models will remain independent architectural entities.

The Equipment Platform describes the physical or conceptual equipment.

The Simulation Platform defines the mathematical or computational models used to analyze system behavior.

An equipment entity may support multiple simulation models.

A simulation model may be assigned to multiple compatible equipment entities.

Compatibility must be explicitly established through equipment-model mapping.

## Conceptual Relationship

Equipment:
- Blast Furnace.
- Electric Arc Furnace.
- Rotary Kiln.
- Heat Exchanger.
- Industrial Reactor.

Simulation Models:
- Lumped-Capacitance Heat Transfer.
- Thermal Profile.
- Energy Balance.
- Thermodynamic Equilibrium.
- Future equipment-specific models.

Relationship:

Equipment <-> Equipment-Simulation Mapping <-> Simulation Models

## Alternatives Considered

- Embedding simulation functions directly inside equipment classes.
- Creating a separate simulation implementation for every equipment type.
- Using equipment metadata as a substitute for physical simulation models.

## Consequences

Positive:

- Promotes model reuse.
- Supports multiple levels of simulation complexity.
- Simplifies equipment library expansion.
- Allows equipment and model development to progress independently.

Challenges:

- Requires explicit compatibility management.
- Requires well-defined model interfaces.
- Requires careful validation of equipment-specific assumptions.

## Implementation Considerations

The existing EquipmentRegistry, SimulationRegistry, EquipmentSimulationRegistry, and SimulationExecutor establish the initial foundation.

The current BlastFurnace implementation is an equipment representation, not a validated blast furnace simulation.

A model must not be presented as equipment-specific or experimentally validated unless its governing equations, parameters, assumptions, and validation evidence support that claim.

---

# ADR-008: Separation of Visualization from Computation

**Status:** Proposed  
**Date:** 2026-11-10

## Context

Engineering applications require visual representations of calculated and simulated results.

Examples include:

- Temperature-time curves.
- Energy balance diagrams.
- Thermodynamic plots.
- Equipment representations.
- Simulation animations.
- Three-dimensional equipment workspaces.

However, visualization should not contain or determine the scientific calculation itself.

Combining visualization and computation makes testing, reuse, and future interface development more difficult.

## Decision

Visualization and Analysis will remain separate from calculation and simulation execution.

The computational components produce structured results.

The visualization components consume those results and transform them into graphical representations.

The visualization layer must not independently modify scientific results or introduce undocumented engineering assumptions.

## Visualization Responsibilities

Initial capabilities:

- Temperature profiles.
- Engineering charts.
- Simulation result plots.
- Data tables.
- Comparison plots.

Future capabilities:

- Interactive equipment visualization.
- Three-dimensional equipment models.
- Equipment rotation and zoom.
- Component selection.
- Cutaway visualization.
- Simulation animation.

## Alternatives Considered

- Combining plots directly with calculation functions.
- Implementing all visualization logic inside individual simulation models.
- Treating 3D equipment visualization as proof of physical simulation accuracy.

## Consequences

Positive:

- Enables visualization reuse.
- Improves independent testing.
- Supports future interface replacement.
- Allows 2D and 3D visualization to evolve independently of computational models.

Challenges:

- Requires structured result interfaces.
- Requires consistent visualization data contracts.
- May introduce additional data transformation components.

## Implementation Considerations

Existing visualization functions must remain compatible with the current application.

Future visualization components should consume structured calculation or simulation results.

Three-dimensional visualization must be treated as a separate capability from physical simulation.

A visually realistic equipment model does not establish scientific validity.

---

## 4. Scientific Integrity Principles

All architectural decisions and future implementations must follow these principles:

### 4.1 Transparency

Engineering results must expose relevant equations, inputs, assumptions, units, and computational methods.

### 4.2 Traceability

Material properties, thermodynamic data, and model parameters must have identifiable sources and applicable conditions.

### 4.3 Reproducibility

Identical inputs, data versions, and model versions should produce reproducible deterministic results where the underlying method permits it.

### 4.4 Validation

Software correctness and scientific validity are different requirements.

Passing software tests does not automatically establish physical accuracy.

### 4.5 Model Classification

ThermoForge must distinguish between:

- Illustrative Visualization: A visual representation without a validated physical model.
- Mathematical Simulation: A computational model based on explicitly defined equations and assumptions.
- Validated Simulation: A model whose predictions have been evaluated against appropriate experimental or industrial reference data.

These classifications must not be conflated in the user interface or documentation.

### 4.6 AI Responsibility

AI may assist with explanations, documentation, workflow guidance, and interpretation.

AI must not invent material properties, fabricate scientific references, bypass calculation validation, or replace authoritative computational results.

---

## 5. Architectural Change Management

Architectural changes must be documented when they significantly affect:

- Component responsibilities.
- Public interfaces.
- Data structures.
- Computational dependencies.
- Scientific assumptions.
- Equipment-model relationships.
- Simulation execution.
- Data provenance.
- Validation strategy.

Each significant change should include:

1. Context.
2. Decision.
3. Alternatives.
4. Consequences.
5. Implementation requirements.
6. Verification requirements.

Existing decisions should not be silently overwritten.

When a decision changes, its status should be updated and a replacement ADR should reference the superseded decision.

---

## 6. Next Architectural Priorities

Following approval of the proposed ADRs, the next development priorities are:

1. Update `03_SYSTEM_ARCHITECTURE.md` to reflect the expanded platform architecture.
2. Update `08_ROADMAP.md` to align implementation phases with the new direction.
3. Review existing repository structure against the target architecture.
4. Identify shared engineering foundation components.
5. Strengthen simulation result and execution contracts.
6. Introduce structured engineering analysis and export capabilities.
7. Develop equipment-specific mathematical models incrementally.
8. Establish scientific verification procedures for each model.

---

**End of Document**
