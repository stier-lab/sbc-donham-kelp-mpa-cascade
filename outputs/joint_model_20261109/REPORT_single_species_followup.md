# Single-species count follow-up

Validated 8/8 full count-prediction fits and 72 source statistics. Found 48/48 holdout files and 4/4 kelp bridge fits.

Every reported full fit passed the stated convergence screen. Count prediction uses the same retained source units; holdout scores pair identical withheld unit IDs within each seed. A held-out unit shares a survey cell with training units, so this measures count prediction within sampled cells, not transfer to new places or years.

| Response | Curve | Family | Missed observed summaries |
|---|---|---|---:|
| lob | rw | hurdle | 0/9: none |
| lob | rw | hurdle_varyphi | 0/9: none |
| lob | piecewise | hurdle | 0/9: none |
| lob | piecewise | hurdle_varyphi | 0/9: none |
| shp | rw | hurdle | 1/9: mixed_visit_share / PISCO |
| shp | rw | hurdle_varyphi | 1/9: mixed_visit_share / PISCO |
| shp | piecewise | hurdle | 1/9: mixed_visit_share / PISCO |
| shp | piecewise | hurdle_varyphi | 1/9: mixed_visit_share / PISCO |

Paired held-out mean log-score gains per survey unit; positive favors the first family:

| Response | Curve | Comparison | Splits | Mean gain (range across splits) |
|---|---|---|---:|---:|
| lob | piecewise | hurdle − nb | 4/4 | +0.0035 (-0.0023 to +0.0076) |
| lob | piecewise | hurdle_varyphi − hurdle | 4/4 | +0.0022 (+0.0014 to +0.0032) |
| lob | piecewise | hurdle_varyphi − nb | 4/4 | +0.0057 (+0.0004 to +0.0090) |
| lob | rw | hurdle − nb | 4/4 | +0.0031 (-0.0029 to +0.0070) |
| lob | rw | hurdle_varyphi − hurdle | 4/4 | +0.0025 (+0.0009 to +0.0039) |
| lob | rw | hurdle_varyphi − nb | 4/4 | +0.0055 (+0.0003 to +0.0088) |
| shp | piecewise | hurdle − nb | 4/4 | +0.0036 (+0.0011 to +0.0071) |
| shp | piecewise | hurdle_varyphi − hurdle | 4/4 | +0.0009 (-0.0003 to +0.0018) |
| shp | piecewise | hurdle_varyphi − nb | 4/4 | +0.0046 (+0.0023 to +0.0083) |
| shp | rw | hurdle − nb | 4/4 | +0.0042 (+0.0017 to +0.0089) |
| shp | rw | hurdle_varyphi − hurdle | 4/4 | -0.0004 (-0.0011 to +0.0003) |
| shp | rw | hurdle_varyphi − nb | 4/4 | +0.0038 (+0.0015 to +0.0084) |

Kelp after-year expected-count protected/reference log levels on the same 19 histories (descriptive levels, not protection effects):

| Curve | Family | Mean [90% interval] |
|---|---|---:|
| rw | nb | +0.555 [+0.484, +0.630] |
| rw | hurdle | +0.501 [+0.422, +0.568] |
| rw | hurdle_varyphi | +0.505 [+0.429, +0.590] |
| piecewise | hurdle_varyphi | +0.496 [+0.419, +0.556] |

The piecewise negative-binomial and simple-hurdle levels are in `REPORT_single_species_kelp_bridge.md`. Count prediction and held-out score do not calibrate protection effects. Do not promote a likelihood or change the paper from this report alone.

Rebuild: `python3 code/joint_model/report_single_species_followup.py`.
