# Unit Reference Traceability

**Document ID:** TF-URT-001
**Project Name:** ThermoForge
**Version:** 0.1.0
**Status:** Initial Reference Mapping
**Last Updated:** November 17, 2026

## 1. Purpose

This document records the external references, numerical
relationships, exactness classifications, and verification
evidence used by the ThermoForge Unit Converter.

Its purpose is to establish traceability between implemented
conversion factors and recognized metrological references.

This document distinguishes external numerical reference tests
from internal round-trip consistency tests.

## 2. Primary References

### 2.1 BIPM SI Brochure

Bureau International des Poids et Mesures (BIPM).
The International System of Units (SI).
9th edition, Version 4.01, June 2026.

Official reference:
https://www.bipm.org/en/si-brochure-9

Primary use:
- SI unit definitions.
- SI prefixes.
- Relationships between SI units.
- Kelvin and Celsius temperature relationships.
- Relationships between SI and accepted non-SI units.

### 2.2 NIST SP 811

National Institute of Standards and Technology.
NIST Special Publication 811.
Guide for the Use of the International System of Units (SI).
Appendix B, Conversion Factors.

Official reference:
https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9

Primary use:
- Conversion factors.
- Pressure relationships.
- Temperature conversion.
- Temperature intervals.
- Exactness classification of published conversion factors.

### 2.3 NIST Handbook 44

National Institute of Standards and Technology.
NIST Handbook 44-2026.
Appendix C, General Tables of Units of Measurement. Subsection: Conversion Equations for Units of Temperature (Exact), p. C-20.

Official reference:
https://doi.org/10.6028/NIST.HB.44-2026

Primary use:
- Exact Fahrenheit-Celsius temperature equations.
- Temperature interval relationships derived from exact scale equations.

## 3. Numerical Reference Cases

The following cases are implemented in
`test/test_units_reference.py`.

| ID | Conversion | Expected Value | Reference | Exactness Basis | Verification Method | Audit Status |
|---|---|---:|---|---|---|---|
| UR-001 | 1 km to m | 1000 | BIPM, SI prefixes | Exact SI prefix | Direct SI prefix factor comparison | Verified |
| UR-002 | 1 um to m | 1e-6 | BIPM, SI prefixes | Exact SI prefix | Direct SI prefix factor comparison | Verified |
| UR-003 | 1 tonne to kg | 1000 | BIPM SI Brochure 9th ed., Table 8 | Exact defined relationship | Direct source comparison | Verified |
| UR-004 | 1 h to s | 3600 | BIPM SI Brochure 9th ed., Table 8 | Exact defined relationship | Direct source comparison | Verified |
| UR-005 | 1 atm to Pa | 101325 | NIST Appendix B | Explicitly stated exact | Direct source comparison | Verified |
| UR-006 | 1 MPa to Pa | 1000000 | BIPM, SI prefixes | Exact SI prefix | Direct SI prefix factor comparison | Verified |
| UR-007 | 1 bar to Pa | 100000 | BIPM SI Brochure 9th ed., Table 8 | Exact defined relationship | Direct source comparison | Verified |
| UR-008 | 1 kJ to J | 1000 | BIPM, SI prefixes | Exact SI prefix | Direct SI prefix factor comparison | Verified |
| UR-009 | 1 MJ to J | 1000000 | BIPM, SI prefixes | Exact SI prefix | Direct SI prefix factor comparison | Verified |
| UR-010 | 1 MW to W | 1000000 | BIPM, SI prefixes | Exact SI prefix | Direct SI prefix factor comparison | Verified |
| UR-011 | 0 degC to K | 273.15 | BIPM SI Brochure 9th ed., Section 2.3.1, p. 129 | Exact defined relationship | Direct comparison with Celsius definition | Verified |
| UR-012 | 212 degF to degC | 100 | NIST SP 811, Appendix B.9, Temperature | Exact scale relationship | Direct comparison with Fahrenheit conversion equation | Verified |
| UR-013 | 32 degF to degC | 0 | NIST SP 811, Appendix B.9, Temperature | Exact scale relationship | Direct comparison with Fahrenheit conversion equation | Verified |
| UR-014 | 273.15 K to degC | 0 | BIPM SI Brochure 9th ed., Section 2.3.1, p. 129 | Exact defined relationship | Direct comparison with Celsius definition | Verified |
| UR-015 | 1 delta_degC to delta_degF | 1.8 | NIST Handbook 44-2026, Appendix C, Conversion Equations for Units of Temperature, p. C-20 | Exact Fahrenheit-Celsius scale relationship | Exact temperature equation and interval derivation | Verified |
| UR-016 | 1 delta_degF to delta_K | 5/9 | NIST Handbook 44-2026, Appendix C, Conversion Equations for Units of Temperature, p. C-20 | Exact reciprocal scale ratio, 5/9 | Exact temperature equation and reciprocal interval ratio | Verified |
| UR-017 | 100 delta_degC to delta_K | 100 | BIPM SI Brochure 9th ed., Section 2.3.1, p. 129 | Exact Celsius-Kelvin interval equivalence | Direct comparison with Celsius interval definition | Verified |

## 4. Exactness and Numerical Tolerance

The listed reference relationships are based on defined unit
relationships, SI prefixes, or published conversion factors.

Exactness shall be distinguished from numerical representation
in binary floating-point arithmetic.

The test suite currently applies:

- Relative tolerance: 1e-12
- Absolute tolerance: 1e-12

These tolerances define test acceptance criteria. They do not
represent the overall scientific accuracy of ThermoForge.

The source-level review for the 17 listed numerical reference
cases has been completed against the cited BIPM and NIST
relationships.

The Verified status applies only to the individual reference
cases documented in Section 3. It does not imply complete
reference coverage of every registered conversion pair.

## 5. Round-Trip Verification

The test suite additionally contains:

- 4 explicit absolute-temperature round-trip cases.
- 102 round-trip cases across registered compatible unit pairs.
- 9 temperature-difference round-trip cases.

These tests evaluate numerical consistency and reversibility.

They are not independent external numerical reference cases.

## 6. Verification Limitations

The current evidence does not establish:

- Experimental validation of physical measurement systems.
- Scientific validation of all engineering calculations.
- Complete independent reference coverage of every conversion pair.
- Measurement uncertainty of physical instruments.
- Accuracy beyond the defined numerical test tolerances.

## 7. Outstanding Work

1. Improve source-location precision for entries that currently
   cite general references, particularly SI prefix relationships.
2. Add independent reference cases for additional registered units.
3. Maintain traceability when new units are introduced.
4. Reassess verification status whenever the reference dataset
   or conversion implementation changes.

## 8. Verification Status

**Current status: Partially Verified**

The implementation has functional regression tests,
17 individually reviewed external numerical reference cases,
and systematic round-trip consistency tests.

Source-level review is complete for the listed reference cases.
Overall verification remains partial because independent
reference coverage does not yet include every registered
conversion pair.
