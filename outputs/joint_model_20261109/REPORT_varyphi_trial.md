# Urchin count-dispersion trial

The three count models use the same retained units, sites, years and recovery-curve settings. Every observed check is verified against the source-unit audit. The candidate lets positive-count dispersion vary with the fitted unit count; it retains the hurdle zero process.

Status: **all 12 matched fits available**.

| Taxon | Curve | Count model | Worst R-hat | Minimum effective sample | Divergences | Zero-share misses | Upper-tail misses | Mixed-visit misses |
|---|---|---|---:|---:|---:|---:|---:|---:|
| pur | rw | nb | 1.004 | 1272 | 0 | 3/3 | 3/3 | 1/3 |
| pur | rw | hurdle | 1.004 | 1236 | 0 | 0/3 | 3/3 | 2/3 |
| pur | rw | hurdle_varyphi | 1.004 | 1151 | 0 | 0/3 | 2/3 | 1/3 |
| pur | pw | nb | 1.002 | 1738 | 0 | 3/3 | 3/3 | 2/3 |
| pur | pw | hurdle | 1.004 | 1503 | 0 | 0/3 | 3/3 | 1/3 |
| pur | pw | hurdle_varyphi | 1.005 | 1295 | 0 | 0/3 | 2/3 | 1/3 |
| red | rw | nb | 1.013 | 799 | 0 | 2/3 | 2/3 | 2/3 |
| red | rw | hurdle | 1.004 | 1130 | 0 | 0/3 | 3/3 | 1/3 |
| red | rw | hurdle_varyphi | 1.004 | 1249 | 0 | 0/3 | 2/3 | 1/3 |
| red | pw | nb | 1.008 | 947 | 0 | 2/3 | 2/3 | 2/3 |
| red | pw | hurdle | 1.011 | 828 | 0 | 0/3 | 3/3 | 1/3 |
| red | pw | hurdle_varyphi | 1.009 | 846 | 0 | 0/3 | 2/3 | 1/3 |

| Model | Empty units outside 90% | Upper tails outside 90% | Mixed visits outside 90% |
|---|---:|---:|---:|
| nb | 10/12 | 10/12 | 7/12 |
| hurdle | 0/12 | 12/12 | 5/12 |
| hurdle_varyphi | 0/12 | 8/12 | 4/12 |

The upper-tail misses differ in size. Percent differences below compare the observed 99th percentile with the candidate's replicated median; they do not change the stated gate.

| Taxon | Curve | Program | Observed versus replicated median | Position relative to 90% range |
|---|---|---|---:|---|
| pur | rw | KFM | -5.3% | 0.9% below |
| pur | rw | LTER | +1.3% | inside |
| pur | rw | PISCO | -16.4% | 6.7% below |
| pur | pw | KFM | -5.4% | 0.3% below |
| pur | pw | LTER | +1.5% | inside |
| pur | pw | PISCO | -16.5% | 8.0% below |
| red | rw | KFM | +5.8% | 1.9% above |
| red | rw | LTER | -7.5% | inside |
| red | rw | PISCO | -9.7% | 0.1% below |
| red | pw | KFM | +5.8% | 0.5% above |
| red | pw | LTER | -7.5% | inside |
| red | pw | PISCO | -8.7% | 1.0% below |

The candidate's ten-year E10 is a change in latent positive-count intensity. It is not directly comparable with the negative-binomial change in expected observed density. A lower predictive miss count alone is insufficient: inspect the direction of every miss, within-visit dispersion by count level, held-out counts and known-zero calibration before adopting a model.

Detail: `outputs/joint_model_20261109/validation/varyphi_trial_detail.csv`. Rebuild with `python3 code/joint_model/report_varyphi.py`.
