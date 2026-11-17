# Held-out kelp count prediction

8 of 8 full fits retrieved; 4 of 4 matched curve/split groups complete.

The two count families use identical withheld survey units within each curve and split on the 11,660-unit roster without 6 omitted stations. Positive score gain favors the first named family. The 90% score ranges resample whole survey cells. The withheld units share cells with training units, so this checks count measurement and not transfer to new sites or years.

| Curve | Split | Pair | Score gain per withheld unit [cell-bootstrap 90% range] |
|---|---:|---|---:|
| rw | 101 | hurdle minus nb | +0.042 [+0.025, +0.058] |
| rw | 102 | hurdle minus nb | +0.040 [+0.025, +0.056] |
| piecewise | 101 | hurdle minus nb | +0.041 [+0.024, +0.058] |
| piecewise | 102 | hurdle minus nb | +0.040 [+0.024, +0.056] |

All matched groups are complete. Program-specific scores and coverage are in the CSV. Better held-out prediction alone does not clear the observed-count or known-zero gates.

Rebuild: `python3 code/joint_model/report_single_species_kelp_holdout.py` with this roster's `--results`, `--tag`, `--units`, `--families`, `--programs` and `--omit-station`.
