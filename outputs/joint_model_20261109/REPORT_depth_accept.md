# Lobster target-acceptance trial

This exploratory pair ran before the depth trial finished. It compares target acceptance 0.95 with 0.99 at depth 10 on the same retained lobster count and size histories. The completed depth-11 trial subsequently removed ceiling hits without shifting the estimates, so the acceptance change is not needed for that numerical issue.

Status: **2 of 2 full fits available**.

| Acceptance | R-hat | Minimum effective sample | Divergences | Depth-ceiling fractions by chain | Mean leapfrog steps by chain |
|---:|---:|---:|---:|---|---|
| 0.95 | 1.0029 | 2177 | 8 | 0.0%, 0.0%, 0.0%, 0.0% | 511.0, 511.0, 511.0, 511.0 |
| 0.99 | 1.0014 | 2982 | 0 | 100.0%, 100.0%, 100.0%, 100.0% | 1023.0, 1023.0, 1023.0, 1023.0 |

| Quantity | Mean at 0.95 | Mean at 0.99 | Difference / combined Monte Carlo SE |
|---|---:|---:|---:|
| Density | +1.823 | +1.819 | 0.70 |
| Mean mass | +0.230 | +0.227 | 0.89 |
| Biomass | +2.053 | +2.046 | 1.01 |

Numerical repair under the prewritten checks: **not established**. A sampler repair does not validate the count or biomass observation model.

Plan: `docs/JOINT_MODEL_TREE_DEPTH_TRIAL_20261113.md`. Rebuild with `python3 code/joint_model/report_depth_accept.py`.
