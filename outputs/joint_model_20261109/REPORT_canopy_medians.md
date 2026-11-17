# Canopy positive-density medians

The same spring canopy cohort and original likelihood are used here. Observed medians are checked directly against covered polygon-quarters in the source table. Each polygon row has at least 20 positive quarters. This is a diagnostic, not a new pass threshold.

Status: **both full fits available**.

| Curve | R-hat | Minimum effective sample | Divergences | Polygon medians below / inside / above 90% range |
|---|---:|---:|---:|---|
| random walk | 1.002 | 1102 | 0 | 2 / 39 / 6 |
| independent increments | 1.003 | 997 | 0 | 2 / 39 / 6 |

| Stratum | Observed median | Random-walk 90% range | Independent-increment 90% range |
|---|---:|---:|---:|
| all | -1.878 | -2.173 to -2.026 | -2.163 to -2.040 |
| quarter_1 | -2.413 | -2.639 to -2.438 | -2.638 to -2.444 |
| quarter_2 | -1.398 | -1.776 to -1.603 | -1.778 to -1.605 |
| protected_before | -1.833 | -2.236 to -1.934 | -2.234 to -1.932 |
| protected_after | -1.648 | -2.044 to -1.672 | -2.028 to -1.672 |
| reference_before | -1.818 | -2.201 to -1.977 | -2.203 to -1.959 |
| reference_after | -2.190 | -2.455 to -2.187 | -2.461 to -2.194 |

Polygon medians and sample sizes are in the detail CSV. The overall observed median is above the replicated range under both curve priors. The earlier check found both the observed fifth and 95th percentiles below their replicated ranges. A single shift in the positive-value mean cannot explain those opposite directions. A station detection effect could address absent quarters, but it would not by itself repair the positive-value distribution. Keep canopy out of the proposed joint pathway until both are checked.

Detail: `outputs/joint_model_20261109/validation/canopy_medians_detail.csv`. Rebuild with `python3 code/joint_model/report_canopy_medians.py`.
