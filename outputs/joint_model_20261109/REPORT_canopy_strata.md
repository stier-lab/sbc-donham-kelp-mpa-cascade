# Canopy prediction by quarter and survey role

These fits use the same 18 comparisons and canopy likelihood as the main canopy review. The extra checks ask whether the model reproduces absent canopy quarters and the tails of positive canopy density. They were added after the initial fit, so they diagnose mismatch but do not change the planned pass thresholds.

| Curve | Worst R-hat | Minimum ESS | Divergences | Checks outside 90% range |
|---|---:|---:|---:|---:|
| random walk | 1.002 | 1102 | 0 | 16 of 28 |
| independent increments | 1.003 | 997 | 0 | 16 of 28 |

| Statistic | Observed | Random walk, replicated 90% range | Independent increments, replicated 90% range |
|---|---:|---:|---:|
| absent_share, all | 0.173 | 0.162 to 0.184 | 0.162 to 0.185 |
| absent_share, protected_before | 0.161 | 0.131 to 0.168 | 0.129 to 0.169 |
| absent_share, protected_after | 0.108 | 0.098 to 0.136 | 0.096 to 0.140 |
| absent_share, reference_before | 0.215 | 0.186 to 0.222 | 0.189 to 0.223 |
| absent_share, reference_after | 0.156 | 0.159 to 0.200 | 0.163 to 0.201 |
| absent_share, quarter_1 | 0.206 | 0.202 to 0.234 | 0.203 to 0.233 |
| absent_share, quarter_2 | 0.141 | 0.117 to 0.142 | 0.117 to 0.142 |
| positive_log_q05, quarter_1 | -6.709 | -6.232 to -5.769 | -6.196 to -5.800 |
| positive_log_q95, quarter_1 | 0.020 | 0.268 to 0.635 | 0.274 to 0.656 |
| positive_log_q05, quarter_2 | -5.293 | -5.497 to -5.110 | -5.505 to -5.080 |
| positive_log_q95, quarter_2 | 0.655 | 1.204 to 1.530 | 1.207 to 1.540 |
| positive_log_q05, reference_after | -6.348 | -6.005 to -5.418 | -6.026 to -5.397 |
| positive_log_q95, reference_after | 0.378 | 0.611 to 1.103 | 0.634 to 1.114 |

The full 28-statistic detail is in `validation/canopy_strata_detail.csv`. Compare any mismatch with the source quarter and pixel-coverage audit before changing the likelihood.

Rebuild with `python3 code/joint_model/report_canopy_strata.py`.
