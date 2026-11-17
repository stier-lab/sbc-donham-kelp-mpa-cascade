# Single-species observed-count checks

6 of 6 full fits retrieved and source-checked.

| Response | Curve | R-hat | Divergences | Max tree-depth fraction | Observed checks outside 90% range | Missed checks |
|---|---|---:|---:|---:|---:|---|
| lob | rw | 1.006 | 0 | 0.000 | 2/9 | mixed_visit_share / KFM, zero_share / LTER |
| lob | piecewise | 1.005 | 0 | 0.000 | 3/9 | mixed_visit_share / KFM, q99_count / LTER, q99_count / PISCO |
| shp | rw | 1.002 | 0 | 0.000 | 2/9 | zero_share / PISCO, mixed_visit_share / PISCO |
| shp | piecewise | 1.003 | 0 | 0.000 | 2/9 | zero_share / PISCO, mixed_visit_share / PISCO |
| kelp | rw | 1.002 | 0 | 0.000 | 7/9 | zero_share / KFM, q99_count / KFM, zero_share / LTER, q99_count / LTER, mixed_visit_share / LTER, zero_share / PISCO, q99_count / PISCO |
| kelp | piecewise | 1.003 | 0 | 0.000 | 7/9 | zero_share / KFM, q99_count / KFM, zero_share / LTER, q99_count / LTER, mixed_visit_share / LTER, zero_share / PISCO, q99_count / PISCO |

## Statistics outside the fitted range

| Response | Curve | Statistic | Observed | Replicated 90% range | Outside by |
|---|---|---|---:|---|---:|
| lob | rw | mixed_visit_share / KFM | 0.2579 | [0.199, 0.2421] | 0.0158 |
| lob | rw | zero_share / LTER | 0.3773 | [0.3186, 0.372] | 0.0053 |
| lob | piecewise | mixed_visit_share / KFM | 0.2579 | [0.1968, 0.2443] | 0.0136 |
| lob | piecewise | q99_count / LTER | 60.05 | [60.24, 89.1] | 0.195 |
| lob | piecewise | q99_count / PISCO | 10 | [10.96, 15] | 0.9605 |
| shp | rw | zero_share / PISCO | 0.4572 | [0.4344, 0.4528] | 0.0044 |
| shp | rw | mixed_visit_share / PISCO | 0.064 | [0.0775, 0.0955] | 0.0135 |
| shp | piecewise | zero_share / PISCO | 0.4572 | [0.4341, 0.4535] | 0.0037 |
| shp | piecewise | mixed_visit_share / PISCO | 0.064 | [0.0765, 0.0955] | 0.0125 |
| kelp | rw | zero_share / KFM | 0.6167 | [0.5809, 0.5942] | 0.0225 |
| kelp | rw | q99_count / KFM | 26 | [27, 32] | 1 |
| kelp | rw | zero_share / LTER | 0.2333 | [0.1272, 0.1544] | 0.0789 |
| kelp | rw | q99_count / LTER | 440 | [788.6, 1109] | 348.6 |
| kelp | rw | mixed_visit_share / LTER | 0.2485 | [0.284, 0.3905] | 0.0355 |
| kelp | rw | zero_share / PISCO | 0.3114 | [0.2338, 0.2522] | 0.0592 |
| kelp | rw | q99_count / PISCO | 153.2 | [201.3, 260.3] | 48.09 |
| kelp | piecewise | zero_share / KFM | 0.6167 | [0.5806, 0.5962] | 0.0205 |
| kelp | piecewise | q99_count / KFM | 26 | [27, 32.21] | 1 |
| kelp | piecewise | zero_share / LTER | 0.2333 | [0.1289, 0.1557] | 0.0776 |
| kelp | piecewise | q99_count / LTER | 440 | [787.7, 1105] | 347.6 |
| kelp | piecewise | mixed_visit_share / LTER | 0.2485 | [0.284, 0.3908] | 0.0355 |
| kelp | piecewise | zero_share / PISCO | 0.3114 | [0.2341, 0.252] | 0.0594 |
| kelp | piecewise | q99_count / PISCO | 153.2 | [200.4, 254.8] | 47.2 |

These are density-only negative-binomial fits on the current retained roster. A four-chain fit that predicts observed counts still needs siting and pretrend calibration. The short software smokes are excluded from this report.
