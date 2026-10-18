# ThermoForge Data Dictionary

**Document ID:** TF-DATA-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Data Specification
**Last Updated:** October 2026

## 1. Purpose

This document defines the data structures, field definitions, units, metadata, and data management conventions used by ThermoForge.

Its purpose is to establish a consistent and traceable representation of thermodynamic properties, chemical species, materials, reactions, and calculation results.

The data model shall support the initial calculators while allowing future expansion into chemical reaction thermodynamics, equilibrium calculations, iron oxide reduction, and solar thermochemical analysis.

This document defines the intended data structure. It does not imply that a thermodynamic database has already been populated or validated.

## 2. Data Management Principles

ThermoForge shall follow these principles.

### 2.1 Traceability

Each reference property shall be associated with a source or explicitly identified as user-provided, illustrative, or unverified.

### 2.2 Unit Consistency

Every numerical property shall have an explicitly defined unit.

Unitless values shall be identified as dimensionless rather than left ambiguous.

### 2.3 Phase Awareness

Thermodynamic properties may depend on the physical phase and material state.

Properties for solids, liquids, gases, and aqueous species shall not be treated as interchangeable.

### 2.4 Temperature Applicability

Temperature-dependent properties shall include their applicable temperature range when this information is available.

The system shall not silently extrapolate properties beyond their documented range.

### 2.5 Standard-State Awareness

Properties defined relative to standard states shall identify the relevant standard-state convention where applicable.

Standard pressure, activity conventions, and reference temperatures shall not be assumed to be interchangeable across all datasets.

### 2.6 Separation of Data and Code

Thermodynamic reference data shall be stored separately from the functions that perform calculations.

This separation shall make it possible to update data without unnecessarily rewriting calculation logic.

### 2.7 No Fabricated Reference Data

Missing values shall remain explicitly missing.

ThermoForge shall not invent material properties, source references, or validation records to complete a dataset.

## 3. Data Categories

The initial data architecture shall support the following categories:

1. Physical constants.
2. Chemical species.
3. Material properties.
4. Temperature-dependent property models.
5. Chemical reactions.
6. Reaction thermodynamic properties.
7. Data sources and references.
8. Data validation records.
9. Calculation results.

Each category shall have a clearly defined purpose.

## 4. Physical Constants

Physical constants shall be maintained in a centralized location.

### 4.1 Proposed Fields

| Field       | Type   | Description            |
| ----------- | ------ | ---------------------- |
| constant_id | String | Unique identifier      |
| name        | String | Constant name          |
| symbol      | String | Scientific symbol      |
| value       | Number | Numerical value        |
| unit        | String | Unit                   |
| source_id   | String | Reference identifier   |
| notes       | String | Additional information |

### 4.2 Initial Constant

The universal gas constant shall be represented using a consistent SI molar convention:

* Constant ID: `R_UNIVERSAL`
* Name: Universal gas constant
* Symbol: R
* Value: 8.31446261815324
* Unit: J/(mol·K)

The implementation shall use a single authoritative definition for this constant.

Other constants shall be added when required by implemented models.

## 5. Chemical Species

A chemical species is an identifiable chemical entity used in thermodynamic calculations.

Examples include elemental iron, oxygen gas, hematite, magnetite, and water vapor.

### 5.1 Proposed Fields

| Field           | Type    | Required    | Description                                |
| --------------- | ------- | ----------- | ------------------------------------------ |
| species_id      | String  | Yes         | Unique internal identifier                 |
| name            | String  | Yes         | Common or scientific name                  |
| formula         | String  | Yes         | Chemical formula                           |
| phase           | String  | Yes         | Physical phase or explicitly defined state |
| molar_mass      | Number  | Recommended | Molar mass                                 |
| molar_mass_unit | String  | Conditional | Unit of molar mass                         |
| charge          | Integer | Conditional | Electrical charge where applicable         |
| reference_id    | String  | Conditional | Supporting reference                       |
| notes           | String  | No          | Additional information                     |

### 5.2 Identifier Convention

Species identifiers should be stable, unique, and independent of display names.

Illustrative identifiers:

* `FE_SOLID`
* `O2_GAS`
* `FE2O3_SOLID`
* `FE3O4_SOLID`
* `H2O_GAS`

These identifiers are examples of internal naming conventions. They do not themselves establish that associated thermodynamic properties are available or verified.

### 5.3 Phase Representation

The phase field shall distinguish the physical states required by supported models.

Initial phase labels may include:

* `solid`
* `liquid`
* `gas`
* `aqueous`

Additional phase or state information shall be introduced when a model requires it.

For non-stoichiometric solids, solid solutions, or composition-dependent phases, a simple species identifier may be insufficient. Such systems shall receive an explicit model representation.

## 6. Material Properties

Material properties describe physical or thermodynamic characteristics associated with a defined material, species, phase, and state.

### 6.1 Proposed Fields

| Field             | Type   | Description                            |
| ----------------- | ------ | -------------------------------------- |
| property_id       | String | Unique property identifier             |
| species_id        | String | Associated species                     |
| property_name     | String | Property name                          |
| value             | Number | Numerical value where applicable       |
| unit              | String | Property unit                          |
| temperature       | Number | Reference temperature where applicable |
| temperature_unit  | String | Temperature unit                       |
| pressure          | Number | Reference pressure where applicable    |
| pressure_unit     | String | Pressure unit                          |
| phase             | String | Associated phase                       |
| source_id         | String | Data source                            |
| validation_status | String | Verification status                    |
| notes             | String | Additional information                 |

### 6.2 Supported Property Categories

Potential property categories include:

* Molar mass.
* Specific heat capacity.
* Molar heat capacity.
* Standard molar enthalpy.
* Standard molar entropy.
* Standard molar Gibbs energy.
* Density.
* Thermal conductivity.
* Other properties introduced by documented models.

Not every property is required for every species.

The database shall distinguish between an unavailable property and a physically meaningful value of zero.

## 7. Temperature-Dependent Property Models

Some thermodynamic properties vary with temperature and cannot be represented accurately by a single constant over a broad range.

ThermoForge shall support explicit property models where required.

### 7.1 Proposed Fields

| Field             | Type   | Description                              |
| ----------------- | ------ | ---------------------------------------- |
| model_id          | String | Unique property-model identifier         |
| species_id        | String | Associated species                       |
| property_name     | String | Property represented                     |
| equation_form     | String | Model equation or model family           |
| coefficients      | Object | Model coefficients and their definitions |
| coefficient_units | Object | Units associated with coefficients       |
| temperature_min   | Number | Minimum applicable temperature           |
| temperature_max   | Number | Maximum applicable temperature           |
| temperature_unit  | String | Temperature unit                         |
| phase             | String | Applicable phase                         |
| reference_id      | String | Supporting source                        |
| validation_status | String | Verification status                      |
| notes             | String | Additional information                   |

### 7.2 Model Requirements

A temperature-dependent model shall define:

* The governing equation.
* The meaning of every coefficient.
* The units of coefficients and output.
* The applicable temperature range.
* The associated phase.
* The source of the equation and coefficients.
* The numerical method used for integration, if applicable.

The application shall not assume that two property models with different equation forms or units can be substituted without conversion and verification.

## 8. Chemical Reactions

Chemical reactions shall be stored independently from individual species properties.

### 8.1 Proposed Reaction Fields

| Field              | Type   | Description                           |
| ------------------ | ------ | ------------------------------------- |
| reaction_id        | String | Unique reaction identifier            |
| reaction_name      | String | Descriptive reaction name             |
| equation_display   | String | Human-readable equation               |
| reactants          | Array  | Reactant species and coefficients     |
| products           | Array  | Product species and coefficients      |
| reaction_direction | String | Defined forward reaction direction    |
| reference_id       | String | Supporting reference where applicable |
| validation_status  | String | Verification status                   |
| notes              | String | Additional information                |

### 8.2 Stoichiometric Representation

Each reactant or product entry shall identify:

* Species identifier.
* Stoichiometric coefficient.
* Role as reactant or product.

The internal representation shall use a consistent coefficient convention.

For thermodynamic reaction calculations, reactant coefficients shall contribute negatively and product coefficients positively when constructing stoichiometric sums.

The human-readable equation shall preserve the declared reaction direction.

### 8.3 Reaction Balancing

Supported reactions shall be checked for elemental conservation.

Charge conservation shall also be checked when charged species are supported.

A balanced reaction does not automatically imply thermodynamic feasibility.

## 9. Reaction Thermodynamic Properties

Reaction thermodynamic properties may be stored directly or calculated from species properties.

### 9.1 Proposed Fields

| Field                | Type   | Description                        |
| -------------------- | ------ | ---------------------------------- |
| reaction_property_id | String | Unique identifier                  |
| reaction_id          | String | Associated reaction                |
| property_name        | String | Thermodynamic property             |
| value                | Number | Numerical value                    |
| unit                 | String | Property unit                      |
| temperature          | Number | Applicable temperature             |
| pressure             | Number | Applicable pressure where relevant |
| standard_state       | String | Standard-state convention          |
| source_id            | String | Supporting reference               |
| validation_status    | String | Verification status                |
| notes                | String | Additional information             |

### 9.2 Calculated Versus Referenced Properties

ThermoForge shall distinguish between:

1. A property directly obtained from a reference.
2. A property calculated from species-level properties.
3. A property supplied by a user.
4. A property used only for illustration or testing.

The origin of a calculated property shall be traceable to the inputs and model used to obtain it.

## 10. Data Sources and References

All reference data should be linked to source metadata.

### 10.1 Proposed Fields

| Field            | Type    | Description                          |
| ---------------- | ------- | ------------------------------------ |
| source_id        | String  | Unique reference identifier          |
| authors          | String  | Author or organization               |
| title            | String  | Publication or dataset title         |
| publication_year | Integer | Publication year                     |
| publisher        | String  | Publisher or issuing organization    |
| doi              | String  | DOI where available                  |
| url              | String  | Source URL where available           |
| accessed_date    | String  | Retrieval date for online material   |
| notes            | String  | Additional bibliographic information |

### 10.2 Source Quality

Sources shall be evaluated according to their relevance and reliability.

Preferred sources may include:

* Peer-reviewed scientific publications.
* Established thermodynamic databases.
* Authoritative handbooks.
* Government or recognized scientific institutions.
* Primary experimental studies.
* Validated reference datasets.

A source shall not be considered authoritative solely because it is widely cited or easily accessible.

The selected source must be suitable for the specific property, phase, temperature range, and standard-state convention.

## 11. Data Validation Status

Each reference dataset shall have a clearly defined status.

Suggested statuses:

| Status                    | Meaning                                                            |
| ------------------------- | ------------------------------------------------------------------ |
| `unverified`              | Data have not yet been independently checked                       |
| `source_verified`         | The cited source and transcription have been checked               |
| `numerically_verified`    | The data or model have passed defined numerical checks             |
| `scientifically_reviewed` | The model and data have undergone an appropriate scientific review |
| `deprecated`              | The data should no longer be used for new calculations             |

These statuses describe different levels of review.

A source-verified value is not automatically experimentally validated.

A numerically verified equation is not automatically proven applicable to every material state or operating condition.

Deprecated data shall remain traceable where necessary for reproducibility but shall not be selected by default for new calculations.

## 12. Data Storage Formats

The initial implementation may use CSV and JSON files.

### 12.1 CSV

CSV may be used for tabular records with a consistent schema, such as:

* Physical constants.
* Species metadata.
* Fixed property values.
* Bibliographic records.

### 12.2 JSON

JSON may be used for structured records containing nested objects or arrays, such as:

* Chemical reactions.
* Stoichiometric coefficients.
* Temperature-dependent property models.
* Model configuration.
* Structured metadata.

### 12.3 Storage Requirements

* Every dataset shall have a documented schema.
* Identifiers shall be unique within their defined category.
* Required fields shall be checked during data loading.
* Numerical values shall be checked for valid types and ranges.
* Units shall be explicit.
* Missing data shall not be silently replaced.
* Data updates shall preserve source information.
* Data format changes shall be documented.

## 13. Illustrative Data Examples

The following examples demonstrate the intended structure only.

They are not a populated or validated thermodynamic database.

### 13.1 Illustrative Species Record

{
"species_id": "FE3O4_SOLID",
"name": "Magnetite",
"formula": "Fe3O4",
"phase": "solid",
"molar_mass": null,
"molar_mass_unit": "kg/mol",
"reference_id": null,
"validation_status": "unverified",
"notes": "Illustrative schema record; reference properties have not been populated."
}

The null values indicate that the associated property or reference has not been supplied.

They must not be interpreted as zero.

### 13.2 Illustrative Reaction Record

{
"reaction_id": "RXN_EXAMPLE_001",
"reaction_name": "Illustrative reaction record",
"equation_display": "A + B -> C",
"reactants": [
{
"species_id": "SPECIES_A",
"coefficient": 1
},
{
"species_id": "SPECIES_B",
"coefficient": 1
}
],
"products": [
{
"species_id": "SPECIES_C",
"coefficient": 1
}
],
"reaction_direction": "reactants_to_products",
"reference_id": null,
"validation_status": "unverified",
"notes": "Illustrative structure; this is not a validated chemical reaction dataset."
}

This record demonstrates the schema only. The species identifiers are placeholders.

A production reaction record shall reference actual supported species and undergo chemical balancing checks.

## 14. Data Loading and Integrity

The data-loading component shall verify records before making them available to the calculation engine.

Checks shall include:

* Required fields.
* Valid data types.
* Unique identifiers.
* Recognized unit definitions.
* Valid references to species and reactions.
* Consistent stoichiometric coefficient formats.
* Valid temperature ranges.
* Supported property-model definitions.
* Applicable validation status.

Invalid records shall produce clear errors.

The application shall not silently discard invalid records or continue with a misleading partial dataset.

## 15. Data Versioning

Thermodynamic datasets may change as improved measurements, revised correlations, or new references become available.

Each managed dataset should therefore include version information.

Where appropriate, records should retain:

* Dataset version.
* Data source.
* Retrieval date.
* Modification history.
* Validation status.
* Applicable model version.

When a calculation depends on a dataset, its result should retain enough information to identify the dataset version used.

This is necessary for reproducibility when data are updated in future releases.

## 16. Future Data Expansion

The data architecture shall support future additions, including:

* Iron oxide thermodynamic properties.
* Hydrogen and carbon monoxide reaction systems.
* Gas-phase species.
* Solid-phase materials.
* Temperature-dependent heat capacities.
* Reaction enthalpy and entropy.
* Standard Gibbs energy functions.
* Oxygen potential relationships.
* Non-stoichiometric phases.
* Solar thermochemical reaction systems.

Advanced datasets shall only be added when their scientific definitions, sources, units, and applicability conditions can be documented.

## 17. Data Dictionary Acceptance Criteria

The data architecture shall be considered ready for initial implementation when:

1. Core entity types are defined.
2. Each entity has documented fields and meanings.
3. Units are explicit for numerical properties.
4. Species and reaction identifiers follow consistent conventions.
5. Reference metadata can be stored and retrieved.
6. Validation status is distinguishable from source provenance.
7. Missing values are represented explicitly.
8. Data-loading rules reject invalid records.
9. Dataset versions can be tracked where required.
10. The schema supports future metallurgical calculations without requiring every future dataset to be populated immediately.

---

**End of Document**
