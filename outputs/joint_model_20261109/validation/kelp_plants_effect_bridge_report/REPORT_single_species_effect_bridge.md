# Expected-count protection contribution

2 of 2 four-chain fits returned. For each posterior draw, the model predicts the same surveyed physical units twice: with its fitted protection term and with that term set to zero. The table gives the difference in after-year protected/reference log levels, averaging the retained comparison histories equally.

| Taxon | Recovery curve | Histories | Mean difference [90% interval] | Numerical check |
|---|---|---:|---:|---|
| kelp | rw | 17 | +0.703 [+0.194, +1.139] | pass |
| kelp | piecewise | 17 | +0.642 [+0.199, +1.191] | fail |

The same contrast, averaged separately over histories with matched pre-protection years (before–after) and histories surveyed only after designation (post-only):

| Taxon | Recovery curve | Before–after histories | Post-only histories |
|---|---|---:|---:|
| kelp | rw | +0.512 [-0.053, +1.054], n = 8 | +0.873 [+0.251, +1.450], n = 9 |
| kelp | piecewise | +0.437 [+0.003, +1.065], n = 8 | +0.825 [+0.277, +1.511], n = 9 |

This is a model-implied contrast conditional on the fitted site histories. It cannot establish that the difference was caused by protection, especially at reserves with no matched pre-protection survey history. Count prediction and known-zero calibration remain separate readiness checks.
