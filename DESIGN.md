# Design System for ThermoForge Lab

**Project** · ThermoForge / Calculation / ThermoForge Lab

## 1. Visual theme and atmosphere

Treat the screen as a laboratory notebook beside a set of instruments. Students can arrive through a course search, resume a saved project or start with one of 66 exercises in 17 subject areas. Selecting one changes its illustration, sample and calculated quantities together. The three numbers in the preview open the worked results. Keep sample data visibly marked **Data contoh** and reserve the project list for the signed-in student's work.

Use the bilingual boundary already visible in the app. English workspace names and URL slugs stay stable. Inside Lab, Indonesian labels describe actions, with standard engineering symbols and units alongside them. Use the account and theme controls in the host.

## 2. Color palette and roles

| Role | Dark | Light |
| --- | --- | --- |
| Work surface | Furnace charcoal #151413 | Warm paper #F2ECE3 |
| Data sheets | Warm graphite #1D1B18 | Ivory #FAF6F0 |
| Recessed headings | Oxide brown #24211D | Sand #F1E9DE |
| Primary text | Bone #EFEAE2 | Carbon #231F1B |
| Secondary text | Limestone #BDB4A9 | Umber #685F55 |
| Active module and next action | Polished copper #C99A70 | Aged copper #92623D |
| Hairline separators | Dark bronze #39332D | Pale clay #D9CEBF |

Use orange #EB5A14 for measured curves and a dashed blue line for comparison. Label both samples. Pair every warning with a symbol, a reason and an action. A mass discrepancy keeps its signed value and written explanation through to the report.

## 3. Typography rules

Set experiment and report headings in STIX Two Text at weight 600 with slightly tightened spacing (−0.4 px). Use Source Sans 3 for controls and 14 px body copy. Right-align numeric data with tabular figures and keep units in column headings. Reserve JetBrains Mono for short specimen identifiers and formula details. Display Indonesian decimal commas. Calculate with unrounded values.

## 4. Component styling

- **Module selector** · A slim copper edge and pressed state identify the active instrument. Render the actual laboratory object against a quiet 24 px engineering grid.
- **Data and controls** · Use subtly rounded 9 px inputs and buttons. Give the next step a solid copper surface, secondary controls an outline, and destructive actions an explicit confirmation. Keep a visible keyboard focus ring.
- **Results** · A thin outline links the chosen metric to its derivation. Show the formula, substituted observations and interpretation. Label unavailable percentiles in words and give the reason.
- **Depth** · Keep ordinary panels almost flat, with a 1 px border and a faint 2 px shadow. Reserve the deeper shadow and dimmed backdrop for dialogs.
- **Print** · Use dark type on white paper. Print the report alone with sample metadata, selected sections and mandatory validation notes.

## 5. Layout principles

Use the available workspace width. Keep 16 px between the instrument list and active sample, and 18 px between data and interpretation. Below 940 px narrow the instrument column. At 760 px and below, move the active group of two to five instruments above the sample. At 510 px and below, stack the illustration and controls, keeping the current step named. Wide data tables scroll inside their own bounds.

The workflow moves through project, readings, validation, analysis, comparison and report. A student may revisit any step. Validate before opening derived results, including direct step jumps. Keep the original sample separate from the comparison snapshot.


## 6. Course search, brand and samples

Use the copper anvil with a flame cutout as the common ThermoForge mark. The 48 px icon is the Streamlit favicon. Keep 16 and 32 px variants for small surfaces. Show the wordmark on sign-in, Overview and Lab. The Lab header uses its own compact WebP. Preserve text labels when the illustration is decorative. The gold-in-quartz image belongs to Au and the copper ingot to Cu. The two share the grade solver and have distinct input units. Use generated illustrations only in project selection and orientation. Render curves from readings.

Use soft, even lighting, moderate contrast and natural material colors. Retain detail in dark ore and reflective metals. Avoid sharpening halos, clipped highlights and excessive saturation. Limit display adjustments to decorative artwork and editorial photos. Preserve the original appearance of inspection evidence, charts and brand marks.

Keep each module’s example, input columns and CSV template together. Support the same name, topic and course code search in the library and project chooser. Preserve library filters when the chooser closes.

Show the 17 subject areas in three rows of up to six on wide desktops. Use five columns at intermediate widths. At 820 px or narrower, switch to a labeled subject selector above the instruments. Shorten the visible instrument labels and retain full accessible names. The comparison shows the parameter name above its three values. Use percentage points for recovery or mass yield differences. Label simulated work indices and distinguish sample data from measured readings. Retain the 80% intersections and signed mass-balance warnings in the comparison and report.


## 7. Experiment charts and reports

Keep readings orange and use dashed blue for a prediction, fitted line or reference sample. A second kinetic model uses a dotted teal line. Identify each series in the legend and the exported PNG. Show measured hardness at the corresponding time on a thermal trace. Keep calibration and Arrhenius points unconnected so the fitted slope remains easy to read. Include negative ranges for logarithms and temperatures.

Expose the elastic interval beside its results. Show a reason whenever the modulus or yield stress is unavailable. Keep group summaries, parameter units, source and interpretation limits in exports. Allow long column headings to wrap when printing wide A4 tables.


## 8. Process evidence

Display each dry stream with a source and destination. Scale the bars to the largest flow in the current project and repeat the quantities in text. Show both signs of a local imbalance, even if they cancel in the overall balance. Keep the original values in the report. Use labeled warnings for any result withheld outside its model range.

Keep generated instrument artwork in navigation. Only the original image attached by the user may appear as inspection evidence. Preserve the file caption, source and hypothesis in the report. Name the basis and the comparison sample whenever presenting per-tonne values or economic scenarios.


## 9. Specialized materials and quality

Each of the 12 additional instruments has its own transparent illustration and course entry. Place the methods link beside the required test conditions. Preserve those conditions when exporting a report. Use discrete positions for candidates, subgroups and cycles. In the X-bar chart, scale the vertical axis to include both limits and all observations, and repeat each signal in text. Mark each failing candidate in the alloy table. Withhold the maximum strength when no candidate qualifies. Label both bounds for the composite exercise.

## 10. Recorded observations

Keep the source, table or figure identifier and measurement basis with each R5 project. A warning belongs beside the affected observation and in the report. Compare only matching units, conditions and survey coordinates. Keep separate sources visible in comparisons.

For R6, left-align editable text in documentation tables and retain numeric alignment for measurements. Label incomplete entries and show the affected row in the result table. Show the selected units alongside conversions. Draw the specimen views and flow arrows from the chosen row, with the last row used in reports. Distinguish importing table contents from recording a local evidence digest. Ask for consent before selecting the evidence file.

Use two columns for saved R7 forms where space permits and a single column on mobile. Group each task in a fieldset with a numbered legend. Show the full chosen principle on narrow screens. Keep original entry numbers when filtering or ordering follow-up items. Link each edit action back to its source field. Use text alongside status colors, and explain whether the chart counts filled fields, time or output ratios. Never infer a grade from beliefs, conduct or physical ability.

On the plate map the number is final thickness in millimetres. Copper intensity represents loss relative to that map's maximum. Gray marks changes inside the measurement bound, teal marks increases and a dash marks an unmeasured location. A click or keyboard focus reveals both readings, location and signed difference. The corresponding chart uses points without connecting lines across gaps. Include the complete grid and legend in print.
