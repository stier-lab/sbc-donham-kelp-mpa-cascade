# Urchin count variation within matched survey visits

The negative-binomial urchin fits converge but overpredict large counts. To locate the mismatch, I compared replicate units from the same site, date, depth zone and surveyed area. These units share the model's latent visit mean. Conditional on their total count, the negative-binomial model predicts how unevenly that total should be split among units. This check therefore does not depend on estimating the protected-site trend.

The table gives observed within-visit variance divided by the variance expected from the fitted random-walk negative-binomial model. A value below one means the fitted model spreads counts more than the observed units do. Quartiles are based on the observed mean count within each visit group; they describe the source data and do not define model inputs.

| Taxon | Program | Lowest-count quartile | Highest-count quartile | Groups with repeated units |
|---|---|---:|---:|---:|
| Red urchin | KFM | 1.92 | 0.32 | 442 |
| Red urchin | LTER | 1.67 | 0.78 | 110 |
| Red urchin | PISCO | 0.95 | 0.49 | 2,081 |
| Purple urchin | KFM | 1.73 | 0.21 | 437 |
| Purple urchin | LTER | 2.24 | 0.43 | 140 |
| Purple urchin | PISCO | 0.83 | 0.40 | 2,044 |

The same change with count magnitude appears in all three survey programs for both urchins. It is especially clear in KFM and PISCO. A single dispersion parameter per program gives too much unit-to-unit variation in high-count visits and too little in many low-count visits. That is consistent with the replicated upper tails being too large. It does not establish that a particular replacement likelihood is correct. The hurdle model changes the zero process but retains one positive-count dispersion parameter per program, so its remaining upper-tail mismatch is plausible.

This is a conditional moment check, not a significance test. It uses the posterior mean dispersion and does not propagate its uncertainty. The expected variance formula was independently checked by simulation from the conditional Dirichlet-multinomial distribution. Next, compare the completed hurdle fits, then test a mean-dependent positive-count dispersion on the same retained units if the upper-tail mismatch persists. Check prediction and calibration before using its protection effects.

Full source table: `validation/urchin_dispersion_by_mean.csv`. Rebuild: `python3 code/joint_model/diagnose_count_dispersion.py`.
