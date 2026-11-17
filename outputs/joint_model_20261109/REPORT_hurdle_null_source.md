# Proposed hurdle null generator: source realism check

Four fixed-seed source histories used the retained 13,940 kelp count units. The generator used hurdle zero and dispersion parameters from the observed piecewise fit, but the old urchin-like latent abundance simulator. The protection effect was fixed at zero.

| Program | Observed zero share | Simulated range | Observed 99th percentile | Simulated range |
|---|---:|---:|---:|---:|
| KFM | 0.617 | 0.400–0.459 | 26.0 | 183.4–623.6 |
| LTER | 0.233 | 0.688–0.921 | 440.0 | 121.2–2557.4 |
| PISCO | 0.311 | 0.423–0.520 | 153.2 | 1795.8–2919.6 |

The all-program zero share in seed 101 happens to be close to the observed share, but program-level zeros and upper tails differ greatly. No full null-calibration batch was submitted from this generator. A future calibration source needs realistic program-level count distributions before fitted-effect coverage can be interpreted.

Inputs: `validation/hurdle_null_source_check.txt` and `validation/single_taxon_count_source.csv`. Rebuild: `python3 code/joint_model/report_hurdle_null_source.py`.

## Reference and pre-protection check

The same four null histories also fail when assessed only on reference and pre-protection survey units. KFM has 67.8% observed zeros versus 29.8–50.4% simulated, and an observed 99th-percentile count of 23.4 versus 81.4–1,081.3 simulated. LTER has 26.0% zeros versus 78.9–96.0%, and PISCO has a 99th percentile of 114.6 versus 1,139.5–2,236.0. Removing protected after years does not rescue the source. This check uses `validation/hurdle_null_unaffected.json`; rebuild with `code/joint_model/audit_hurdle_null_unaffected.py` on GRIT.
