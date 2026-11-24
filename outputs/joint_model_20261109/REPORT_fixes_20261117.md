# Fixes of 17 November: gate scorecard

Rules: `docs/FIXES_PLAN_20261117.md` and the plans it points to, unchanged. Review only; nothing is adopted. INCOMPLETE means runs are missing, never a pass.

## F1 hurdle_cell

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Spiny lobster | rw | numerical | PASS | R-hat 1.005, ESS 1130, divergences 0 |
| Spiny lobster | rw | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: singleton_share|KFM, singleton_share|PISCO |
| Spiny lobster | rw | E10 (ppc fit) | REPORTED | +0.714 [+0.173, +1.238] |
| Spiny lobster | rw | D7a label permutation | PASS | 20 usable, mean -0.153 (SD 0.149), 0 at least as large as +0.714 |
| Spiny lobster | rw | D7b reference-only placebo | PASS | 10 usable, mean +0.208 against observed +0.714 |
| Spiny lobster | rw | D2 known-zero coverage | PASS | 20 usable, zero inside 20 |
| Spiny lobster | rw | D8 known-effect lean | REPORTED | 20 usable, mean known effect +0.632, lean -0.086 (chain SE 0.045) |
| Spiny lobster | rw | D3 known-zero bias | ROBUST | lean +0.117 (chain SE 0.035); offset used +0.117; adjusted interval [+0.056, +1.121] |
| Spiny lobster | rw | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -0.452, LTER -2.376, PISCO -0.742 |
| Spiny lobster | piecewise | numerical | PASS | R-hat 1.005, ESS 1175, divergences 0 |
| Spiny lobster | piecewise | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: singleton_share|KFM, all_empty_visit_share|KFM, singleton_share|PISCO |
| Spiny lobster | piecewise | E10 (ppc fit) | REPORTED | +0.674 [+0.131, +1.191] |
| Spiny lobster | piecewise | D7a label permutation | PASS | 20 usable, mean -0.093 (SD 0.087), 0 at least as large as +0.674 |
| Spiny lobster | piecewise | D7b reference-only placebo | PASS | 9 usable, mean +0.169 against observed +0.674 |
| Spiny lobster | piecewise | D2 known-zero coverage | PASS | 20 usable, zero inside 20 |
| Spiny lobster | piecewise | D8 known-effect lean | REPORTED | 20 usable, mean known effect +0.632, lean -0.116 (chain SE 0.046) |
| Spiny lobster | piecewise | D3 known-zero bias | ROBUST | lean +0.076 (chain SE 0.022); offset used +0.076; adjusted interval [+0.055, +1.115] |
| Spiny lobster | piecewise | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -0.451, LTER -2.376, PISCO -0.742 |
| Spiny lobster | both | D9 summaries missed under both curves | BOUNDED | singleton_share|KFM, singleton_share|PISCO |
| California sheephead | rw | numerical | PASS | R-hat 1.013, ESS 316, divergences 0 |
| California sheephead | rw | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: none |
| California sheephead | rw | E10 (ppc fit) | REPORTED | +0.309 [-0.025, +0.623] |
| California sheephead | rw | D7a label permutation | PASS | 20 usable, mean +0.064 (SD 0.155), 1 at least as large as +0.309 |
| California sheephead | rw | D7b reference-only placebo | FLAGGED | 10 usable, mean +0.270 against observed +0.309 |
| California sheephead | rw | D2 known-zero coverage | PASS | 20 usable, zero inside 17 |
| California sheephead | rw | D3 known-zero bias | NOT ROBUST | lean +0.132 (chain SE 0.014); offset used +0.132; adjusted interval [-0.158, +0.491] |
| California sheephead | rw | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.246, LTER -1.138, PISCO -1.456 |
| California sheephead | piecewise | numerical | PASS | R-hat 1.012, ESS 242, divergences 0 |
| California sheephead | piecewise | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: none |
| California sheephead | piecewise | E10 (ppc fit) | REPORTED | +0.201 [-0.059, +0.485] |
| California sheephead | piecewise | D7a label permutation | FAIL | 20 usable, mean +0.044 (SD 0.106), 2 at least as large as +0.201 |
| California sheephead | piecewise | D7b reference-only placebo | FLAGGED | 10 usable, mean +0.151 against observed +0.201 |
| California sheephead | piecewise | D2 known-zero coverage | PASS | 20 usable, zero inside 20 |
| California sheephead | piecewise | D3 known-zero bias | NOT ROBUST | lean +0.077 (chain SE 0.009); offset used +0.077; adjusted interval [-0.136, +0.407] |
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

## F1 attempt 2: hurdle_occ (kelp)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Giant kelp (plants) | rw | numerical | PASS | R-hat 1.005, ESS 1447, divergences 0 |
| Giant kelp (plants) | rw | D1 count prediction | PASS | 0 of 6 outside: none; extended outside: singleton_share|PISCO, positive_median|PISCO |
| Giant kelp (plants) | rw | E10 (ppc fit) | REPORTED | +0.462 [-0.133, +1.044] |
| Giant kelp (plants) | rw | D7a label permutation | PASS | 17 usable, mean -0.131 (SD 0.183), 0 at least as large as +0.462 |
| Giant kelp (plants) | rw | D7b reference-only placebo | PASS | 10 usable, mean -0.334 against observed +0.462 |
| Giant kelp (plants) | rw | D2 known-zero coverage | PASS | 19 usable, zero inside 19 |
| Giant kelp (plants) | rw | D3 known-zero bias | NOT ROBUST | lean +0.040 (chain SE 0.042); offset used +0.040; adjusted interval [-0.173, +1.004] |
| Giant kelp (plants) | piecewise | numerical | PASS | R-hat 1.013, ESS 744, divergences 0 |
| Giant kelp (plants) | piecewise | D1 count prediction | PASS | 1 of 6 outside: mixed_visit_share|PISCO; extended outside: singleton_share|PISCO, positive_median|PISCO |
| Giant kelp (plants) | piecewise | E10 (ppc fit) | REPORTED | +0.281 [-0.208, +0.833] |
| Giant kelp (plants) | piecewise | D7a label permutation | PASS | 18 usable, mean -0.025 (SD 0.096), 0 at least as large as +0.281 |
| Giant kelp (plants) | piecewise | D7b reference-only placebo | PASS | 10 usable, mean -0.091 against observed +0.281 |
| Giant kelp (plants) | piecewise | D2 known-zero coverage | PASS | 20 usable, zero inside 20 |
| Giant kelp (plants) | piecewise | D3 known-zero bias | NOT ROBUST | lean +0.030 (chain SE 0.014); offset used +0.030; adjusted interval [-0.238, +0.803] |
| Giant kelp (plants) | both | D9 summaries missed under both curves | BOUNDED | positive_median|PISCO, singleton_share|PISCO |

## F1 attempt 2: hurdle_cell_varyphi (lobster)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Spiny lobster | rw | numerical | PASS | R-hat 1.004, ESS 1300, divergences 0 |
| Spiny lobster | rw | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: all_empty_visit_share|KFM, singleton_share|PISCO |
| Spiny lobster | rw | E10 (ppc fit) | REPORTED | +0.719 [+0.172, +1.241] |
| Spiny lobster | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Spiny lobster | rw | D7b reference-only placebo | INCOMPLETE | 0 usable placebos |
| Spiny lobster | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Spiny lobster | piecewise | numerical | PASS | R-hat 1.002, ESS 1786, divergences 0 |
| Spiny lobster | piecewise | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: zero_and_positive_visit_share|LTER, singleton_share|PISCO |
| Spiny lobster | piecewise | E10 (ppc fit) | REPORTED | +0.683 [+0.131, +1.210] |
| Spiny lobster | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Spiny lobster | piecewise | D7b reference-only placebo | INCOMPLETE | 0 usable placebos |
| Spiny lobster | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Spiny lobster | both | D9 summaries missed under both curves | BOUNDED | singleton_share|PISCO |

## F2 hurdle_cell_heap

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Purple urchin | rw | numerical | PASS | R-hat 1.008, ESS 619, divergences 0 |
| Purple urchin | rw | D1 count prediction | PASS | 2 of 9 outside: q99_count|KFM, q99_count|PISCO; extended outside: singleton_share|KFM, positive_median|KFM |
| Purple urchin | rw | E10 (ppc fit) | REPORTED | -0.887 [-1.815, +0.147] |
| Purple urchin | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Purple urchin | rw | D7b reference-only placebo | INCOMPLETE | 3 usable placebos |
| Purple urchin | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Purple urchin | piecewise | numerical | PASS | R-hat 1.011, ESS 449, divergences 0 |
| Purple urchin | piecewise | D1 count prediction | PASS | 2 of 9 outside: q99_count|KFM, q99_count|PISCO; extended outside: singleton_share|KFM, positive_median|KFM, singleton_share|PISCO |
| Purple urchin | piecewise | E10 (ppc fit) | REPORTED | -0.237 [-1.015, +0.411] |
| Purple urchin | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Purple urchin | piecewise | D7b reference-only placebo | INCOMPLETE | 3 usable placebos |
| Purple urchin | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Purple urchin | both | D9 summaries missed under both curves | BOUNDED | positive_median|KFM, q99_count|KFM, q99_count|PISCO, singleton_share|KFM |
| Red urchin | rw | numerical | PASS | R-hat 1.005, ESS 621, divergences 0 |
| Red urchin | rw | D1 count prediction | FAIL | 3 of 9 outside: q99_count|KFM, mixed_visit_share|LTER, q99_count|PISCO; extended outside: singleton_share|KFM, zero_and_positive_visit_share|LTER, all_empty_visit_share|LTER, singleton_share|PISCO, zero_and_positive_visit_share|PISCO |
| Red urchin | rw | E10 (ppc fit) | REPORTED | -0.683 [-1.297, -0.043] |
| Red urchin | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Red urchin | rw | D7b reference-only placebo | INCOMPLETE | 0 usable placebos |
| Red urchin | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Red urchin | piecewise | numerical | PASS | R-hat 1.005, ESS 1069, divergences 0 |
| Red urchin | piecewise | D1 count prediction | FAIL | 3 of 9 outside: q99_count|KFM, mixed_visit_share|LTER, q99_count|PISCO; extended outside: singleton_share|KFM, zero_and_positive_visit_share|LTER, all_empty_visit_share|LTER, singleton_share|PISCO, zero_and_positive_visit_share|PISCO |
| Red urchin | piecewise | E10 (ppc fit) | REPORTED | -0.263 [-0.786, +0.217] |
| Red urchin | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Red urchin | piecewise | D7b reference-only placebo | INCOMPLETE | 0 usable placebos |
| Red urchin | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Red urchin | both | D9 summaries missed under both curves | BOUNDED | all_empty_visit_share|LTER, mixed_visit_share|LTER, q99_count|KFM, q99_count|PISCO, singleton_share|KFM, singleton_share|PISCO, zero_and_positive_visit_share|LTER, zero_and_positive_visit_share|PISCO |
| Purple urchin | rw | KFM+LTER-only response | REPORTED | E10 -0.029 [-1.151, +1.072]; 1 of 6 summaries outside; numerical ok |
| Purple urchin | piecewise | KFM+LTER-only response | REPORTED | E10 +0.091 [-0.483, +0.784]; 1 of 6 summaries outside; numerical ok |
| Red urchin | rw | KFM+LTER-only response | REPORTED | E10 -0.522 [-1.630, +0.542]; 2 of 6 summaries outside; numerical ok |
| Red urchin | piecewise | KFM+LTER-only response | REPORTED | E10 -0.001 [-0.526, +0.506]; 2 of 6 summaries outside; numerical ok |

## F1 hurdle_cell, sheephead without Webster's Arch (21 Nov, researcher advice)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| California sheephead | rw | numerical | PASS | R-hat 1.019, ESS 298, divergences 0 |
| California sheephead | rw | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: none |
| California sheephead | rw | E10 (ppc fit) | REPORTED | +0.305 [-0.030, +0.619] |
| California sheephead | rw | D7a label permutation | PASS | 20 usable, mean +0.074 (SD 0.145), 1 at least as large as +0.305 |
| California sheephead | rw | D7b reference-only placebo | FLAGGED | 10 usable, mean +0.277 against observed +0.305 |
| California sheephead | rw | D2 known-zero coverage | PASS | 20 usable, zero inside 20 |
| California sheephead | rw | D3 known-zero bias | NOT ROBUST | lean +0.038 (chain SE 0.014); offset used +0.038; adjusted interval [-0.067, +0.582] |
| California sheephead | rw | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.249, LTER -1.088, PISCO -1.458 |
| California sheephead | piecewise | numerical | PASS | R-hat 1.012, ESS 361, divergences 0 |
| California sheephead | piecewise | D1 count prediction | PASS | 0 of 9 outside: none; extended outside: none |
| California sheephead | piecewise | E10 (ppc fit) | REPORTED | +0.193 [-0.070, +0.479] |
| California sheephead | piecewise | D7a label permutation | PASS | 20 usable, mean +0.045 (SD 0.094), 1 at least as large as +0.193 |
| California sheephead | piecewise | D7b reference-only placebo | FLAGGED | 10 usable, mean +0.152 against observed +0.193 |
| California sheephead | piecewise | D2 known-zero coverage | PASS | 18 usable, zero inside 18 |
| California sheephead | piecewise | D3 known-zero bias | NOT ROBUST | lean +0.007 (chain SE 0.006); offset used +0.007; adjusted interval [-0.078, +0.471] |
| California sheephead | piecewise | held-out log score (report) | REPORTED | 4 splits; mean log score per unit KFM -1.252, LTER -1.087, PISCO -1.457 |
| California sheephead | both | D9 summaries missed under both curves | CLEAR | none |

## F5 FINAL ROUND (24 Nov R10-R13): density, cluster trend; urchins as station-year totals

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Spiny lobster | rw | D1 count prediction | INCOMPLETE | fit not returned |
| Spiny lobster | piecewise | D1 count prediction | INCOMPLETE | fit not returned |
| California sheephead | rw | D1 count prediction | INCOMPLETE | fit not returned |
| California sheephead | piecewise | D1 count prediction | INCOMPLETE | fit not returned |
| Giant kelp (plants) | rw | D1 count prediction | INCOMPLETE | fit not returned |
| Giant kelp (plants) | piecewise | D1 count prediction | INCOMPLETE | fit not returned |
| Purple urchin | rw | D1 count prediction | INCOMPLETE | fit not returned |
| Purple urchin | piecewise | D1 count prediction | INCOMPLETE | fit not returned |
| Red urchin | rw | D1 count prediction | INCOMPLETE | fit not returned |
| Red urchin | piecewise | D1 count prediction | INCOMPLETE | fit not returned |

## F2 attempt 2: hurdle_occ_heap

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Purple urchin | rw | numerical | PASS | R-hat 1.011, ESS 410, divergences 0 |
| Purple urchin | rw | D1 count prediction | FAIL | 4 of 9 outside: q99_count|KFM, mixed_visit_share|KFM, mixed_visit_share|LTER, q99_count|PISCO; extended outside: singleton_share|KFM, positive_median|KFM, zero_and_positive_visit_share|KFM, singleton_share|PISCO |
| Purple urchin | rw | E10 (ppc fit) | REPORTED | -0.850 [-1.780, +0.057] |
| Purple urchin | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Purple urchin | rw | D7b reference-only placebo | INCOMPLETE | 5 usable placebos |
| Purple urchin | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Purple urchin | piecewise | numerical | PASS | R-hat 1.009, ESS 504, divergences 0 |
| Purple urchin | piecewise | D1 count prediction | FAIL | 4 of 9 outside: q99_count|KFM, mixed_visit_share|KFM, mixed_visit_share|LTER, q99_count|PISCO; extended outside: singleton_share|KFM, positive_median|KFM, zero_and_positive_visit_share|KFM, singleton_share|PISCO |
| Purple urchin | piecewise | E10 (ppc fit) | REPORTED | -0.230 [-0.881, +0.412] |
| Purple urchin | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Purple urchin | piecewise | D7b reference-only placebo | INCOMPLETE | 5 usable placebos |
| Purple urchin | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Purple urchin | both | D9 summaries missed under both curves | BOUNDED | mixed_visit_share|KFM, mixed_visit_share|LTER, positive_median|KFM, q99_count|KFM, q99_count|PISCO, singleton_share|KFM, singleton_share|PISCO, zero_and_positive_visit_share|KFM |
| Red urchin | rw | numerical | PASS | R-hat 1.008, ESS 803, divergences 0 |
| Red urchin | rw | D1 count prediction | FAIL | 4 of 9 outside: q99_count|KFM, mixed_visit_share|KFM, mixed_visit_share|LTER, q99_count|PISCO; extended outside: singleton_share|KFM, zero_and_positive_visit_share|KFM, singleton_share|PISCO |
| Red urchin | rw | E10 (ppc fit) | REPORTED | -0.645 [-1.238, -0.090] |
| Red urchin | rw | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Red urchin | rw | D7b reference-only placebo | INCOMPLETE | 0 usable placebos |
| Red urchin | rw | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Red urchin | piecewise | numerical | PASS | R-hat 1.008, ESS 873, divergences 0 |
| Red urchin | piecewise | D1 count prediction | FAIL | 3 of 9 outside: q99_count|KFM, mixed_visit_share|LTER, q99_count|PISCO; extended outside: singleton_share|KFM, zero_and_positive_visit_share|KFM, singleton_share|PISCO |
| Red urchin | piecewise | E10 (ppc fit) | REPORTED | -0.238 [-0.724, +0.190] |
| Red urchin | piecewise | D7a label permutation | INCOMPLETE | 0 usable shuffles |
| Red urchin | piecewise | D7b reference-only placebo | INCOMPLETE | 0 usable placebos |
| Red urchin | piecewise | D2 known-zero coverage | INCOMPLETE | 0 of 20 refits returned |
| Red urchin | both | D9 summaries missed under both curves | BOUNDED | mixed_visit_share|LTER, q99_count|KFM, q99_count|PISCO, singleton_share|KFM, singleton_share|PISCO, zero_and_positive_visit_share|KFM |
| Purple urchin | rw | KFM+LTER-only response | REPORTED | E10 +0.041 [-1.115, +1.194]; 1 of 6 summaries outside; numerical ok |
| Purple urchin | piecewise | KFM+LTER-only response | REPORTED | E10 +0.119 [-0.500, +0.799]; 1 of 6 summaries outside; numerical ok |
| Red urchin | rw | KFM+LTER-only response | REPORTED | E10 -0.338 [-1.220, +0.528]; 2 of 6 summaries outside; numerical ok |
| Red urchin | piecewise | KFM+LTER-only response | REPORTED | E10 +0.019 [-0.445, +0.474]; 2 of 6 summaries outside; numerical ok |

## F3 lognormal_ind

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | M1 convergence | INCOMPLETE | lob rw s1: 1.010/788/1; lob rw s2: 1.005/790/0; lob pw s1: 1.004/818/0; shp rw s1: 1.012/226/0; shp rw s2: 1.023/234/0; shp pw s1: 1.027/257/0; pur rw s1: not returned; pur rw s2: not returned; pur pw s1: not returned; red rw s1: 1.007/776/0; red rw s2: 1.006/756/0; red pw s1: 1.007/992/0; kelp rw s1: 1.008/382/0; kelp rw s2: 1.014/350/0; kelp pw s1: 1.007/667/0 |
| all |  | M2 seeds agree | INCOMPLETE | lob 0.013; shp 0.003; red 0.010; kelp 0.006 |
| Spiny lobster | rw | effects (main fit) | REPORTED | total +1.06 [+0.60, +1.56]; mass +0.24 [+0.02, +0.46]; biomass +1.30 [+0.77, +1.82] |
| Spiny lobster | pw | effects (main fit) | REPORTED | total +1.04 [+0.54, +1.51]; mass +0.14 [-0.05, +0.36]; biomass +1.18 [+0.64, +1.71] |
| California sheephead | rw | effects (main fit) | REPORTED | total +0.20 [-0.04, +0.45]; mass +0.11 [-0.14, +0.35]; biomass +0.30 [-0.06, +0.63] |
| California sheephead | pw | effects (main fit) | REPORTED | total +0.14 [-0.06, +0.38]; mass +0.06 [-0.10, +0.25]; biomass +0.20 [-0.07, +0.49] |
| Red urchin | rw | effects (main fit) | REPORTED | total -0.51 [-1.02, +0.07]; mass +0.52 [+0.21, +0.82]; biomass +0.01 [-0.62, +0.62] |
| Red urchin | pw | effects (main fit) | REPORTED | total -0.20 [-0.66, +0.20]; mass +0.34 [-0.03, +0.66]; biomass +0.14 [-0.43, +0.69] |
| Giant kelp (plants) | rw | effects (main fit) | REPORTED | total +0.49 [-0.17, +1.11]; mass +0.05 [-0.16, +0.26]; biomass +0.53 [-0.13, +1.23] |
| Giant kelp (plants) | pw | effects (main fit) | REPORTED | total +0.32 [-0.23, +0.95]; mass -0.01 [-0.19, +0.18]; biomass +0.32 [-0.27, +0.97] |
| all |  | M3 std mass coverage | PASS | 0.92 of 100 (rule >= 0.84) |
| all |  | M3 std biomass coverage | PASS | 0.84 of 100 (rule >= 0.84) |
| all |  | M3 null mass coverage | PASS | 0.94 of 100 (rule >= 0.84) |
| all |  | M3 null biomass coverage | PASS | 0.84 of 100 (rule >= 0.84) |
| all |  | M3 null mass intervals excluding zero | PASS | 0.06 of 100 (rule <= 0.16) |
| all |  | M3 trend mass coverage | PASS | 0.94 of 100 (rule >= 0.84) |
| all |  | M3 trend biomass coverage | PASS | 0.84 of 100 (rule >= 0.84) |
| all |  | M3 trend mass intervals excluding zero | PASS | 0.06 of 100 (rule <= 0.16) |
| all |  | M4 bimodal mass coverage | PASS | 0.96 of 100 (rule >= 0.84) |
| all |  | M4 bimodal biomass coverage | FAIL | 0.82 of 100 (rule >= 0.84) |
| all |  | M4 visitnoise mass coverage | PASS | 0.92 of 100 (rule >= 0.84) |
| all |  | M4 visitnoise biomass coverage | FAIL | 0.82 of 100 (rule >= 0.84) |
| all |  | M4 coupled mass coverage | PASS | 0.92 of 100 (rule >= 0.84) |
| all |  | M4 coupled biomass coverage | PASS | 0.86 of 100 (rule >= 0.84) |
| Spiny lobster | rw | M6 space placebo | PASS | mass mean -0.07, 0/10 exclude zero; biomass mean +0.29, 0/10 exclude zero |
| Spiny lobster | rw | M7 mass predictive check (contrasts) | FAIL | 5 of 8 outside: q95_log|LTER, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): q95_log_n2to9|LTER, sd_log_n10plus|LTER, sd_log_n1|PISCO, q05_log_n1|PISCO, q05_log_n2to9|PISCO |
| Spiny lobster | rw | M8 held-out size groups | FAIL | 0.94, 0.96 |
| Spiny lobster | rw | M9 leave one MPA out | PASS | total largest shift -0.20; mass largest shift -0.04; biomass largest shift -0.20; 13 of 13 runs |
| California sheephead | rw | M6 space placebo | PASS | mass mean +0.03, 0/10 exclude zero; biomass mean +0.30, 1/10 exclude zero |
| California sheephead | rw | M7 mass predictive check (contrasts) | FAIL | 8 of 11 outside: sd_log|KFM, q05_log|KFM, q95_log|KFM, sd_log|LTER, q95_log|LTER, sd_log|PISCO, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): sd_log_n2to9|KFM, q05_log_n2to9|KFM, q95_log_n2to9|KFM, sd_log_n10plus|KFM, q05_log_n10plus|KFM, q95_log_n10plus|KFM, q95_log_n1|LTER, sd_log_n2to9|LTER, sd_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO, q05_log_n10plus|PISCO, q95_log_n10plus|PISCO |
| California sheephead | rw | M8 held-out size groups | PASS | 0.92, 0.91 |
| California sheephead | rw | M9 leave one MPA out | PASS | total largest shift -0.17; mass largest shift -0.04; biomass largest shift -0.20; 17 of 17 runs |
| Purple urchin | rw | M5 time placebo | PASS | total -0.75 [-2.14, +0.64]; mass -0.69 [-1.47, +0.09]; biomass -1.45 [-2.99, +0.19] |
| Purple urchin | pw | M5 time placebo | PASS | total -0.33 [-1.45, +0.56]; mass -0.22 [-0.80, +0.20]; biomass -0.55 [-1.72, +0.52] |
| Red urchin | rw | M5 time placebo | PASS | total -0.31 [-1.31, +0.58]; mass -0.01 [-0.83, +0.79]; biomass -0.32 [-1.63, +0.89] |
| Red urchin | pw | M5 time placebo | PASS | total -0.12 [-0.74, +0.40]; mass +0.00 [-0.36, +0.38]; biomass -0.12 [-0.84, +0.51] |
| Red urchin | rw | M7 mass predictive check (contrasts) | PASS | 8 of 11 outside: sd_log|KFM, q05_log|KFM, q95_log|KFM, q05_log|LTER, q95_log|LTER, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO; size strata outside (reported): sd_log_n10plus|KFM, q05_log_n10plus|KFM, q95_log_n10plus|KFM, q05_log_n1|LTER, q95_log_n1|LTER, q95_log_n2to9|LTER, sd_log_n10plus|LTER, q05_log_n10plus|LTER, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q05_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO, q95_log_n10plus|PISCO |
| Red urchin | rw | M8 held-out size groups | INCOMPLETE | 0.92 |
| Giant kelp (plants) | rw | M5 time placebo | PASS | total -0.79 [-5.60, +3.77]; mass +0.01 [-1.29, +1.30]; biomass -0.78 [-5.74, +4.02] |
| Giant kelp (plants) | pw | M5 time placebo | PASS | total -0.14 [-1.95, +1.72]; mass -0.00 [-0.44, +0.49]; biomass -0.14 [-2.02, +1.77] |
| Giant kelp (plants) | rw | M6 space placebo | FAIL | mass mean -0.19, 1/10 exclude zero; biomass mean -0.58, 0/10 exclude zero |
| Giant kelp (plants) | rw | M7 mass predictive check (contrasts) | PASS | 2 of 8 outside: q95_log|KFM, sd_log|PISCO; size strata outside (reported): q95_log_n2to9|KFM, q95_log_n10plus|KFM, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, q95_log_n10plus|PISCO |
| Giant kelp (plants) | rw | M8 held-out size groups | PASS | 0.91, 0.90 |
| Giant kelp (plants) | rw | M9 leave one MPA out | PASS | total largest shift +0.21; mass largest shift -0.08; biomass largest shift +0.24; 13 of 13 runs |
| all | rw | M7 mass predictive check (pooled) | INCOMPLETE | 23 of 38 statistics outside (rule <= 10%), 2 contrast statistics outside (rule 0) |

## F3 attempt 2: lognormal_trc

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | M1 convergence | INCOMPLETE | lob rw s1: 1.007/778/0; lob rw s2: 1.005/738/0; lob pw s1: 1.006/743/0; shp rw s1: not returned; shp rw s2: not returned; shp pw s1: not returned; pur rw s1: 1.019/302/0; pur rw s2: 1.011/248/0; pur pw s1: 1.019/430/0; red rw s1: 1.012/799/0; red rw s2: 1.005/745/0; red pw s1: 1.007/1017/0; kelp rw s1: 1.005/749/0; kelp rw s2: 1.008/789/0; kelp pw s1: 1.004/907/0 |
| all |  | M2 seeds agree | INCOMPLETE | lob 0.015; pur 0.011; red 0.006; kelp 0.008 |
| Spiny lobster | rw | effects (main fit) | REPORTED | total +1.06 [+0.56, +1.53]; mass +0.32 [+0.10, +0.56]; biomass +1.38 [+0.82, +1.88] |
| Spiny lobster | pw | effects (main fit) | REPORTED | total +1.04 [+0.56, +1.52]; mass +0.25 [-0.02, +0.48]; biomass +1.28 [+0.74, +1.83] |
| Purple urchin | rw | effects (main fit) | REPORTED | total -0.86 [-1.69, -0.06]; mass +0.21 [-0.06, +0.46]; biomass -0.65 [-1.50, +0.23] |
| Purple urchin | pw | effects (main fit) | REPORTED | total -0.30 [-0.96, +0.28]; mass +0.09 [-0.08, +0.33]; biomass -0.21 [-0.92, +0.40] |
| Red urchin | rw | effects (main fit) | REPORTED | total -0.54 [-1.02, -0.03]; mass +0.47 [+0.20, +0.77]; biomass -0.07 [-0.65, +0.50] |
| Red urchin | pw | effects (main fit) | REPORTED | total -0.23 [-0.67, +0.16]; mass +0.31 [-0.04, +0.61]; biomass +0.07 [-0.47, +0.62] |
| Giant kelp (plants) | rw | effects (main fit) | REPORTED | total +0.46 [-0.12, +1.03]; mass +0.05 [-0.15, +0.26]; biomass +0.51 [-0.09, +1.13] |
| Giant kelp (plants) | pw | effects (main fit) | REPORTED | total +0.28 [-0.24, +0.79]; mass -0.00 [-0.18, +0.19]; biomass +0.27 [-0.26, +0.85] |
| all |  | M3 std mass coverage | PASS | 0.94 of 100 (rule >= 0.84) |
| all |  | M3 std biomass coverage | PASS | 0.84 of 100 (rule >= 0.84) |
| all |  | M3 null mass coverage | INCOMPLETE | 0.96 of 92 (rule >= 0.84) |
| all |  | M3 null biomass coverage | INCOMPLETE | 0.84 of 92 (rule >= 0.84) |
| all |  | M3 null mass intervals excluding zero | INCOMPLETE | 0.04 of 92 (rule <= 0.16) |
| all |  | M3 trend mass coverage | INCOMPLETE | 0.94 of 80 (rule >= 0.83) |
| all |  | M3 trend biomass coverage | INCOMPLETE | 0.82 of 80 (rule >= 0.83) |
| all |  | M3 trend mass intervals excluding zero | INCOMPLETE | 0.06 of 80 (rule <= 0.16) |
| all |  | M4 bimodal mass coverage | INCOMPLETE | 0.95 of 80 (rule >= 0.83) |
| all |  | M4 bimodal biomass coverage | INCOMPLETE | 0.82 of 80 (rule >= 0.83) |
| all |  | M4 visitnoise mass coverage | INCOMPLETE | 0.93 of 80 (rule >= 0.83) |
| all |  | M4 visitnoise biomass coverage | INCOMPLETE | 0.84 of 80 (rule >= 0.83) |
| all |  | M4 coupled mass coverage | INCOMPLETE | 0.94 of 80 (rule >= 0.83) |
| all |  | M4 coupled biomass coverage | INCOMPLETE | 0.82 of 80 (rule >= 0.83) |
| Spiny lobster | rw | M6 space placebo | FAIL | mass mean -0.05, 0/10 exclude zero; biomass mean +0.31, 0/10 exclude zero |
| Spiny lobster | rw | M7 mass predictive check (contrasts) | FAIL | 3 of 8 outside: q95_log|LTER, sd_log|PISCO, contrast_after_minus_before; size strata outside (reported): q95_log_n2to9|LTER, sd_log_n10plus|LTER, q95_log_n10plus|LTER, sd_log_n1|PISCO, q05_log_n1|PISCO, q05_log_n2to9|PISCO |
| Spiny lobster | rw | M8 held-out size groups | PASS | 0.94, 0.94 |
| Spiny lobster | rw | M9 leave one MPA out | PASS | total largest shift -0.20; mass largest shift -0.07; biomass largest shift -0.20; 13 of 13 runs |
| Purple urchin | rw | M5 time placebo | FAIL | total -0.88 [-2.24, +0.48]; mass -0.68 [-1.41, +0.09]; biomass -1.56 [-3.12, -0.01] |
| Purple urchin | pw | M5 time placebo | PASS | total -0.42 [-1.60, +0.47]; mass -0.22 [-0.76, +0.21]; biomass -0.64 [-1.87, +0.43] |
| Purple urchin | rw | M6 space placebo | PASS | mass mean +0.08, 0/10 exclude zero; biomass mean +0.11, 0/10 exclude zero |
| Purple urchin | rw | M7 mass predictive check (contrasts) | FAIL | 4 of 11 outside: sd_log|KFM, q95_log|KFM, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): sd_log_n10plus|KFM, q95_log_n10plus|KFM, q05_log_n1|LTER, q95_log_n1|LTER, sd_log_n1|PISCO, q05_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO |
| Purple urchin | rw | M8 held-out size groups | PASS | 0.92, 0.94 |
| Purple urchin | rw | M9 leave one MPA out | PASS | total largest shift -0.19; mass largest shift +0.08; biomass largest shift +0.20; 13 of 13 runs |
| Red urchin | rw | M5 time placebo | PASS | total -0.26 [-1.10, +0.56]; mass +0.01 [-0.75, +0.80]; biomass -0.25 [-1.48, +0.85] |
| Red urchin | pw | M5 time placebo | PASS | total -0.10 [-0.62, +0.39]; mass -0.00 [-0.37, +0.36]; biomass -0.10 [-0.73, +0.55] |
| Red urchin | rw | M6 space placebo | PASS | mass mean +0.11, 0/10 exclude zero; biomass mean -0.02, 0/10 exclude zero |
| Red urchin | rw | M7 mass predictive check (contrasts) | FAIL | 8 of 11 outside: q05_log|KFM, q95_log|KFM, q05_log|LTER, q95_log|LTER, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): q05_log_n10plus|KFM, q95_log_n10plus|KFM, q05_log_n1|LTER, q95_log_n1|LTER, q95_log_n2to9|LTER, sd_log_n10plus|LTER, q05_log_n10plus|LTER, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q05_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO, q95_log_n10plus|PISCO |
| Red urchin | rw | M8 held-out size groups | PASS | 0.91, 0.91 |
| Red urchin | rw | M9 leave one MPA out | INCOMPLETE | total largest shift +0.13; mass largest shift -0.06; biomass largest shift +0.17; 12 of 13 runs |
| Giant kelp (plants) | rw | M5 time placebo | PASS | total -1.11 [-5.33, +3.52]; mass +0.04 [-1.17, +1.13]; biomass -1.06 [-5.05, +3.80] |
| Giant kelp (plants) | pw | M5 time placebo | PASS | total -0.04 [-1.90, +1.71]; mass -0.00 [-0.47, +0.48]; biomass -0.04 [-1.91, +1.79] |
| Giant kelp (plants) | rw | M6 space placebo | FAIL | mass mean -0.22, 2/10 exclude zero; biomass mean -0.55, 1/10 exclude zero |
| Giant kelp (plants) | rw | M7 mass predictive check (contrasts) | PASS | 4 of 8 outside: q95_log|KFM, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO; size strata outside (reported): q95_log_n2to9|KFM, q95_log_n10plus|KFM, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, q05_log_n10plus|PISCO |
| Giant kelp (plants) | rw | M8 held-out size groups | PASS | 0.92, 0.89 |
| Giant kelp (plants) | rw | M9 leave one MPA out | PASS | total largest shift +0.17; mass largest shift +0.08; biomass largest shift +0.20; 13 of 13 runs |
| all | rw | M7 mass predictive check (pooled) | INCOMPLETE | 19 of 38 statistics outside (rule <= 10%), 3 contrast statistics outside (rule 0) |

## F3 attempt 2, sheephead without Webster's Arch

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | M1 convergence | INCOMPLETE | lob rw s1: not returned; lob rw s2: not returned; lob pw s1: not returned; shp rw s1: 1.007/427/0; shp rw s2: not returned; shp pw s1: 1.006/502/0; pur rw s1: not returned; pur rw s2: not returned; pur pw s1: not returned; red rw s1: not returned; red rw s2: not returned; red pw s1: not returned; kelp rw s1: not returned; kelp rw s2: not returned; kelp pw s1: not returned |
| all |  | M2 seeds agree | INCOMPLETE |  |
| California sheephead | rw | effects (main fit) | REPORTED | total +0.19 [-0.05, +0.44]; mass +0.09 [-0.12, +0.31]; biomass +0.28 [-0.06, +0.59] |
| California sheephead | pw | effects (main fit) | REPORTED | total +0.14 [-0.07, +0.37]; mass +0.05 [-0.09, +0.22]; biomass +0.18 [-0.08, +0.46] |
| all |  | M3 std mass coverage | INCOMPLETE | 1.00 of 20 (rule >= 0.77) |
| all |  | M3 std biomass coverage | INCOMPLETE | 0.90 of 20 (rule >= 0.77) |
| all |  | M3 null mass coverage | INCOMPLETE | 1.00 of 20 (rule >= 0.77) |
| all |  | M3 null biomass coverage | INCOMPLETE | 0.95 of 20 (rule >= 0.77) |
| all |  | M3 null mass intervals excluding zero | INCOMPLETE | 0.00 of 20 (rule <= 0.16) |
| all |  | M3 trend mass coverage | INCOMPLETE | 0.80 of 20 (rule >= 0.77) |
| all |  | M3 trend biomass coverage | INCOMPLETE | 0.90 of 20 (rule >= 0.77) |
| all |  | M3 trend mass intervals excluding zero | INCOMPLETE | 0.20 of 20 (rule <= 0.16) |
| all |  | M4 bimodal mass coverage | INCOMPLETE | 0.87 of 15 (rule >= 0.75) |
| all |  | M4 bimodal biomass coverage | INCOMPLETE | 0.93 of 15 (rule >= 0.75) |
| all |  | M4 visitnoise mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 visitnoise biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 coupled mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M4 coupled biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| California sheephead | rw | M6 space placebo | INCOMPLETE | mass mean +0.02, 0/5 exclude zero; biomass mean +0.27, 1/5 exclude zero |
| California sheephead | rw | M7 mass predictive check (contrasts) | FAIL | 8 of 11 outside: sd_log|KFM, q05_log|KFM, q95_log|KFM, sd_log|LTER, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): sd_log_n2to9|KFM, q95_log_n2to9|KFM, sd_log_n10plus|KFM, q05_log_n10plus|KFM, q95_log_n10plus|KFM, q95_log_n1|LTER, sd_log_n2to9|LTER, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO, q05_log_n10plus|PISCO, q95_log_n10plus|PISCO |
| California sheephead | rw | M8 held-out size groups | PASS | 0.89, 0.91 |
| all | rw | M7 mass predictive check (pooled) | INCOMPLETE | 8 of 11 statistics outside (rule <= 10%), 1 contrast statistics outside (rule 0) |

## F3 attempt 2 as run (lobster, urchins, kelp + sheephead without Webster's Arch)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | R9 sizes used | REPORTED | only animals measured at the station itself; no borrowed or calibrated sizes (data_mass.py) |
| all |  | M1 convergence | INCOMPLETE | lob rw s1: 1.007/778/0; lob rw s2: 1.005/738/0; lob pw s1: 1.006/743/0; shp rw s1: 1.007/427/0; shp rw s2: not returned; shp pw s1: 1.006/502/0; pur rw s1: 1.019/302/0; pur rw s2: 1.011/248/0; pur pw s1: 1.019/430/0; red rw s1: 1.012/799/0; red rw s2: 1.005/745/0; red pw s1: 1.007/1017/0; kelp rw s1: 1.005/749/0; kelp rw s2: 1.008/789/0; kelp pw s1: 1.004/907/0 |
| all |  | M2 seeds agree | INCOMPLETE | lob 0.015; pur 0.011; red 0.006; kelp 0.008 |
| Spiny lobster | rw | effects (main fit) | REPORTED | total +1.06 [+0.56, +1.53]; mass +0.32 [+0.10, +0.56]; biomass +1.38 [+0.82, +1.88] |
| Spiny lobster | pw | effects (main fit) | REPORTED | total +1.04 [+0.56, +1.52]; mass +0.25 [-0.02, +0.48]; biomass +1.28 [+0.74, +1.83] |
| California sheephead | rw | effects (main fit) | REPORTED | total +0.19 [-0.05, +0.44]; mass +0.09 [-0.12, +0.31]; biomass +0.28 [-0.06, +0.59] |
| California sheephead | pw | effects (main fit) | REPORTED | total +0.14 [-0.07, +0.37]; mass +0.05 [-0.09, +0.22]; biomass +0.18 [-0.08, +0.46] |
| Purple urchin | rw | effects (main fit) | REPORTED | total -0.86 [-1.69, -0.06]; mass +0.21 [-0.06, +0.46]; biomass -0.65 [-1.50, +0.23] |
| Purple urchin | pw | effects (main fit) | REPORTED | total -0.30 [-0.96, +0.28]; mass +0.09 [-0.08, +0.33]; biomass -0.21 [-0.92, +0.40] |
| Red urchin | rw | effects (main fit) | REPORTED | total -0.54 [-1.02, -0.03]; mass +0.47 [+0.20, +0.77]; biomass -0.07 [-0.65, +0.50] |
| Red urchin | pw | effects (main fit) | REPORTED | total -0.23 [-0.67, +0.16]; mass +0.31 [-0.04, +0.61]; biomass +0.07 [-0.47, +0.62] |
| Giant kelp (plants) | rw | effects (main fit) | REPORTED | total +0.46 [-0.12, +1.03]; mass +0.05 [-0.15, +0.26]; biomass +0.51 [-0.09, +1.13] |
| Giant kelp (plants) | pw | effects (main fit) | REPORTED | total +0.28 [-0.24, +0.79]; mass -0.00 [-0.18, +0.19]; biomass +0.27 [-0.26, +0.85] |
| all |  | M3 std mass coverage | PASS | 0.96 of 100 (rule >= 0.84) |
| all |  | M3 std biomass coverage | PASS | 0.84 of 100 (rule >= 0.84) |
| all |  | M3 null mass coverage | PASS | 0.97 of 100 (rule >= 0.84) |
| all |  | M3 null biomass coverage | PASS | 0.86 of 100 (rule >= 0.84) |
| all |  | M3 null mass intervals excluding zero | PASS | 0.03 of 100 (rule <= 0.16) |
| all |  | M3 trend mass coverage | PASS | 0.91 of 100 (rule >= 0.84) |
| all |  | M3 trend biomass coverage | PASS | 0.84 of 100 (rule >= 0.84) |
| all |  | M3 trend mass intervals excluding zero | PASS | 0.09 of 100 (rule <= 0.16) |
| all |  | M4 bimodal mass coverage | INCOMPLETE | 0.94 of 95 (rule >= 0.84) |
| all |  | M4 bimodal biomass coverage | INCOMPLETE | 0.84 of 95 (rule >= 0.84) |
| all |  | M4 visitnoise mass coverage | INCOMPLETE | 0.93 of 80 (rule >= 0.83) |
| all |  | M4 visitnoise biomass coverage | INCOMPLETE | 0.84 of 80 (rule >= 0.83) |
| all |  | M4 coupled mass coverage | INCOMPLETE | 0.94 of 80 (rule >= 0.83) |
| all |  | M4 coupled biomass coverage | INCOMPLETE | 0.82 of 80 (rule >= 0.83) |
| Spiny lobster | rw | M6 space placebo | FAIL | mass mean -0.05, 0/10 exclude zero; biomass mean +0.31, 0/10 exclude zero |
| Spiny lobster | rw | R8 effect against placebos | REPORTED | mass observed +0.32, placebos mean -0.05 SD 0.10, 0 of 10 at least as large, observed minus placebo mean +0.38; biomass observed +1.38, placebos mean +0.31 SD 0.24, 0 of 10 at least as large, observed minus placebo mean +1.08 |
| Spiny lobster | rw | M7 mass predictive check (contrasts) | FAIL | 3 of 8 outside: q95_log|LTER, sd_log|PISCO, contrast_after_minus_before; size strata outside (reported): q95_log_n2to9|LTER, sd_log_n10plus|LTER, q95_log_n10plus|LTER, sd_log_n1|PISCO, q05_log_n1|PISCO, q05_log_n2to9|PISCO |
| Spiny lobster | rw | M8 held-out size groups | PASS | 0.94, 0.94 |
| Spiny lobster | rw | M9 leave one MPA out | PASS | total largest shift -0.20; mass largest shift -0.07; biomass largest shift -0.20; 13 of 13 runs |
| California sheephead | rw | M6 space placebo | INCOMPLETE | mass mean +0.02, 0/5 exclude zero; biomass mean +0.27, 1/5 exclude zero |
| California sheephead | rw | M7 mass predictive check (contrasts) | FAIL | 8 of 11 outside: sd_log|KFM, q05_log|KFM, q95_log|KFM, sd_log|LTER, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): sd_log_n2to9|KFM, q95_log_n2to9|KFM, sd_log_n10plus|KFM, q05_log_n10plus|KFM, q95_log_n10plus|KFM, q95_log_n1|LTER, sd_log_n2to9|LTER, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO, q05_log_n10plus|PISCO, q95_log_n10plus|PISCO |
| California sheephead | rw | M8 held-out size groups | PASS | 0.89, 0.91 |
| Purple urchin | rw | M5 time placebo | FAIL | total -0.88 [-2.24, +0.48]; mass -0.68 [-1.41, +0.09]; biomass -1.56 [-3.12, -0.01] |
| Purple urchin | pw | M5 time placebo | PASS | total -0.42 [-1.60, +0.47]; mass -0.22 [-0.76, +0.21]; biomass -0.64 [-1.87, +0.43] |
| Purple urchin | rw | M6 space placebo | PASS | mass mean +0.08, 0/10 exclude zero; biomass mean +0.11, 0/10 exclude zero |
| Purple urchin | rw | R8 effect against placebos | REPORTED | mass observed +0.21, placebos mean +0.08 SD 0.15, 1 of 10 at least as large, observed minus placebo mean +0.12; biomass observed -0.65, placebos mean +0.11 SD 0.17, 0 of 10 at least as large, observed minus placebo mean -0.76 |
| Purple urchin | rw | M7 mass predictive check (contrasts) | FAIL | 4 of 11 outside: sd_log|KFM, q95_log|KFM, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): sd_log_n10plus|KFM, q95_log_n10plus|KFM, q05_log_n1|LTER, q95_log_n1|LTER, sd_log_n1|PISCO, q05_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO |
| Purple urchin | rw | M8 held-out size groups | PASS | 0.92, 0.94 |
| Purple urchin | rw | M9 leave one MPA out | PASS | total largest shift -0.19; mass largest shift +0.08; biomass largest shift +0.20; 13 of 13 runs |
| Red urchin | rw | M5 time placebo | PASS | total -0.26 [-1.10, +0.56]; mass +0.01 [-0.75, +0.80]; biomass -0.25 [-1.48, +0.85] |
| Red urchin | pw | M5 time placebo | PASS | total -0.10 [-0.62, +0.39]; mass -0.00 [-0.37, +0.36]; biomass -0.10 [-0.73, +0.55] |
| Red urchin | rw | M6 space placebo | PASS | mass mean +0.11, 0/10 exclude zero; biomass mean -0.02, 0/10 exclude zero |
| Red urchin | rw | R8 effect against placebos | REPORTED | mass observed +0.47, placebos mean +0.11 SD 0.14, 0 of 10 at least as large, observed minus placebo mean +0.36; biomass observed -0.07, placebos mean -0.02 SD 0.12, 3 of 10 at least as large, observed minus placebo mean -0.06 |
| Red urchin | rw | M7 mass predictive check (contrasts) | FAIL | 8 of 11 outside: q05_log|KFM, q95_log|KFM, q05_log|LTER, q95_log|LTER, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO, contrast_after_minus_before; size strata outside (reported): q05_log_n10plus|KFM, q95_log_n10plus|KFM, q05_log_n1|LTER, q95_log_n1|LTER, q95_log_n2to9|LTER, sd_log_n10plus|LTER, q05_log_n10plus|LTER, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q05_log_n2to9|PISCO, q95_log_n2to9|PISCO, sd_log_n10plus|PISCO, q95_log_n10plus|PISCO |
| Red urchin | rw | M8 held-out size groups | PASS | 0.91, 0.91 |
| Red urchin | rw | M9 leave one MPA out | INCOMPLETE | total largest shift +0.13; mass largest shift -0.06; biomass largest shift +0.17; 12 of 13 runs |
| Giant kelp (plants) | rw | M5 time placebo | PASS | total -1.11 [-5.33, +3.52]; mass +0.04 [-1.17, +1.13]; biomass -1.06 [-5.05, +3.80] |
| Giant kelp (plants) | pw | M5 time placebo | PASS | total -0.04 [-1.90, +1.71]; mass -0.00 [-0.47, +0.48]; biomass -0.04 [-1.91, +1.79] |
| Giant kelp (plants) | rw | M6 space placebo | FAIL | mass mean -0.22, 2/10 exclude zero; biomass mean -0.55, 1/10 exclude zero |
| Giant kelp (plants) | rw | R8 effect against placebos | REPORTED | mass observed +0.05, placebos mean -0.22 SD 0.09, 0 of 10 at least as large, observed minus placebo mean +0.27; biomass observed +0.51, placebos mean -0.55 SD 0.18, 0 of 10 at least as large, observed minus placebo mean +1.06 |
| Giant kelp (plants) | rw | M7 mass predictive check (contrasts) | PASS | 4 of 8 outside: q95_log|KFM, sd_log|PISCO, q05_log|PISCO, q95_log|PISCO; size strata outside (reported): q95_log_n2to9|KFM, q95_log_n10plus|KFM, q05_log_n1|PISCO, q95_log_n1|PISCO, sd_log_n2to9|PISCO, q95_log_n2to9|PISCO, q05_log_n10plus|PISCO |
| Giant kelp (plants) | rw | M8 held-out size groups | PASS | 0.92, 0.89 |
| Giant kelp (plants) | rw | M9 leave one MPA out | PASS | total largest shift +0.17; mass largest shift +0.08; biomass largest shift +0.20; 13 of 13 runs |
| Purple urchin | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Purple urchin | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Red urchin | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Red urchin | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Giant kelp (plants) | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Giant kelp (plants) | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| California sheephead | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| California sheephead | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| all | rw | M7 mass predictive check (pooled) | FAIL | 27 of 49 statistics outside (rule <= 10%), 4 contrast statistics outside (rule 0) |

## F3 attempt 3: skewnorm_ind (23 Nov R6, approved exception)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | R9 sizes used | REPORTED | only animals measured at the station itself; no borrowed or calibrated sizes (data_mass.py) |
| all |  | M1 convergence | INCOMPLETE | lob rw s1: 1.007/919/1; lob rw s2: 1.004/868/0; lob pw s1: 1.010/716/0; shp rw s1: not returned; shp rw s2: not returned; shp pw s1: not returned; pur rw s1: not returned; pur rw s2: not returned; pur pw s1: not returned; red rw s1: not returned; red rw s2: not returned; red pw s1: not returned; kelp rw s1: 1.010/514/0; kelp rw s2: 1.007/665/0; kelp pw s1: 1.008/739/0 |
| all |  | M2 seeds agree | INCOMPLETE | lob 0.013; kelp 0.009 |
| Spiny lobster | rw | effects (main fit) | REPORTED | total +1.06 [+0.58, +1.55]; mass +0.37 [+0.13, +0.59]; biomass +1.43 [+0.90, +1.96] |
| Spiny lobster | pw | effects (main fit) | REPORTED | total +1.04 [+0.56, +1.54]; mass +0.28 [-0.01, +0.53]; biomass +1.32 [+0.75, +1.88] |
| Giant kelp (plants) | rw | effects (main fit) | REPORTED | total +0.46 [-0.11, +1.05]; mass +0.05 [-0.16, +0.25]; biomass +0.51 [-0.09, +1.13] |
| Giant kelp (plants) | pw | effects (main fit) | REPORTED | total +0.28 [-0.23, +0.79]; mass -0.01 [-0.19, +0.17]; biomass +0.27 [-0.26, +0.83] |
| all |  | M3 std mass coverage | INCOMPLETE | 0.86 of 36 (rule >= 0.80) |
| all |  | M3 std biomass coverage | INCOMPLETE | 0.83 of 36 (rule >= 0.80) |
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
| Purple urchin | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Purple urchin | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Red urchin | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Red urchin | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Giant kelp (plants) | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Giant kelp (plants) | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| California sheephead | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| California sheephead | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |

## F5 FINAL ROUND: mass, skewnorm_ind + cluster trends (24 Nov R10-R13)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| all |  | R9 sizes used | REPORTED | only animals measured at the station itself; no borrowed or calibrated sizes (data_mass.py) |
| all |  | M1 convergence | INCOMPLETE | lob rw s1: not returned; lob rw s2: not returned; lob pw s1: not returned; shp rw s1: not returned; shp rw s2: not returned; shp pw s1: not returned; pur rw s1: not returned; pur rw s2: not returned; pur pw s1: not returned; red rw s1: not returned; red rw s2: not returned; red pw s1: not returned; kelp rw s1: not returned; kelp rw s2: not returned; kelp pw s1: not returned |
| all |  | M2 seeds agree | INCOMPLETE |  |
| all |  | M3 std mass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
| all |  | M3 std biomass coverage | INCOMPLETE | nan of 0 (rule >= 0.30) |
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
| Purple urchin | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Purple urchin | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Red urchin | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Red urchin | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Giant kelp (plants) | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| Giant kelp (plants) | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| California sheephead | rw | R7 KFM sizes left out | INCOMPLETE | fit not returned |
| California sheephead | pw | R7 KFM sizes left out | INCOMPLETE | fit not returned |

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
| Kelp canopy, amount when present | rw | C3 calibration std | INCOMPLETE | 17 of 20 |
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
| Kelp canopy, presence | rw | C3 calibration std | INCOMPLETE | 17 of 20 |
| Kelp canopy, presence | rw | C3 calibration null | INCOMPLETE | 0 of 20 |

## F4 attempt 2: identified two-part canopy

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Kelp canopy, amount when present | rw | C2 convergence | FAIL | 1.014/352/0 |
| Kelp canopy, amount when present | rw | E10 | REPORTED | +0.607 [-0.018, +1.179] |
| Kelp canopy, amount when present | rw | C4 shuffles R1a bias | PASS | mean +0.006, SD 0.223, n 39 |
| Kelp canopy, amount when present | rw | C4 shuffles R1b calibration | FAIL | 97% of intervals cover zero; randomization p 0.025 |
| Kelp canopy, amount when present | rw | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, amount when present | piecewise | C2 convergence | FAIL | 1.010/304/0 |
| Kelp canopy, amount when present | piecewise | E10 | REPORTED | +0.344 [-0.163, +0.908] |
| Kelp canopy, amount when present | piecewise | C4 shuffles R1a bias | PASS | mean +0.008, SD 0.142, n 36 |
| Kelp canopy, amount when present | piecewise | C4 shuffles R1b calibration | FAIL | 100% of intervals cover zero; randomization p 0.054 |
| Kelp canopy, amount when present | piecewise | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, amount when present | rw | C6 seeds | PASS | 0.001 |
| Kelp canopy, amount when present | rw | C3 calibration std | PASS | cover truth 19/20; exclude zero 10/20 |
| Kelp canopy, amount when present | rw | C3 calibration null | PASS | cover truth 19/20; exclude zero 1/20 |
| Kelp canopy, amount when present | rw | C7 leave one MPA out | PASS | 18 runs, largest shift -0.13 |
| Kelp canopy, amount when present | rw | C9 predictive (absence and positive) | REPORTED | 24 of 82 outside: positive_log_q05|all, positive_log_q50|all, positive_log_q95|all, positive_log_sd|quarter_1, positive_log_q05|quarter_1, positive_log_q50|quarter_1, positive_log_q95|quarter_1, positive_log_sd|quarter_2, positive_log_q05|quarter_2, positive_log_q50|quarter_2, positive_log_q95|quarter_2, positive_log_q05|protected_before |
| Kelp canopy, presence | rw | C2 convergence | FAIL | 1.014/352/0 |
| Kelp canopy, presence | rw | E10 | REPORTED | +0.976 [-0.359, +2.276] |
| Kelp canopy, presence | rw | C4 shuffles R1a bias | FAIL | mean +0.285, SD 0.529, n 39 |
| Kelp canopy, presence | rw | C4 shuffles R1b calibration | PASS | 95% of intervals cover zero; randomization p 0.150 |
| Kelp canopy, presence | rw | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, presence | piecewise | C2 convergence | FAIL | 1.010/304/0 |
| Kelp canopy, presence | piecewise | E10 | REPORTED | +0.394 [-0.496, +1.402] |
| Kelp canopy, presence | piecewise | C4 shuffles R1a bias | FAIL | mean +0.183, SD 0.274, n 36 |
| Kelp canopy, presence | piecewise | C4 shuffles R1b calibration | FAIL | 100% of intervals cover zero; randomization p 0.216 |
| Kelp canopy, presence | piecewise | C5 time placebo | PASS | 4 of 4 cover zero |
| Kelp canopy, presence | rw | C6 seeds | PASS | 0.021 |
| Kelp canopy, presence | rw | C3 calibration std | PASS | cover truth 16/20; exclude zero 6/20 |
| Kelp canopy, presence | rw | C3 calibration null | PASS | cover truth 16/20; exclude zero 4/20 |
| Kelp canopy, presence | rw | C7 leave one MPA out | PASS | 18 runs, largest shift -0.52 |

## F4 attempt 2, longer chains (C2 and C6 only; other checks are in the block above)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Kelp canopy, amount when present | rw | C2 convergence | PASS | 1.005/700/0 |
| Kelp canopy, amount when present | rw | E10 | REPORTED | +0.610 [+0.012, +1.227] |
| Kelp canopy, amount when present | rw | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, amount when present | piecewise | C2 convergence | PASS | 1.004/695/0 |
| Kelp canopy, amount when present | piecewise | E10 | REPORTED | +0.338 [-0.160, +0.935] |
| Kelp canopy, amount when present | piecewise | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, amount when present | rw | C6 seeds | PASS | 0.006 |
| Kelp canopy, amount when present | rw | C3 calibration std | INCOMPLETE | 0 of 20 |
| Kelp canopy, amount when present | rw | C3 calibration null | INCOMPLETE | 0 of 20 |
| Kelp canopy, amount when present | rw | C9 predictive (absence and positive) | REPORTED | 26 of 82 outside: positive_log_q05|all, positive_log_q50|all, positive_log_q95|all, positive_log_sd|quarter_1, positive_log_q05|quarter_1, positive_log_q50|quarter_1, positive_log_q95|quarter_1, positive_log_sd|quarter_2, positive_log_q05|quarter_2, positive_log_q50|quarter_2, positive_log_q95|quarter_2, positive_log_q05|protected_before |
| Kelp canopy, presence | rw | C2 convergence | PASS | 1.005/700/0 |
| Kelp canopy, presence | rw | E10 | REPORTED | +0.990 [-0.382, +2.259] |
| Kelp canopy, presence | rw | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, presence | piecewise | C2 convergence | PASS | 1.004/695/0 |
| Kelp canopy, presence | piecewise | E10 | REPORTED | +0.405 [-0.450, +1.441] |
| Kelp canopy, presence | piecewise | C4 shuffles | INCOMPLETE | 0 usable |
| Kelp canopy, presence | rw | C6 seeds | PASS | 0.005 |
| Kelp canopy, presence | rw | C3 calibration std | INCOMPLETE | 0 of 20 |
| Kelp canopy, presence | rw | C3 calibration null | INCOMPLETE | 0 of 20 |

## F5 FINAL ROUND: canopy with cluster trend

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Kelp canopy, amount when present | rw | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, amount when present | piecewise | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, amount when present | rw | C3 calibration std | INCOMPLETE | 0 of 20 |
| Kelp canopy, amount when present | rw | C3 calibration null | INCOMPLETE | 0 of 20 |
| Kelp canopy, presence | rw | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, presence | piecewise | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, presence | rw | C3 calibration std | INCOMPLETE | 0 of 20 |
| Kelp canopy, presence | rw | C3 calibration null | INCOMPLETE | 0 of 20 |

## F5 FINAL ROUND: canopy, longer chains (C2 and C6 only)

| Response | Curve | Check | Result | Detail |
|---|---|---|---|---|
| Kelp canopy, amount when present | rw | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, amount when present | piecewise | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, amount when present | rw | C3 calibration std | INCOMPLETE | 0 of 20 |
| Kelp canopy, amount when present | rw | C3 calibration null | INCOMPLETE | 0 of 20 |
| Kelp canopy, presence | rw | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, presence | piecewise | C2 convergence | INCOMPLETE | not returned |
| Kelp canopy, presence | rw | C3 calibration std | INCOMPLETE | 0 of 20 |
| Kelp canopy, presence | rw | C3 calibration null | INCOMPLETE | 0 of 20 |

