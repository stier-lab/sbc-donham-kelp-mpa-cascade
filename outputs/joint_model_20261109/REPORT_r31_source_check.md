# R31: does the urchin simulator look like the data?

Rule (fixed 5 Dec 07:10, before any fit): per program, over the 20 standard simulated data sets, median simulated empty share within 0.10 of observed, and median simulated positive median within a factor of 3 of observed. INCOMPLETE means sets are missing, never a pass.

| Taxon | Program | Sets | Empty share: simulated (median) vs observed | Positive median: simulated (median) vs observed | Ratio | Result |
|---|---|---|---|---|---|---|
| Purple urchin | KFM | 13/20 | 0.074 vs 0.025 | 76.0 vs 397.0 | 0.19 | INCOMPLETE |
| Purple urchin | LTER | 13/20 | 0.109 vs 0.203 | 67.0 vs 72.0 | 0.93 | INCOMPLETE |
| Purple urchin | PISCO | 13/20 | 0.012 vs 0.026 | 670.0 vs 556.0 | 1.21 | INCOMPLETE |
| Red urchin | KFM | 20/20 | 0.086 vs 0.013 | 34.8 vs 97.0 | 0.36 | PASS |
| Red urchin | LTER | 20/20 | 0.178 vs 0.377 | 28.2 vs 13.5 | 2.09 | FAIL (generator unlike the data) |
| Red urchin | PISCO | 20/20 | 0.014 vs 0.019 | 270.5 vs 274.0 | 0.99 | PASS |

## Convergence of the standard sets

- Purple urchin: 13 of 20 standard sets back; 11 with R-hat <= 1.05; 0 meet the strict rule.
- Red urchin: 20 of 20 standard sets back; 7 with R-hat <= 1.05; 0 meet the strict rule.
