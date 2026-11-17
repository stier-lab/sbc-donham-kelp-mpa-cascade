# Urchin count observation-model trial

Both models use the same retained survey units, sites, years and curve priors. The observed diagnostic statistics are checked against the independent source-unit audit before interpreting this table. This is review work; no paper result is replaced.

The negative-binomial E10 is a change in expected count density. In the hurdle model, E10 changes the latent positive-count intensity; its expected observed count also depends on the zero probability and truncation. The two E10 columns below are therefore not yet the same biological quantity. A model-based observed-count bridge is needed before comparing their effects.

| Taxon | Curve | Model | Units | R-hat | Minimum effective sample | Divergences | Ten-year model-intensity change, log scale | Predictive misses of 9 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| pur | rw | nb | 14429 | 1.004 | 1272 | 0 | -0.93 [-1.81, +0.00] | 7 |
| pur | rw | hurdle | 14429 | 1.004 | 1236 | 0 | -0.78 [-1.57, +0.09] | 5 |
| pur | pw | nb | 14429 | 1.002 | 1738 | 0 | -0.29 [-1.00, +0.35] | 8 |
| pur | pw | hurdle | 14429 | 1.004 | 1503 | 0 | -0.26 [-0.90, +0.32] | 4 |
| red | rw | nb | 14429 | 1.013 | 799 | 0 | -0.63 [-1.22, -0.06] | 6 |
| red | rw | hurdle | 14429 | 1.004 | 1130 | 0 | -0.53 [-1.03, -0.02] | 4 |
| red | pw | nb | 14429 | 1.008 | 947 | 0 | -0.28 [-0.78, +0.20] | 6 |
| red | pw | hurdle | 14429 | 1.011 | 828 | 0 | -0.23 [-0.67, +0.17] | 4 |

Status: **all eight fits available**.

A lower miss count alone does not establish a usable model. Check each program's zero share, count tail and within-zone repeat-survey mixture, plus held-out prediction and known-zero calibration. Convergence and both curve priors must pass before any biological claim changes.

Machine-readable summary and per-program diagnostic: `validation/count_trial_summary.csv` and `validation/count_trial_detail.csv`. Source-statistic gate: `code/joint_model/check_count_ppc_source.py`.

Across both taxa, three programs and two curve priors, the hurdle model misses 0 of 12 empty-unit checks but 12 of 12 upper-tail checks. Observed upper tails are below the model's replicated 90% range in 12 of 12 cases. Thus the hurdle repairs zero frequency but leaves a consistent count-spread mismatch. The within-visit conditional-variance audit identifies high-count overdispersion as a candidate source (`REPORT_urchin_dispersion.md`). No count likelihood is adopted from this comparison.

