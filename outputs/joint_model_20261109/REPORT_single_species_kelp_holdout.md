# Held-out kelp count prediction

12 of 12 full fits retrieved; 4 of 4 matched curve/split groups complete.

The three count families use identical withheld survey units within each curve and split. Positive score gain favors the first named family. The 90% score ranges resample whole survey cells. The withheld units share cells with training units, so this checks count measurement and not transfer to new sites or years.

| Curve | Split | Hurdle minus NB | Varying-dispersion hurdle minus NB | Varying-dispersion hurdle minus hurdle |
|---|---:|---:|---:|---:|
| rw | 101 | +0.054 [+0.039, +0.069] | +0.071 [+0.054, +0.087] | +0.017 [+0.009, +0.024] |
| rw | 102 | +0.061 [+0.046, +0.077] | +0.079 [+0.061, +0.097] | +0.017 [+0.008, +0.026] |
| piecewise | 101 | +0.052 [+0.037, +0.068] | +0.070 [+0.053, +0.087] | +0.018 [+0.010, +0.025] |
| piecewise | 102 | +0.062 [+0.047, +0.078] | +0.078 [+0.060, +0.096] | +0.016 [+0.008, +0.024] |

Program-specific scores and coverage are in the CSV. Better held-out prediction alone does not clear the observed-count, causal-calibration or biological-effect gates.

Rebuild: `python3 code/joint_model/report_single_species_kelp_holdout.py`.
