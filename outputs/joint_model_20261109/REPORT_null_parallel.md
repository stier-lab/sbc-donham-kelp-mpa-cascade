# Provisional known-zero count simulations

The source generator sets the protection effect to zero on the retained 14,429-unit layout. These are density-only negative-binomial fits under ordinary station histories. They do not test the mass model, alternative count likelihoods, station slopes or continuing pretrends.

The same 12 seeds that failed the original convergence screen were rerun with longer chains; 12 repaired results replace their original estimates below, while both files remain saved.

Status: **80 of 80 results available**. A run is usable at R-hat ≤ 1.05 and divergences ≤ 1% of post-warmup draws. Unusable seeds remain in the CSV.

| Taxon | Curve | Usable / 20 | 90% intervals covering zero | Mean signed error | Mean interval width | Status |
|---|---|---:|---:|---:|---:|---|
| pur | rw | 20/20 | 18/20 | +0.023 | 1.109 | passes this limited check |
| pur | piecewise | 20/20 | 20/20 | +0.021 | 0.875 | passes this limited check |
| red | rw | 20/20 | 19/20 | +0.005 | 1.120 | passes this limited check |
| red | piecewise | 20/20 | 20/20 | +0.005 | 0.871 | passes this limited check |

The original 12 numerical failures had R-hat above 1.05. The repaired runs keep their simulation seeds and recorded truth; the generator did not save a source-data checksum, so source identity beyond those fields cannot be independently verified. Coverage is reported among usable runs only and must not be treated as a full null gate.

Per-seed results: `outputs/joint_model_20261109/validation/null_parallel_trial.csv`. Rebuild with `python3 code/joint_model/report_null_parallel.py`.
