# Conditional known-zero refits

120 of 120 planned four-chain fits returned. Source hashes, physical-unit counts, zero truth, fitting settings and numerical diagnostics are checked per result.

| Taxon | Recovery curve | Numerically usable | Zero within 90% interval | Mean signed effect | Mean interval width |
|---|---|---:|---:|---:|---:|
| lob | rw | 20/20 (20 returned) | 19/20 | +0.135 | 0.800 |
| lob | piecewise | 20/20 (20 returned) | 20/20 | +0.066 | 0.593 |
| shp | rw | 20/20 (20 returned) | 18/20 | +0.117 | 0.496 |
| shp | piecewise | 20/20 (20 returned) | 20/20 | +0.063 | 0.375 |
| kelp | rw | 16/20 (20 returned) | 16/16 | +0.120 | 0.750 |
| kelp | piecewise | 19/20 (20 returned) | 19/19 | +0.063 | 0.589 |

This is a conditional stress test. The source holds nuisance and site histories from a fit to the observed data while setting its modeled protection term to zero. It does not reproduce independent site assignment or validate causal identification. Results from numerically unusable fits remain in the detail CSV and are excluded from the coverage fractions above. No manuscript result changes follow from this table alone.
