# Held-out urchin count prediction

The three observation models use identical held-out survey units for each taxon and split. Scores are paired unit by unit; the 90% comparison ranges resample whole source cells. A positive score gain means the first model assigned more probability to the observed counts. These units share a surveyed cell with training units, so this tests count measurement rather than transfer to a new site or year.

Status: **all 24 full fits available**.

| Taxon | Curve | Split | Candidate minus hurdle, mean log score (90% cell-bootstrap range) | Candidate minus NB |
|---|---|---:|---:|---:|
| pur | rw | 101 | +0.037 [+0.026, +0.051] | +0.093 [+0.075, +0.114] |
| pur | rw | 102 | +0.032 [+0.018, +0.043] | +0.082 [+0.063, +0.101] |
| pur | pw | 101 | +0.037 [+0.025, +0.050] | +0.093 [+0.074, +0.113] |
| pur | pw | 102 | +0.032 [+0.017, +0.043] | +0.084 [+0.064, +0.102] |
| red | rw | 101 | +0.027 [+0.016, +0.038] | +0.058 [+0.041, +0.075] |
| red | rw | 102 | +0.043 [+0.028, +0.059] | +0.084 [+0.064, +0.104] |
| red | pw | 101 | +0.026 [+0.016, +0.038] | +0.058 [+0.041, +0.075] |
| red | pw | 102 | +0.044 [+0.030, +0.061] | +0.084 [+0.063, +0.104] |

Program-specific score gains and held-out coverage are in the CSV. Model selection also requires the complete observed-unit predictive checks and known-zero calibration; a higher score alone cannot establish a valid protection effect.

Detail: `outputs/joint_model_20261109/validation/count_holdout_trial.csv`. Rebuild with `python3 code/joint_model/report_count_holdout.py`.
