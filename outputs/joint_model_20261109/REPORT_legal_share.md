# R30: share of measured lobsters at or above legal size (82.55 mm carapace length)

Rules: `docs/FIXES_PLAN_20261117.md`, 4 Dec 11:20, unchanged. Review only. INCOMPLETE means runs are missing, never a pass.
E10 is the log odds ratio of being legal, protected relative to reference, 10 years after protection.

| Check | Curve | Result | Detail |
|---|---|---|---|
| L1 convergence |  | PASS | rw s1: 1.003/1541/1; rw s2: 1.004/1226/1; pw s1: 1.002/1459/0 |
| L2 seeds agree | rw | PASS | 0.008 |
| E10 (main fit) | rw | REPORTED | +1.19; 90% [+0.69, +1.73]; 95% [+0.59, +1.85]; P(>0) 1.000; odds ratio 3.30; share at the reference baseline 0.15, protected at 10 years 0.37; 12195 animals, 1621 groups, 69 stations |
| L5 label permutation | rw | PASS | 20 usable, mean +0.094 (SD 0.368), 0 at least as large as +1.193 |
| L7 predictive check | rw | PASS | contrast observed +0.237, replicates [+0.203, +0.257]; 0 of 6 shares outside: none |
| E10 (main fit) | pw | REPORTED | +1.02; 90% [+0.42, +1.61]; 95% [+0.29, +1.73]; P(>0) 0.995; odds ratio 2.78; share at the reference baseline 0.15, protected at 10 years 0.32; 12195 animals, 1621 groups, 69 stations |
| L5 label permutation | pw | PASS | 20 usable, mean +0.018 (SD 0.252), 0 at least as large as +1.022 |
| L7 predictive check | pw | PASS | contrast observed +0.237, replicates [+0.201, +0.258]; 0 of 6 shares outside: none |
| L6 reference-only placebo | rw | PASS | 10 usable, mean -0.423 (SD 0.400) against observed +1.193; 0 intervals exclude zero |
| L9 leave one MPA out | rw | REPORTED | 13 of 13 runs; largest shift -0.10 (without Point Vicente SMCA); range +1.09 to +1.24 |
| L3 calibration, fitted effect | rw | PASS | cover truth 18/20; exclude zero 20/20; mean error +0.007; 19 with R-hat <= 1.05 |
| L3 calibration, null effect | rw | PASS | cover truth 19/20; exclude zero 1/20; mean error +0.041; 19 with R-hat <= 1.05 |
