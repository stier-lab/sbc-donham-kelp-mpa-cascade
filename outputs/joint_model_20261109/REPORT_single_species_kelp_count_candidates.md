# Kelp count prediction across source and observation-model checks

8 of 8 four-chain fits retrieved and checked against retained source summaries. Every fit uses the same researcher exclusions. The plants-only rows also remove six LTER stipe stations.

| Roster | Count family | Curve | R-hat | Divergences | Depth ceiling | Missed observed statistics |
|---|---|---|---:|---:|---:|---|
| all programs | nb | rw | 1.002 | 0 | 0.000 | 7/9: zero_share / KFM, q99_count / KFM, zero_share / LTER, q99_count / LTER, mixed_visit_share / LTER, zero_share / PISCO, q99_count / PISCO |
| all programs | hurdle | rw | 1.004 | 0 | 0.000 | 2/9: mixed_visit_share / KFM, q99_count / LTER |
| all programs | hurdle_varyphi | rw | 1.004 | 0 | 0.000 | 2/9: mixed_visit_share / LTER, q99_count / PISCO |
| plants only | nb | rw | 1.008 | 0 | 0.000 | 4/6: zero_share / KFM, q99_count / KFM, zero_share / PISCO, q99_count / PISCO |
| all programs | nb | piecewise | 1.003 | 0 | 0.000 | 7/9: zero_share / KFM, q99_count / KFM, zero_share / LTER, q99_count / LTER, mixed_visit_share / LTER, zero_share / PISCO, q99_count / PISCO |
| all programs | hurdle | piecewise | 1.003 | 0 | 0.000 | 1/9: q99_count / LTER |
| all programs | hurdle_varyphi | piecewise | 1.007 | 0 | 0.001 | 3/9: mixed_visit_share / KFM, mixed_visit_share / LTER, q99_count / PISCO |
| plants only | nb | piecewise | 1.010 | 0 | 0.000 | 4/6: zero_share / KFM, q99_count / KFM, zero_share / PISCO, q99_count / PISCO |

The detailed CSV gives each observed value, its replicated 90% range and the amount outside it. Prediction on fitted surveys alone does not establish a valid protection effect. The hurdle families' latent E10 is on a different scale from the negative-binomial expected-count effect; no cross-family effect comparison is made here. Plants-only fits change station and year support.
