# Urchin mass predictions by sample size

Each entry compares an observed summary of log group-mean mass with the 90% range of values replicated from the fitted model. A stratum appears only when it has at least 20 groups. Group sizes are one measured animal, two to nine, and ten or more. The fits use the same retained sites and the original Gamma mean-mass likelihood; the code added diagnostics, not a new estimate.

| Taxon | Program | Measured animals per group | Checks outside 90% range | Observed lower tail vs model |
|---|---|---|---:|---|
| Purple urchin | KFM | n10plus | 0 of 3 | 1.08 vs 1.01 to 1.19 (inside) |
| Purple urchin | LTER | n1 | 2 of 3 | 1.75 vs -3.81 to -1.50 (above) |
| Purple urchin | LTER | n2to9 | 2 of 3 | 1.79 vs 0.62 to 1.18 (above) |
| Purple urchin | LTER | n10plus | 1 of 3 | 2.01 vs 1.97 to 2.20 (inside) |
| Purple urchin | PISCO | n1 | 2 of 3 | 2.01 vs -1.22 to 1.04 (above) |
| Purple urchin | PISCO | n2to9 | 3 of 3 | 2.84 vs 1.85 to 2.45 (above) |
| Purple urchin | PISCO | n10plus | 0 of 3 | 2.75 vs 2.69 to 2.87 (inside) |
| Red urchin | KFM | n10plus | 0 of 3 | 2.89 vs 2.87 to 3.06 (inside) |
| Red urchin | LTER | n1 | 3 of 3 | 1.94 vs -1.72 to 0.68 (above) |
| Red urchin | LTER | n2to9 | 2 of 3 | 2.94 vs 2.12 to 2.94 (inside) |
| Red urchin | LTER | n10plus | 3 of 3 | 2.71 vs 3.36 to 4.09 (below) |
| Red urchin | PISCO | n1 | 1 of 3 | 3.21 vs 2.16 to 3.65 (inside) |
| Red urchin | PISCO | n2to9 | 2 of 3 | 4.53 vs 4.17 to 4.49 (above) |
| Red urchin | PISCO | n10plus | 0 of 3 | 4.47 vs 4.46 to 4.65 (inside) |

Convergence before interpretation: Purple urchin R-hat 1.004, minimum effective sample 1361, divergences 0; Red urchin R-hat 1.004, minimum effective sample 1218, divergences 0.

If failures concentrate in single-animal groups, inspect the observation distribution and the recorded size threshold. If they persist among groups of ten or more, inspect latent station/year variation and what LTER group means represent. Do not choose a size model from the protection estimate.

Detail: `outputs/joint_model_20261109/validation/mass_strata_detail.csv`. Rebuild with `python3 code/joint_model/report_mass_strata.py`.
