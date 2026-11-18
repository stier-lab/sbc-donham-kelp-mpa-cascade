# Fixes of 17 November: gate scorecard

Rules: `docs/FIXES_PLAN_20261117.md` and the plans it points to, unchanged. Review only; nothing is adopted. INCOMPLETE means runs are missing, never a pass.

## F1 hurdle_cell

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Spiny lobster | rw | numerical | PASS | R-hat 1.005, ESS 1130, divergences 0 |
| Spiny lobster | rw | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: singleton_share|KFM, singleton_share|PISCO |
| Spiny lobster | rw | E10 (ppc fit) | REPORTED | +0.714 [+0.173, +1.238] |
| Spiny lobster | rw | D7a label permutation | INCOMPLETE | 15 usable shuffles |
| Spiny lobster | rw | D7b reference-only placebo | PASS | 10 usable, mean +0.208 against observed +0.714 |
| Spiny lobster | rw | D2 known-zero coverage | INCOMPLETE | 8 of 20 refits returned |
| Spiny lobster | rw | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -0.452, LTER -2.376, PISCO -0.742 |
| Spiny lobster | piecewise | numerical | PASS | R-hat 1.005, ESS 1175, divergences 0 |
| Spiny lobster | piecewise | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: singleton_share|KFM, all_empty_visit_share|KFM, singleton_share|PISCO |
| Spiny lobster | piecewise | E10 (ppc fit) | REPORTED | +0.674 [+0.131, +1.191] |
| Spiny lobster | piecewise | D7a label permutation | INCOMPLETE | 15 usable shuffles |
| Spiny lobster | piecewise | D7b reference-only placebo | PASS | 9 usable, mean +0.169 against observed +0.674 |
| Spiny lobster | piecewise | D2 known-zero coverage | INCOMPLETE | 7 of 20 refits returned |
| Spiny lobster | piecewise | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -0.451, LTER -2.376, PISCO -0.742 |
| Spiny lobster | both | D9 summaries missed under both curves | BOUNDED | singleton_share|KFM, singleton_share|PISCO |
| California sheephead | rw | numerical | PASS | R-hat 1.013, ESS 316, divergences 0 |
| California sheephead | rw | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: none |
| California sheephead | rw | E10 (ppc fit) | REPORTED | +0.309 [-0.025, +0.623] |
| California sheephead | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| California sheephead | rw | D7b reference-only placebo | FLAGGED | 10 usable, mean +0.270 against observed +0.309 |
| California sheephead | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| California sheephead | rw | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.246, LTER -1.138, PISCO -1.456 |
| California sheephead | piecewise | numerical | PASS | R-hat 1.012, ESS 242, divergences 0 |
| California sheephead | piecewise | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: none |
| California sheephead | piecewise | E10 (ppc fit) | REPORTED | +0.201 [-0.059, +0.485] |
| California sheephead | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| California sheephead | piecewise | D7b reference-only placebo | FLAGGED | 10 usable, mean +0.151 against observed +0.201 |
| California sheephead | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| California sheephead | piecewise | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.246, LTER -1.131, PISCO -1.456 |
| California sheephead | both | D9 summaries missed under both curves | CLEAR | none |
| Giant kelp (plants) | rw | numerical | PASS | R-hat 1.006, ESS 411, divergences 0 |
| Giant kelp (plants) | rw | D1 count prediction | FAIL | 4 of 6 outside: zero_share|KFM, mixed_visit_share|KFM, q99_count|PISCO, mixed_visit_share|PISCO; extended outside: zero_and_positive_visit_share|KFM, all_empty_visit_share|KFM, singleton_share|PISCO, positive_median|PISCO |
| Giant kelp (plants) | rw | E10 (ppc fit) | REPORTED | +0.493 [-0.126, +1.159] |
| Giant kelp (plants) | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Giant kelp (plants) | rw | D7b reference-only placebo | PASS | 10 usable, mean -0.390 against observed +0.493 |
| Giant kelp (plants) | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Giant kelp (plants) | rw | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.188, PISCO -2.952 |
| Giant kelp (plants) | piecewise | numerical | PASS | R-hat 1.005, ESS 708, divergences 0 |
| Giant kelp (plants) | piecewise | D1 count prediction | FAIL | 4 of 6 outside: zero_share|KFM, mixed_visit_share|KFM, q99_count|PISCO, mixed_visit_share|PISCO; extended outside: zero_and_positive_visit_share|KFM, all_empty_visit_share|KFM, singleton_share|PISCO, positive_median|PISCO |
| Giant kelp (plants) | piecewise | E10 (ppc fit) | REPORTED | +0.330 [-0.209, +0.941] |
| Giant kelp (plants) | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Giant kelp (plants) | piecewise | D7b reference-only placebo | PASS | 10 usable, mean -0.090 against observed +0.330 |
| Giant kelp (plants) | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Giant kelp (plants) | piecewise | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.188, PISCO -2.949 |
| Giant kelp (plants) | both | D9 summaries missed under both curves | BOUNDED | all_empty_visit_share|KFM, mixed_visit_share|KFM, mixed_visit_share|PISCO, positive_median|PISCO, q99_count|PISCO, singleton_share|PISCO, zero_and_positive_visit_share|KFM, zero_share|KFM |

## F2 hurdle_cell_heap

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Purple urchin | rw | D1 count prediction | INCOMPLETE | fit not returned |
| Purple urchin | piecewise | D1 count prediction | INCOMPLETE | fit not returned |
| Red urchin | rw | D1 count prediction | INCOMPLETE | fit not returned |
| Red urchin | piecewise | D1 count prediction | INCOMPLETE | fit not returned |

## F3 lognormal_ind

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | M1 convergence | INCOMPLETE | lob rw s1: not returned; lob rw s2: not returned; lob pw s1: not returned; shp rw s1: not returned; shp rw s2: not returned; shp pw s1: not returned; pur rw s1: not returned; pur rw s2: not returned; pur pw s1: not returned; red rw s1: not returned; red rw s2: not returned; red pw s1: not returned; kelp rw s1: not returned; kelp rw s2: not returned; kelp pw s1: not returned |
| all |  | M2 seeds agree | INCOMPLETE |  |
| all |  | M3 std mass coverage | INCOMPLETE | 0.90 of 21 (rule >= 0.77) |
| all |  | M3 std biomass coverage | INCOMPLETE | 0.86 of 21 (rule >= 0.77) |
| all |  | M3 null mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M3 null biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M3 trend mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M3 trend biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 bimodal mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 bimodal biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 visitnoise mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 visitnoise biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 coupled mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 coupled biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |

## F4 two-part canopy

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Kelp canopy, amount when present | rw | C2 convergence | FAIL | 1.067/38/0 |
| Kelp canopy, amount when present | rw | E10 | REPORTED | +0.608 [+0.012, +1.203] |
| Kelp canopy, amount when present | rw | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, amount when present | rw | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, amount when present | piecewise | C2 convergence | FAIL | 1.150/31/0 |
| Kelp canopy, amount when present | piecewise | E10 | REPORTED | +0.346 [-0.162, +0.952] |
| Kelp canopy, amount when present | piecewise | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, amount when present | piecewise | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, amount when present | rw | C6 seeds | PASS | 0.005 |
| Kelp canopy, amount when present | rw | C3 calibration std | INCOMPLETE | 16 of 20 |
| Kelp canopy, amount when present | rw | C3 calibration null | INCOMPLETE | 0 of 20 |
| Kelp canopy, amount when present | rw | C9 predictive (absence and positive) | REPORTED | 23 of 82 outside: positive_log_q05|all, positive_log_q50|all, positive_log_q95|all, positive_log_sd|quarter_1, positive_log_q05|quarter_1, positive_log_q50|quarter_1, positive_log_q95|quarter_1, positive_log_sd|quarter_2, positive_log_q05|quarter_2, positive_log_q50|quarter_2, positive_log_q95|quarter_2, positive_log_q05|protected_before |
| Kelp canopy, presence | rw | C2 convergence | FAIL | 1.067/38/0 |
| Kelp canopy, presence | rw | E10 | REPORTED | +0.925 [-0.234, +2.176] |
| Kelp canopy, presence | rw | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, presence | rw | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, presence | piecewise | C2 convergence | FAIL | 1.150/31/0 |
| Kelp canopy, presence | piecewise | E10 | REPORTED | +0.385 [-0.403, +1.310] |
| Kelp canopy, presence | piecewise | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, presence | piecewise | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, presence | rw | C6 seeds | PASS | 0.008 |
| Kelp canopy, presence | rw | C3 calibration std | INCOMPLETE | 16 of 20 |
| Kelp canopy, presence | rw | C3 calibration null | INCOMPLETE | 0 of 20 |

