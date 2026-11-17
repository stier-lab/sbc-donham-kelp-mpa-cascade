# Provisional known-zero siting simulations

The source protection effect is zero in every run. Station-slope histories add a random slope at each station; continuing-pretrend histories give protected stations at before-and-after reserves an additional slope that persists after designation. The pretrend source is fitted both with a flat baseline and with a pretrend term, using the same seed and survey layout.

Status: **240 of 240 full results available**; 52 same-seed longer-chain repairs incorporated. Usability requires R-hat ≤ 1.05 and divergences ≤ 1% of retained draws.

| Taxon | Curve | Source / fit | Usable / 20 | 90% intervals covering zero | Mean signed error | Mean interval width |
|---|---|---|---:|---:|---:|---:|
| pur | rw | slope | 20/20 | 17/20 | +0.050 | 1.172 |
| pur | rw | preflat | 20/20 | 13/20 | +0.406 | 1.141 |
| pur | rw | pretrend | 20/20 | 19/20 | +0.144 | 1.349 |
| pur | piecewise | slope | 20/20 | 20/20 | +0.031 | 0.908 |
| pur | piecewise | preflat | 20/20 | 19/20 | +0.274 | 0.996 |
| pur | piecewise | pretrend | 20/20 | 20/20 | +0.080 | 1.018 |
| red | rw | slope | 20/20 | 18/20 | +0.047 | 1.192 |
| red | rw | preflat | 20/20 | 14/20 | +0.389 | 1.146 |
| red | rw | pretrend | 20/20 | 19/20 | +0.112 | 1.350 |
| red | piecewise | slope | 20/20 | 20/20 | +0.025 | 0.918 |
| red | piecewise | preflat | 20/20 | 19/20 | +0.255 | 0.974 |
| red | piecewise | pretrend | 20/20 | 20/20 | +0.073 | 0.984 |

## Same-seed pretrend comparison

Each row uses only seeds where both fits are numerically usable. This compares the flat baseline with a model that carries the source pretrend forward.

| Taxon | Curve | Paired usable seeds | Flat: zero covered | Pretrend fit: zero covered | Mean estimated effect, flat / pretrend |
|---|---|---:|---:|---:|---|
| pur | rw | 20/20 | 13/20 | 19/20 | +0.406 / +0.144 |
| pur | piecewise | 20/20 | 19/20 | 20/20 | +0.274 / +0.080 |
| red | rw | 20/20 | 14/20 | 19/20 | +0.389 / +0.112 |
| red | piecewise | 20/20 | 19/20 | 20/20 | +0.255 / +0.073 |

The flat model under a continuing pretrend is deliberately misspecified. Compare it with the matched pretrend fit; do not count an apparent effect as a reserve response. These negative-binomial density-only checks cannot establish count or biomass model readiness. Original failed numerical files remain alongside the same-seed repairs; the CSV selects the repair only where one was planned. No seeds were replaced. The generator did not save a source-data checksum, so source identity beyond the recorded truth, seed and roster fields cannot be independently verified.

Per-seed results: `outputs/joint_model_20261109/validation/null_siting_trial.csv`. Rebuild with `python3 code/joint_model/report_null_siting.py`.
