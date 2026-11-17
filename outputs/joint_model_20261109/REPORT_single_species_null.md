# Single-species known-zero pretrend check

240 of 240 full fits retrieved. The simulated protection effect is zero; protected sites have a continuing pretrend.

| Response | Curve | Fit | Usable / 20 | 90% intervals covering zero | Mean fitted effect |
|---|---|---|---:|---:|---:|
| lob | rw | flat | 20/20 | 16/20 | +0.257 |
| lob | rw | pretrend | 20/20 | 20/20 | -0.105 |
| lob | piecewise | flat | 20/20 | 20/20 | +0.148 |
| lob | piecewise | pretrend | 20/20 | 20/20 | -0.040 |
| shp | rw | flat | 20/20 | 16/20 | +0.282 |
| shp | rw | pretrend | 20/20 | 20/20 | +0.020 |
| shp | piecewise | flat | 20/20 | 18/20 | +0.180 |
| shp | piecewise | pretrend | 20/20 | 20/20 | +0.011 |
| kelp | rw | flat | 20/20 | 16/20 | +0.384 |
| kelp | rw | pretrend | 20/20 | 17/20 | +0.107 |
| kelp | piecewise | flat | 20/20 | 20/20 | +0.214 |
| kelp | piecewise | pretrend | 20/20 | 20/20 | +0.031 |

## Same-seed flat and pretrend comparison

| Response | Curve | Usable pairs / 20 | Flat zero coverage | Pretrend zero coverage | Mean effect, flat / pretrend |
|---|---|---:|---:|---:|---|
| lob | rw | 20/20 | 16/20 | 20/20 | +0.257 / -0.105 |
| lob | piecewise | 20/20 | 20/20 | 20/20 | +0.148 / -0.040 |
| shp | rw | 20/20 | 16/20 | 20/20 | +0.282 / +0.020 |
| shp | piecewise | 20/20 | 18/20 | 20/20 | +0.180 / +0.011 |
| kelp | rw | 20/20 | 16/20 | 17/20 | +0.384 / +0.107 |
| kelp | piecewise | 20/20 | 20/20 | 20/20 | +0.214 / +0.031 |

Only complete cells with at least 16 numerically usable runs can be interpreted. These fits assume the current negative-binomial count likelihood; a source-data mismatch would require repeating the check. Numerical repairs retain the same simulated seed and truth and use longer warmup, more draws and tree depth 12; the attempt is marked in the CSV. No smoke fit enters this table.
