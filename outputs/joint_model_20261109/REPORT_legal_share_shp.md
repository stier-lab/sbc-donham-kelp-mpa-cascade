# R32: share of measured sheephead at or above legal size (30.48 cm total length)

Rules: `docs/FIXES_PLAN_20261117.md`, 4 Dec 11:20, unchanged. Review only. INCOMPLETE means runs are missing, never a pass.
E10 is the log odds ratio of being legal, protected relative to reference, 10 years after protection.

| Check | Curve | Result | Detail |
|---|---|---|---|
| L1 convergence |  | FAIL | rw s1: 1.004/1799/0; rw s2: 304085.781/2/0; pw s1: 1.002/2284/0 |
| L2 seeds agree | rw | FAIL | 0.210 |
| E10 (main fit) | rw | REPORTED | +0.63; 90% [+0.19, +1.07]; 95% [+0.09, +1.16]; P(>0) 0.988; odds ratio 1.88; share at the reference baseline 0.29, protected at 10 years 0.44; 24616 animals, 6520 groups, 133 stations |
| L5 label permutation | rw | PASS | 19 usable, mean +0.067 (SD 0.185), 0 at least as large as +0.630 |
| L7 predictive check | rw | PASS | contrast observed +0.152, replicates [+0.135, +0.167]; 0 of 9 shares outside: none |
| E10 (main fit) | pw | REPORTED | +0.56; 90% [+0.09, +1.00]; 95% [+0.01, +1.09]; P(>0) 0.980; odds ratio 1.75; share at the reference baseline 0.29, protected at 10 years 0.42; 24616 animals, 6520 groups, 133 stations |
| L5 label permutation | pw | PASS | 20 usable, mean +0.033 (SD 0.110), 0 at least as large as +0.562 |
| L7 predictive check | pw | PASS | contrast observed +0.152, replicates [+0.136, +0.167]; 0 of 9 shares outside: none |
| L6 reference-only placebo | rw | PASS | 10 usable, mean +0.101 (SD 0.511) against observed +0.630; 1 intervals exclude zero |
| L9 leave one MPA out | rw | REPORTED | 17 of 17 runs; largest shift +0.18 (without Campus Point SMCA); range +0.49 to +0.81 |
| L3 calibration, fitted effect | rw | PASS | cover truth 18/20; exclude zero 12/20; mean error -0.140; 20 with R-hat <= 1.05 |
| L3 calibration, null effect | rw | PASS | cover truth 18/20; exclude zero 2/20; mean error +0.037; 20 with R-hat <= 1.05 |
