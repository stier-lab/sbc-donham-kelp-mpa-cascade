# Sheephead: model expected levels and Table 2

This check compares three different summaries. The model expected-level row uses the same 24 retained comparison histories and after years as the observed survey row. The paper's Table 2 uses 20 histories and a multilevel model. None of these inside/outside levels is the protection-caused change at ten years.

| Quantity | Histories | Log contrast |
|---|---:|---:|
| Paper Table 2, multilevel mixture of contrasts | 20 | -0.248 (SE 0.463) |
| Retained survey after-year inside/outside level, simple mean | 24 | +0.614 |
| Model expected after-year inside/outside level, random walk | 24 | +0.537 [+0.483, +0.593] |
| Model expected after-year inside/outside level, independent increments | 24 | +0.535 [+0.479, +0.592] |

Status: **both fits available**. Convergence: random walk: R-hat 1.003, minimum effective sample 2650, divergences 0; independent increments: R-hat 1.003, minimum effective sample 1195, divergences 0. Check count predictions before interpreting the model rows. The model rows smooth observed counts using the original negative-binomial likelihood. Shared physical references are used in both comparison memberships but enter the likelihood only once.

Per-history estimates: `outputs/joint_model_20261109/validation/level_bridge_sheephead.csv`.
