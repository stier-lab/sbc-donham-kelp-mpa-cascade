# Lobster tree-depth diagnostic

The same lobster cohort and independent-increment density-plus-mass model are fitted at tree depths 10 and 11 from one code snapshot. This checks sampler geometry; it does not validate the count or size likelihood.

Status: **2 of 2 full fits available**.

| Fit | R-hat | Minimum effective sample | Divergences | Mean leapfrog steps by chain | Fraction at depth ceiling by chain |
|---|---:|---:|---:|---|---|
| original depth 10 | 1.0011 | 3124 | 1 | 1023.0, 1023.0, 1023.0, 1023.0 | not saved |
| matched depth 10 | 1.0014 | 2982 | 0 | 1023.0, 1023.0, 1023.0, 1023.0 | 1.0, 1.0, 1.0, 1.0 |
| matched depth 11 | 1.0023 | 3005 | 0 | 1023.0, 1023.0, 1023.0, 1023.0 | 0.0, 0.0, 0.0, 0.0 |

| Quantity | Original depth 10 | Matched depth 10 | Matched depth 11 |
|---|---|---|---|
| Density | +1.821 [+1.099, +2.533] | +1.819 [+1.096, +2.535] | +1.819 [+1.070, +2.505] |
| Mean mass | +0.226 [-0.029, +0.490] | +0.227 [-0.032, +0.489] | +0.227 [-0.033, +0.486] |
| Biomass | +2.047 [+1.260, +2.811] | +2.046 [+1.269, +2.810] | +2.046 [+1.279, +2.820] |

Compare intervals and sampler behavior together. A numerical improvement does not repair the biological observation-model checks.

Plan: `docs/JOINT_MODEL_TREE_DEPTH_TRIAL_20261113.md`. Rebuild with `python3 code/joint_model/report_depth_trial.py`.
