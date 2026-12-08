# Why the paper and the Bayesian model disagree on biomass (8 Dec 2026)

Review only; nothing in the paper, `code/R/` or the frozen outputs changed. Computed in a Claude Science cloud session from staged copies of `tables/table_02_meta_analysis.csv`, `data/sumstats_final.csv` (the paper's per-history effects) and `outputs/integrated_review_20261103/{annual_values,model_eligibility}.csv` (corrected inputs). Code: `code/joint_model/decompose_biomass_20261208.py`.

## Columns (all on the log-ratio scale, protected relative to reference; 95% intervals)

- **Paper**: Table 2 as published (joint multilevel random-effects model across taxa).
- **A, paper re-pooled**: the paper's own per-history effects pooled with one simple random-effects model (DerSimonian–Laird by history; the second interval is cluster-robust by MPA). Used so that A, B and C share one pooling method. A differs from the paper's own pooling by up to 0.2 for biomass, but by 0.6 for sheephead density (−0.25 vs +0.34), so the paper's pooling model itself matters there.
- **B, corrected data, paper's definition**: the integrated review's corrected annual log ratios; effect = mean after-protection log ratio, minus the before mean where a history has three or more before years. A gap present at the first survey after protection counts as an effect.
- **C, corrected data, Bayesian definition**: same data; effect = the after-protection line at 10 years minus the before mean (before–after histories), or 10 × the after-protection slope (post-only histories). A gap present at protection is not counted.
- **Bayesian**: E10 under random-walk / piecewise priors (scorecard).

Per-history standard errors are naive (no serial correlation), so A–C intervals are too narrow; read directions and the size of shifts.

## The three disputed biomass claims

| | Paper | A re-pooled | B corrected, paper def. | C corrected, Bayes def. | Bayesian (rw / pw) |
|---|---|---|---|---|---|
| Sheephead | +0.93 | +0.78 | +0.94 | **+0.04** | +0.24 / +0.15 |
| Red urchin | +0.57 | +0.36 | +0.25 | **−1.35** | −0.14 / −0.01 |
| Lobster | +0.42 (k=5) | +0.42 | +0.35 | +0.92 | **+1.19 / +1.08** |

- **Sheephead: the definition.** Corrected data leave the paper's result in place (+0.94). Counting only change after protection removes it (+0.04), and the Bayesian model agrees. Protected sheephead biomass was already higher at the first survey after protection and did not grow further. Whether that early gap is protection or siting is the open question.
- **Red urchin: the definition, then the method.** Corrections shrink it (+0.57 → +0.25, interval spans zero). Under the change-after-protection definition it turns negative (−1.35, MPA-robust interval just reaching zero). The Bayesian model pulls this to about zero, through partial pooling and its own size model, so here the Bayesian machinery changes the answer too.
- **Lobster: the method.** With biomass computed per history, only 5 histories have both counts and sizes, and every column A–C spans zero. The Bayesian model adds density from all 13 lobster MPAs to size from the MPAs that have it, and its interval excludes zero. This is the clearest case where the better biomass treatment changed the result.

## Density rows (for context)

Lobster density is up and purple density down in every column. Red urchin density is down under the change-after-protection definition (C −0.67; Bayesian rw −0.59) but not under the paper's (B −0.08). Sheephead density is about zero under that definition (C −0.01; Bayesian +0.30, interval spans zero) and positive under the paper's (B +0.53).

## Limits

- A–C use naive per-history standard errors and simple pooling, not the paper's multilevel model or the Bayesian model's shared-reference structure.
- C extrapolates post-only lines to 10 years where a history is shorter, like the Bayesian curve.
- The Bayesian model under the paper's definition (counting the gap at protection) was not computed: the saved draws hold only E10. It needs refits, which would be declared first.
