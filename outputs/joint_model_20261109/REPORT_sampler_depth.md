# NUTS tree-depth screen

The saved fit files record each chain's **rounded mean** leapfrog steps. The ceiling for depth 10 is 1,023. A mean rounded to that ceiling indicates near-saturation, but the saved summaries do not give an exact per-transition hit rate.

In the ten original density-plus-mass fits, 8 have all four chain means at the rounded ceiling and 10 have at least one chain there. R-hat and effective sample size do not by themselves rule out this geometry problem.

| Taxon | Curve | Chain mean steps | Divergences | Worst R-hat | Minimum effective sample |
|---|---|---|---:|---:|---:|
| kelp | pw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.004 | 1197 |
| kelp | rw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.002 | 1474 |
| lob | pw | 1023.0,1023.0,1023.0,1023.0 | 1 | 1.001 | 3124 |
| lob | rw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.002 | 2696 |
| pur | pw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.002 | 1626 |
| pur | rw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.004 | 1341 |
| red | pw | 1023.0,511.0,1022.0,1023.0 | 0 | 1.005 | 1171 |
| red | rw | 1023.0,1009.0,542.0,1016.0 | 0 | 1.004 | 1448 |
| shp | pw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.001 | 2505 |
| shp | rw | 1023.0,1023.0,1023.0,1023.0 | 0 | 1.002 | 2144 |

Before a replacement analysis is adopted, save transition-level depth diagnostics on an identical-data refit, then check whether a deeper tree or reparameterization changes inference. This screen alone does not show bias in the current estimates.

All full-fit rows: `outputs/joint_model_20261109/validation/sampler_depth_audit.csv`. Rebuild with `python3 code/joint_model/audit_sampler_depth.py`.
