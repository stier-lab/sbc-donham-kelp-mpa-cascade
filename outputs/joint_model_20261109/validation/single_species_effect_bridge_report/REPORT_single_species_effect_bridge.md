# Expected-count protection contribution

6 of 6 four-chain fits returned. For each posterior draw, the model predicts the same surveyed physical units twice: with its fitted protection term and with that term set to zero. The table gives the difference in after-year protected/reference log levels, averaging the retained comparison histories equally.

| Taxon | Recovery curve | Histories | Mean difference [90% interval] | Numerical check |
|---|---|---:|---:|---|
| lob | rw | 19 | +0.748 [+0.289, +1.220] | pass |
| lob | piecewise | 19 | +0.736 [+0.182, +1.279] | pass |
| shp | rw | 24 | +0.331 [+0.071, +0.635] | pass |
| shp | piecewise | 24 | +0.230 [-0.019, +0.482] | pass |
| kelp | rw | 19 | +0.783 [+0.229, +1.302] | pass |
| kelp | piecewise | 19 | +0.763 [+0.235, +1.313] | pass |

This is a model-implied contrast conditional on the fitted site histories. It cannot establish that the difference was caused by protection, especially at reserves with no matched pre-protection survey history. Count prediction and known-zero calibration remain separate readiness checks.
