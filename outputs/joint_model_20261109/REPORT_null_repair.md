# Same-seed strict-null sampler repair

The 12 original seeds with R-hat above 1.05 are assigned to a repair with 3,000 warmup and 6,000 retained samples per chain. For repairs available here, the source layout, zero effect, prior, and seed match the original. Original usable results are retained.

Repairs returned: 8/12. Usable results: 76/80.

| Taxon | Curve | Usable | 90% intervals covering zero | Mean signed error | Status |
|---|---|---:|---:|---:|---|
| pur | rw | 17/20 | 15/17 | +0.008 | zero-coverage check fails |
| pur | piecewise | 19/20 | 19/19 | +0.017 | limited check passes |
| red | rw | 20/20 | 19/20 | +0.005 | limited check passes |
| red | piecewise | 20/20 | 20/20 | +0.005 | limited check passes |

This is an ordinary-history, density-only negative-binomial check. It does not validate the count or biomass observation models, station slopes, continuing pretrends, or the linked fit.

Per-seed results: `outputs/joint_model_20261109/validation/null_parallel_repaired_trial.csv`.
