# Expected-count protection contribution

4 of 4 four-chain fits returned. For each posterior draw, the model predicts the same surveyed physical units twice: with its fitted protection term and with that term set to zero. The table gives the difference in after-year protected/reference log levels, averaging the retained comparison histories equally.

| Taxon | Recovery curve | Histories | Mean difference [90% interval] | Numerical check |
|---|---|---:|---:|---|
| lob | rw | 19 | +0.748 [+0.289, +1.220] | pass |
| lob | piecewise | 19 | +0.736 [+0.182, +1.279] | pass |
| shp | rw | 24 | +0.331 [+0.071, +0.635] | pass |
| shp | piecewise | 24 | +0.230 [-0.019, +0.482] | pass |

The same contrast, averaged separately over histories with matched pre-protection years (before–after) and histories surveyed only after designation (post-only):

| Taxon | Recovery curve | Before–after histories | Post-only histories |
|---|---|---:|---:|
| lob | rw | +0.606 [+0.079, +1.055], n = 9 | +0.875 [+0.385, +1.495], n = 10 |
| lob | piecewise | +0.654 [+0.026, +1.499], n = 9 | +0.810 [+0.144, +1.373], n = 10 |
| shp | rw | +0.381 [+0.114, +0.762], n = 12 | +0.281 [-0.056, +0.609], n = 12 |
| shp | piecewise | +0.273 [-0.033, +0.597], n = 12 | +0.187 [-0.157, +0.534], n = 12 |

This is a model-implied contrast conditional on the fitted site histories. It cannot establish that the difference was caused by protection, especially at reserves with no matched pre-protection survey history. Count prediction and known-zero calibration remain separate readiness checks.
