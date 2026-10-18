# ThermoForge AI Integration Specification

**Document ID:** TF-AI-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial AI Integration Specification
**Last Updated:** October 2026

## 1. Purpose

This document defines the role, architecture, responsibilities, limitations, and safety requirements of artificial intelligence within ThermoForge.

The objective is to integrate AI as a scientific assistance layer without compromising the accuracy, traceability, reproducibility, and reliability of engineering calculations.

AI shall help users formulate problems, understand scientific concepts, interpret supported calculation results, and identify missing information.

AI shall not replace deterministic calculation functions, authoritative thermodynamic data, or scientific verification procedures.

## 2. Core Design Principle

ThermoForge shall follow the principle:

**AI interprets. The calculation engine computes. Verified data supports the result. Scientific validation establishes applicability.**

These responsibilities shall remain separate.

### 2.1 AI Interpretation Layer

The AI layer may:

* Interpret natural-language engineering questions.
* Identify the type of calculation requested.
* Extract candidate input parameters.
* Identify missing information.
* Recommend a supported calculation module.
* Explain relevant equations.
* Explain assumptions and limitations.
* Summarize calculation results.
* Help users explore alternative scenarios.

### 2.2 Calculation Engine

The calculation engine shall:

* Execute implemented mathematical models.
* Apply validated unit conversions.
* Retrieve supported data.
* Enforce model constraints.
* Perform numerical calculations.
* Return structured results.
* Report errors and warnings.

The engine shall not depend on AI-generated arithmetic as its source of numerical truth.

### 2.3 Thermodynamic Data Layer

The data layer shall provide supported properties and reference information.

It shall preserve:

* Property definitions.
* Units.
* Material phases.
* Temperature applicability.
* Reference states.
* Data provenance.
* Dataset versions.
* Validation status.

The AI shall not invent missing properties to make an analysis appear complete.

### 2.4 Scientific Verification Layer

Scientific verification shall evaluate whether equations, data, and calculation implementations are correct for their documented purposes.

Scientific validation shall assess whether the selected model is appropriate for the physical system being investigated.

AI-generated explanations shall not independently establish that a calculation is scientifically valid.

## 3. Intended AI Capabilities

The initial AI integration may support the following capabilities.

### 3.1 Natural-Language Problem Interpretation

Users may describe engineering problems in ordinary language.

Example:

"Calculate the heat required to raise 2 kg of steel from 25 degrees Celsius to 800 degrees Celsius."

The AI should identify the intended calculation and determine which inputs are available.

For a constant-heat-capacity approximation, it should also recognize that a heat-capacity value or an explicitly selected model is required.

The AI shall not silently select an arbitrary material property.

### 3.2 Input Extraction

The AI may extract:

* Numerical values.
* Physical quantities.
* Units.
* Material names.
* Chemical formulas.
* Initial and final conditions.
* Requested outputs.
* User-defined assumptions.

Extracted values shall be distinguished from inferred or missing values.

The system shall not convert an ambiguous statement into an authoritative engineering input without appropriate confirmation.

### 3.3 Missing-Information Detection

When required information is missing, the AI should identify what is needed before initiating a calculation.

For example, calculating sensible heat may require:

* Mass.
* Initial temperature.
* Final temperature.
* Heat capacity or a supported heat-capacity model.

The system should ask a focused clarification question when the missing information materially affects the calculation.

Where a calculation can proceed under a clearly defined assumption, the system may offer that assumption for the user to approve.

### 3.4 Equation Explanation

The AI may explain:

* The governing equation.
* The meaning of each variable.
* The unit of each quantity.
* The assumptions behind the model.
* The physical interpretation of the result.
* Conditions under which the equation may be inappropriate.

Equations should be consistent with the calculation module actually selected.

### 3.5 Result Interpretation

After a calculation has completed, the AI may explain the returned result.

The explanation shall distinguish:

* Numerical result.
* Physical interpretation.
* Model assumptions.
* Data limitations.
* Uncertainty, where quantified.
* Additional analysis needed to support broader conclusions.

The AI shall not claim that an industrial process is feasible solely because one thermodynamic calculation returns a favorable value.

### 3.6 Scenario Comparison

The AI may help users compare supported scenarios.

Examples include:

* Different initial temperatures.
* Alternative material masses.
* Different operating pressures.
* Constant versus temperature-dependent heat capacity.
* Alternative reaction conditions.

Each scenario shall use explicit inputs and a supported model.

Comparisons shall preserve consistent units and disclose differences in assumptions.

## 4. AI and Deterministic Computation

### 4.1 Separation of Responsibilities

AI-generated text shall not be treated as a calculation result unless it is independently evaluated by an appropriate calculation function.

For numerical requests, the intended workflow is:

1. Interpret the user's request.
2. Identify the requested physical quantities.
3. Validate the extracted inputs.
4. Resolve missing or ambiguous information.
5. Select an implemented calculation model.
6. Execute the model using the calculation engine.
7. Verify the returned result and status.
8. Explain the result and its limitations.

### 4.2 Structured Requests

When AI requests a calculation, the request should use a defined schema.

An illustrative request is:

{
"calculator_id": "TF-003",
"model_id": "SENSIBLE_HEAT_CONSTANT_CP",
"inputs": {
"mass": {
"value": 2.0,
"unit": "kg"
},
"initial_temperature": {
"value": 25.0,
"unit": "degC"
},
"final_temperature": {
"value": 800.0,
"unit": "degC"
},
"specific_heat_capacity": {
"value": null,
"unit": "J/(kg K)"
}
},
"assumptions": [
"Constant specific heat capacity"
]
}

This is an illustrative request structure, not a valid completed calculation.

The specific heat capacity is intentionally missing. The system must not execute the calculation until the required property is supplied or an approved property model is selected.

### 4.3 Structured Results

Calculation results should be returned in a defined structure.

A result may contain:

* Calculation identifier.
* Calculator identifier.
* Model identifier.
* Input values.
* Converted internal values.
* Output values.
* Output units.
* Data source identifiers.
* Model assumptions.
* Warnings.
* Validation status.
* Error information, if applicable.

The AI may interpret this structure but shall not alter the underlying result without initiating a new calculation.

### 4.4 Unsupported Calculations

If a requested calculation is not implemented, the system shall clearly state that it is unsupported.

The AI may explain the theory or outline the data and equations required for a future implementation.

It shall not pretend that an unsupported model has been executed.

## 5. AI Tool-Calling Policy

If the selected AI system supports tool calling or function calling, ThermoForge may use it to request supported application functions.

Permitted operations may include:

* Listing available calculators.
* Retrieving documented model requirements.
* Checking supported units.
* Retrieving approved reference properties.
* Requesting a supported calculation.
* Retrieving a completed calculation result.

Tool calls shall be validated by the application.

### 5.1 Input Validation

The application shall verify that:

* The requested calculator exists.
* The model is supported.
* Required inputs are present.
* Numerical values have valid types.
* Units are recognized and compatible.
* Data references exist.
* Model constraints are satisfied.

AI-generated requests shall be treated as untrusted inputs.

### 5.2 Permission Boundaries

The AI layer shall not automatically receive unrestricted access to:

* Arbitrary code execution.
* Local file operations.
* System commands.
* Database modification.
* External services unrelated to the calculation.
* Unrestricted network access.

Additional permissions shall only be introduced when a documented feature requires them.

## 6. AI Hallucination and Scientific Reliability

AI systems may generate statements that sound plausible but are inaccurate.

ThermoForge shall therefore adopt explicit controls.

### 6.1 No Fabricated Properties

The AI shall not invent:

* Standard enthalpy values.
* Standard entropy values.
* Gibbs energy functions.
* Heat capacities.
* Equilibrium constants.
* Material phase boundaries.
* Experimental results.
* Scientific references.

If a required property is unavailable, the system shall report that it is missing.

### 6.2 No Fabricated Citations

The AI shall not present an unverified publication, DOI, dataset, or reference as an authoritative source.

Where source verification is unavailable, the response shall state that the reference has not been verified.

### 6.3 Evidence-Based Interpretation

When explaining a numerical result, the AI should identify the calculation result and relevant assumptions from the application's structured output.

It should not invent intermediate values or claim that a calculation was performed when no successful execution record exists.

### 6.4 Explicit Uncertainty

If data or model uncertainty is unknown, the AI shall not invent a numerical uncertainty estimate.

Qualitative limitations may be explained, but they must be distinguished from quantified uncertainty.

## 7. AI Integration Modes

ThermoForge may support several AI operating modes.

### 7.1 Offline Mode

The application shall retain access to its implemented deterministic calculators when an external AI service is unavailable.

Core numerical calculations should not require a live AI connection.

In offline mode, natural-language assistance may be unavailable or limited.

### 7.2 Assisted Mode

In assisted mode, users may request AI help to formulate a problem, identify missing inputs, or interpret a completed calculation.

The calculation engine remains responsible for numerical results.

### 7.3 Advanced Scientific Assistance

A future advanced mode may help users investigate:

* Reaction thermodynamics.
* Equilibrium conditions.
* Oxygen potential.
* Iron oxide reduction.
* Solar thermochemical cycles.
* Sensitivity analysis.
* Alternative reaction pathways.

Advanced mode shall only execute calculations for models that have actually been implemented and sufficiently verified.

The availability of an AI model does not imply that the associated scientific functionality exists in ThermoForge.

## 8. AI Integration Architecture

The AI integration shall be modular.

A proposed logical workflow is:

User
|
v
User Interface
|
v
AI Interpretation Layer
|
v
Input and Permission Validation
|
v
Application Service
|
v
Deterministic Calculation Engine
|
v
Structured Calculation Result
|
v
AI Explanation Layer
|
v
User Interface

The thermodynamic data layer shall supply approved data to the relevant application services and calculation functions.

The AI layer shall not bypass application validation to obtain a numerical result.

The AI integration provider shall be replaceable without requiring fundamental changes to the calculation engine.

## 9. AI Provider Abstraction

The architecture should avoid unnecessary dependence on a single AI provider.

A provider abstraction may define operations such as:

* Interpret a user request.
* Extract structured inputs.
* Request clarification.
* Explain a calculation result.
* Summarize model limitations.

Provider-specific implementation details shall remain separate from core scientific modules.

The initial application does not need multiple providers.

A single provider may be used initially if AI integration is implemented, provided that the interface allows future replacement without rewriting scientific calculations.

## 10. API Keys and Privacy

If a hosted AI service is introduced, API credentials shall be handled securely.

Requirements include:

1. API keys shall not be committed to version control.
2. Credentials shall be stored using an appropriate secrets-management mechanism.
3. Secrets shall not appear in application logs or error messages.
4. API keys shall not be embedded in client-side code.
5. The application shall handle service errors and rate limits.
6. The user shall be informed when information is transmitted to an external AI provider.
7. Only the information required for the requested operation should be transmitted.
8. Uploaded files and sensitive data shall not be transmitted automatically without a clearly defined and authorized feature.

AI provider retention and data-processing practices shall be evaluated before deployment.

## 11. Cost and Performance Controls

AI usage may introduce external costs and additional latency.

The integration should therefore support:

* Explicit AI activation.
* Request timeouts.
* Error handling.
* Reasonable request-size limits.
* Token or usage monitoring where supported.
* Caching for suitable non-sensitive requests.
* Clear handling of provider rate limits.
* Separation between AI failures and calculation-engine failures.

Repeated requests shall not trigger unnecessary external calls when an appropriate cached result can be reused safely.

Caching shall respect changes in inputs, model versions, dataset versions, and other calculation dependencies.

## 12. AI Response Requirements

AI-generated scientific explanations should be:

* Clear.
* Technically accurate.
* Consistent with the calculation result.
* Explicit about assumptions.
* Transparent about missing information.
* Appropriate to the user's technical level.
* Careful about claims that exceed available evidence.

For engineering calculations, the response should normally identify:

1. The calculation performed.
2. The result and unit.
3. The governing equation or model.
4. The most important assumptions.
5. Relevant warnings or limitations.
6. The next verification step when required.

The AI shall distinguish between an established result, a model-dependent interpretation, and a hypothesis requiring further investigation.

## 13. Metallurgical Research Assistance

ThermoForge is intended to support future metallurgical thermodynamics and iron oxide reduction analysis.

The AI layer may eventually assist with:

* Identifying possible reduction reactions.
* Checking the information required for a thermodynamic calculation.
* Explaining Gibbs energy and equilibrium relationships.
* Comparing supported reaction conditions.
* Interpreting oxygen potential.
* Identifying missing temperature-dependent properties.
* Organizing mass and energy balance inputs.
* Explaining limitations of a solar thermochemical process model.

### 13.1 Reaction Formulation

The AI may propose candidate reactions for review.

Every reaction selected for calculation must pass chemical balancing and species validation.

A proposed reaction shall not be considered an established process pathway solely because the AI generated it.

### 13.2 Data Requirements

Before executing a thermodynamic analysis, the system shall identify the properties and reference states required by the selected model.

If reliable data are unavailable, the analysis shall remain incomplete or proceed only under an explicitly disclosed and approved illustrative assumption.

### 13.3 Thermodynamic Versus Process Feasibility

The AI shall distinguish among:

* Thermodynamic driving force.
* Chemical equilibrium.
* Reaction kinetics.
* Heat-transfer requirements.
* Solar energy collection.
* Thermal losses.
* Material durability.
* Cycle regeneration.
* Process economics.

These are related but distinct aspects of engineering feasibility.

A favorable Gibbs energy result does not independently establish the technical or economic feasibility of solar thermochemical iron production.

## 14. AI Evaluation

AI features shall be evaluated using defined test cases.

Potential evaluation categories include:

* Input extraction accuracy.
* Missing-information detection.
* Correct calculator selection.
* Structured request validity.
* Appropriate tool selection.
* Consistency with returned numerical results.
* Correct explanation of model limitations.
* Resistance to unsupported scientific claims.
* Clear handling of unavailable data.
* Appropriate behavior when a requested model is unsupported.

### 14.1 Evaluation Dataset

A future evaluation dataset should contain representative engineering questions with expected interpretations, required inputs, and acceptable response characteristics.

Test cases should include ambiguous, incomplete, unsupported, and potentially misleading requests.

Evaluation examples should be versioned to support regression testing of AI behavior.

### 14.2 Numerical Accuracy

Numerical accuracy shall be assessed through the deterministic calculation engine, not solely through the fluency of AI-generated answers.

AI evaluation shall separately assess whether explanations accurately reflect the numerical results and their limitations.

## 15. Failure Handling

The application shall distinguish among:

* AI provider unavailable.
* AI request rejected.
* AI response malformed.
* Structured input invalid.
* Required scientific data missing.
* Calculation model unsupported.
* Calculation engine failure.
* Result verification failure.

An AI failure shall not silently produce a fabricated numerical result.

Where possible, the user should still be able to use deterministic calculators without AI assistance.

## 16. MVP Scope

The initial MVP shall prioritize deterministic scientific calculations.

AI integration is optional for the first working release.

If AI is introduced during the MVP, its scope should be limited to:

1. Interpreting supported calculation requests.
2. Identifying missing inputs.
3. Helping users understand documented equations.
4. Explaining successfully completed calculations.
5. Reporting model assumptions and limitations.

The first release shall not depend on AI for core numerical calculations.

Automated literature research, autonomous experimentation, unrestricted code execution, and advanced research agents are outside the initial AI scope.

## 17. Acceptance Criteria

The AI integration shall be considered ready for its intended release when:

1. AI responsibilities are separated from numerical computation.
2. AI requests are validated before execution.
3. Unsupported calculations are identified explicitly.
4. Missing scientific data are not silently fabricated.
5. Numerical results originate from the calculation engine.
6. Explanations remain consistent with structured results.
7. Model assumptions and relevant limitations are communicated.
8. AI service failures do not disable unrelated deterministic calculators.
9. Credentials are handled securely when an external service is used.
10. AI behavior is evaluated using documented test cases.
11. The system distinguishes scientific interpretation from verified calculation results.

---

**End of Document**
