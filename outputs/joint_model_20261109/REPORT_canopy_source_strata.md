# Source check for spring Landsat canopy

This uses the same 18 comparisons, polygon masks, January–June quarters and 75% pixel-coverage rule as the spring model. It shows where canopy absence and positive values occur before changing the observation model. A zero is a covered polygon-quarter with no detected canopy; an uncovered quarter is absent from the model input.

| Role | Period | Quarter | Observations | No canopy | Mean pixels observed | Positive log density, 5th to 95th percentile |
|---|---|---:|---:|---:|---:|---|
| protected | after | 1 | 242 | 14.9% | 99.8% | -6.62 to 0.04 |
| protected | after | 2 | 238 | 6.7% | 99.5% | -4.97 to 0.64 |
| protected | before | 1 | 384 | 19.8% | 99.5% | -6.60 to 0.05 |
| protected | before | 2 | 407 | 12.5% | 97.5% | -5.31 to 0.69 |
| reference | after | 1 | 407 | 18.7% | 100.0% | -7.41 to -0.38 |
| reference | after | 2 | 399 | 12.5% | 99.7% | -4.96 to 0.65 |
| reference | before | 1 | 644 | 24.5% | 99.7% | -6.14 to 0.12 |
| reference | before | 2 | 677 | 18.6% | 98.2% | -5.40 to 0.63 |

The linked CSV also splits observations by pixel coverage and by comparison. These are descriptive checks; unequal coverage or seasons would need an observation-model test on the same 18 comparisons, not a change to the cohort.

Detail: `outputs/joint_model_20261109/validation/canopy_source_strata.csv`. Rebuild with `python3 code/joint_model/diagnose_canopy_source.py`.
