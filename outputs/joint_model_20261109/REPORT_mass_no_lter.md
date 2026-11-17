# Urchin mass support without LTER size groups

All retained counts, including LTER, stay in the density likelihood. This trial removes only LTER's converted group-average lengths from the mass likelihood. KFM and PISCO size data remain. Both recovery-curve priors and two fixed 20% station-year size holdouts are checked.

Status: **all eight full fits available**.

| Taxon | Curve | Holdout seed | R-hat | Minimum effective sample | Divergences | Tree ceiling, chain range | KFM/PISCO size checks outside 90% | Held-out groups | Held-out 90% coverage | KFM / PISCO coverage |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| pur | rw | 101 | 1.004 | 1219 | 0 | 100.0%–100.0% | 5/12 | 171 | 0.94 | 0.93 / 0.95 |
| pur | rw | 102 | 1.004 | 1419 | 0 | 100.0%–100.0% | 5/12 | 196 | 0.95 | 0.95 / 0.94 |
| pur | pw | 101 | 1.004 | 1431 | 0 | 100.0%–100.0% | 5/12 | 171 | 0.94 | 0.93 / 0.96 |
| pur | pw | 102 | 1.005 | 1363 | 0 | 100.0%–100.0% | 5/12 | 196 | 0.96 | 0.97 / 0.96 |
| red | rw | 101 | 1.004 | 1444 | 0 | 100.0%–100.0% | 4/12 | 166 | 0.91 | 0.90 / 0.93 |
| red | rw | 102 | 1.004 | 1346 | 0 | 100.0%–100.0% | 4/12 | 190 | 0.93 | 0.93 / 0.93 |
| red | pw | 101 | 1.005 | 1353 | 0 | 98.8%–100.0% | 5/12 | 166 | 0.91 | 0.91 / 0.91 |
| red | pw | 102 | 1.004 | 1348 | 0 | 0.0%–100.0% | 4/12 | 190 | 0.94 | 0.94 / 0.94 |

At least three chains in each fit reach the tree-depth ceiling on more than 90% of transitions, so R-hat and effective sample size alone do not establish numerical stability. Report the lower-tail and spread checks by group size from the detail CSV. Held-out coverage and in-sample replication answer different questions; neither alone establishes biomass validity. This trial keeps the original negative-binomial count model, whose urchin count prediction is still under review. It does not license an LTER biomass claim.

Detail: `outputs/joint_model_20261109/validation/mass_no_lter_detail.csv`. Rebuild with `python3 code/joint_model/report_mass_support.py`.
