# Adversarial audit: inference and multiplicity

*Created: 2026-11-16. Last updated: 2026-11-16.*
Status: COMPLETE for results on disk at 21:45 PST on 16 November. Read-only audit; no code, doc or output in the repository was changed other than this file. Nothing was refitted (numpyro is not installed locally).

Scope: how the single-species result was found, and whether rules D1–D5 of `docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md` can carry the claim that lobster and sheephead "clear" the model gates. Every number below is marked **computed** (recalculated by me from a CSV or result JSON) or **doc** (quoted from a document, not recalculated).

Absent at audit time: `validation/kelp_plants_null_refits/`, `validation/kelp_plants_null_refit_report/`, `validation/kelp_plants_bridge_holdout/`, `validation/kelp_plants_holdout_scores.csv`, `validation/single_species_hurdle_flat/`, `validation/single_species_effect_bridge_evidence/`. Present and new since the report on disk was generated: `validation/kelp_plants_null_source/` (1 of 6 summaries outside, passes D1) and, arriving at 21:05–21:42 during this audit, the five depth-13 reruns in `validation/posterior_null_refits_depth13/` (section 2.5). The decision report on disk (20:45) still says kelp source "pending"; a regeneration into scratch gives "1/6 outside, pass" and is otherwise identical.

## Short answer

- I found no step at which a choice favoured a larger or more precise effect for lobster or sheephead. Each choice on the lobster path made the effect smaller (+1.75 → +1.26 → +0.68 → +0.54 after D3), and D4 and D5 both moved kelp away from excluding zero. That part of the claim holds.
- The gates are weaker than their labels. D2 passes an estimator whose true coverage is 77% half the time, and it passes every cell of the 15 November known-zero batch, including the three cells the readiness record itself treats as a false protection effect. A D2 "pass" does not show that the estimator is unbiased or that the intervals are calibrated.
- Lobster's D3 "robust" verdict survives proper propagation of the bias uncertainty, by a margin of 0.03–0.04 log units. It is a marginal result (about P = 0.96 against a 0.95 line), and 20 null replicates per arm cannot resolve it more finely than p ≈ 0.05.
- Sheephead is "cleared" only because of D1, which was written to resolve sheephead's one remaining miss. That miss is systematic, and the plan's own expected end state for sheephead was "bounded".

---

## 1. Findings that would change a conclusion (most serious first)

### 1.1 D2 cannot detect the bias it is meant to guard against, and it passes the failure that motivated the pretrend term

**What D2 allows (computed).** The script passes an arm when `P(X ≥ misses | n usable, 0.1) ≥ 0.05`. At n = 20 that is up to 4 misses (16 of 20). Pass probability for one arm as a function of the estimator's true coverage:

| True coverage of the "90%" interval | 0.90 | 0.85 | 0.80 | 0.75 | 0.70 | 0.65 | 0.60 |
|---|---:|---:|---:|---:|---:|---:|---:|
| P(pass D2), n = 20 | 0.957 | 0.830 | 0.630 | 0.415 | 0.238 | 0.118 | 0.051 |

An estimator with true coverage **0.770** passes with probability 0.5; **0.687** passes with probability 0.2; 0.60 still passes 5% of the time. D2 can rule out coverage below roughly 60%. It cannot distinguish 90% from 75%.

**D2 applied to the earlier batch (computed from `validation/single_species_null_summary.csv`, 240 fits, 20 per cell).** All 12 taxon × curve × baseline cells pass D2:

| Cell (negative binomial, simulated pretrend) | Cover zero | Positive-side exclusions | Mean false effect | D2 tail | D2 |
|---|---:|---:|---:|---:|---|
| Lobster, rw, flat baseline | 16/20 | 4 | +0.257 | 0.133 | pass |
| Sheephead, rw, flat baseline | 16/20 | 4 | +0.282 | 0.133 | pass |
| Kelp, rw, flat baseline | 16/20 | 4 | +0.384 | 0.133 | pass |
| Sheephead, piecewise, flat | 18/20 | 2 | +0.180 | 0.608 | pass |
| Kelp, rw, pretrend | 17/20 | 3 | +0.107 | 0.323 | pass |

The readiness record calls the flat-baseline cells evidence of "a false protection effect" and the reason "the pretrend sensitivity [is] necessary" (`JOINT_MODEL_READINESS_20261113.md`, "Decision to be made"; `SINGLE_SPECIES_READINESS_20261115.md` lines 157–167). D2 as adopted certifies those same cells. Its threshold, 16 of 20, equals the worst coverage seen in any cell before the rule was written. All 12 exclusions in the three flat rw cells are on the positive side: 4 of 20 against a one-sided nominal 5% has P(X ≥ 4) = 0.016 per cell, and 12 of 60 pooled has P = 3.6e-05. A two-sided binomial at n = 20 does not see a one-sided false-positive rate four times nominal.

**Why "coverage is nominal, so intervals are honest" (plan line 50) does not follow (computed from `posterior_null_refit_detail.csv`).** In the 115 usable conditional refits the standardized estimate (effect ÷ posterior SD, with SD = width/3.29) has mean **+0.50** and standard deviation **0.60**. The generator redraws only observation noise around fitted site histories, so the spread of estimates is well below the posterior SD and the intervals over-cover by construction. Under that spread an unbiased estimator would cover 99.4% of the time; the observed 97.4% already reflects a half-SD positive shift. With spread 0.6, a positive shift of **1.0 posterior SD still passes D2 with probability 0.86**, and 1.25 SD passes 39% of the time. In effect units for lobster rw (mean null-refit posterior SD 0.243) that is a bias of 0.24 log units, 36% of the estimated effect, passing D2 more often than not.

**The null data sets are an easier regime than the real data (computed).** Mean 90% interval width in the known-zero refits is 57–80% of the real-data width for the same arm: lobster 0.80 against 1.02 (rw) and 0.59 against 1.02 (piecewise); sheephead 0.50 against 0.62 and 0.37 against 0.53; pooled kelp 0.75 against 1.10 and 0.59 against 1.04. Coverage measured on the narrower null intervals is not coverage of the wider real-data interval, and the bias D3 subtracts was estimated in that easier regime.

**What the pooled data do support (computed).** 112 of 115 usable intervals contain zero: 97.4%, Clopper–Pearson 95% interval 92.6–99.5%. All three exclusions are positive-side and all are random-walk arms (rw 53/56 = 94.6%, 85.1–98.9%; piecewise 59/59, lower bound 93.9%). Treating the 12 source chains as the independent unit: cluster bootstrap 95% interval 94.8–100%; ratio-estimator miss rate 2.6% with cluster-robust SE 1.3% (naive 1.5%). Clustering does not widen the interval, because effects show no detectable chain clustering (ICC between −0.20 and +0.04 in the six arms; one-way F-test p = 0.34–0.80). Three of 12 source chains contain a miss; 57 of 60 simulated data sets are covered under every usable curve.

**Consequence.** The four lobster and sheephead arms also pass a stricter one-sided rule (at most 3 positive-side exclusions of 20, P(X ≥ 4 | 20, 0.05) = 0.016): they have 1, 0, 2 and 0. So the D2 verdicts do not flip. What changes is the reading: "known-zero coverage: pass" means conditional coverage is not grossly below nominal. It is not evidence against a positive bias of up to about one posterior SD, and the half-SD positive shift is already there in every arm.

Reproduce: `scipy.stats.binom.cdf(4, 20, 1-c)`; group `single_species_null_summary.csv` by taxon, curve, variant and count `covers_zero`, `low90 > 0`.

### 1.2 Lobster's D3 "robust" verdict holds, but by 0.03–0.04 log units, and 20 null replicates cannot resolve it further

**Recomputed arm bias (computed).** Refits within an arm share four source chains (five replicates each).

| Arm | n | Mean null effect | SD across replicates | SE, naive | SE, clustered on chain | Chain means |
|---|---:|---:|---:|---:|---:|---|
| Lobster rw | 20 | +0.1352 | 0.196 | 0.0439 | 0.0367 | 0.209, 0.119, 0.040, 0.172 |
| Lobster piecewise | 20 | +0.0657 | 0.135 | 0.0301 | 0.0243 | 0.103, 0.035, 0.014, 0.111 |
| Sheephead rw | 20 | +0.1175 | 0.107 | 0.0239 | 0.0259 | 0.138, 0.066, 0.085, 0.181 |
| Sheephead piecewise | 20 | +0.0630 | 0.068 | 0.0153 | 0.0147 | 0.075, 0.023, 0.063, 0.092 |
| Kelp rw (pooled roster) | 16 | +0.1201 | 0.133 | 0.0331 | 0.0212 | 0.126, 0.105, 0.084, 0.176 |
| Kelp piecewise (pooled roster) | 19 | +0.0626 | 0.083 | 0.0190 | 0.0165 | 0.024, 0.063, 0.062, 0.101 |

These match the decision CSV. The bias is 20% (rw) and 10% (piecewise) of the lobster hurdle effect and 40% and 34% of the sheephead effect. The plan compares it with the older negative-binomial effects and reports "5–10%" for lobster (plan lines 52–54); against the family D5 actually selects, the share is twice that.

**Does propagating the bias uncertainty change the verdict? (computed)**

| | Lobster rw | Lobster piecewise |
|---|---:|---:|
| Effect, 90% interval | +0.6775 [+0.1781, +1.1938] | +0.6305 [+0.1022, +1.1172] |
| D3 as written: lower bound minus mean bias | **+0.0429** | **+0.0365** |
| Bias uncertainty added in quadrature, naive SE | +0.0378 | +0.0342 |
| Same, clustered SE with a t(3) allowance | +0.0355 | +0.0335 |
| Lower bound minus the one-sided 95% upper bound of the bias, naive | −0.0329 | −0.0156 |
| Same, clustered, t(3) | −0.0435 | −0.0206 |
| Margin in naive bias standard errors | 0.98 | 1.21 |
| Normal-approximation P(effect − bias > 0) | 0.958 | 0.965 |

Subtracting a point estimate from an interval endpoint ignores the estimate's error, so D3 as coded is not a sound correction in general. Here the omission is small: the bias SE (0.03–0.04) is one-eighth of the posterior SD (0.31), and the correct combination (quadrature) moves the lower bound by 0.002–0.005. **The verdict survives.** It fails only under the stacked worst case (95% bound on the bias and 95% bound on the effect at once), which is stricter than a 90% interval requires. Monte Carlo error is not the issue either: the 5% quantile has MCSE 0.007–0.008 (effective sample size 7,200–9,700), so the margin is 5–6 MCSE.

**Why "robust" still overstates it (computed).**

- The margin is about one standard error of the bias. If the true arm bias is one SE above its estimate (probability 0.17 for rw, 0.12 for piecewise), the D3 lower bound is at or below zero.
- One of the 20 lobster known-zero data sets (source chain 3, replicate 0, rw) returned **+0.667 [+0.184, +1.143]**. The real-data result is +0.678 [+0.178, +1.194]. The null replicate's lower bound is higher than the real one, and after the D3 subtraction it too would be labelled robust (+0.184 − 0.135 = +0.049). No other null estimate reaches the real one (next largest +0.374), so the empirical one-sided p-value is 1/21 = **0.048** for rw and ≤ 0.048 for piecewise (null maximum +0.472 against +0.631). With 20 replicates, 0.048 is the smallest value attainable. The design cannot show that lobster is better than a 1-in-20 result under its own null, and under the rw curve one null data set in 20 did reproduce it (1/20, 95% interval 0.1–25%).
- On identical simulated data sets the rw curve returns a larger null effect than the piecewise curve: paired difference +0.070 (SE 0.017) lobster, +0.055 (0.012) sheephead, +0.040 (0.016) kelp. That part of the bias is the estimator, not the generator. D3 assumes the same additive shift applies at a true effect of 0.6; no known-nonzero refit exists to check that (section 3).
- The form of D3 matters at this margin, and it was fixed with the deciding numbers available. The lobster hurdle fits had been on disk since 08:13–08:24 on 16 November (`single_species_followup_ppc/ssfollow_ppc_lob_*_hurdle.json`) and the bridge table (+0.748 [+0.289, +1.220]) had been tabulated before the plan was written. The plan says the hurdle effects "still have to be tabulated", and I found no report or doc that lists +0.677 before `REPORT_single_species_decision.md`, so there is no evidence the rule was tuned. It should be disclosed that the point-subtraction form passes lobster by 0.04 and the upper-bound form fails it.

Suggested wording for the memo: lobster's ten-year effect remains above zero after the known-zero correction with posterior probability about 0.96 under both curves; the margin is 0.03–0.04 log units and the null calibration has 20 replicates per arm.

Reproduce: group usable rows of `posterior_null_refit_detail.csv` by taxon and curve; effect and interval from `single_species_effect_bridge_full/effect_bridge_lob_{rw,pw}.json` key `lob:E10_total`.

### 1.3 Sheephead is "cleared" only through D1, which was written to resolve its one miss; the miss is systematic and the plan expected "bounded"

- The plan gives the motive for D1 in its own words: "Sheephead is currently held open by a single miss of 0.005–0.0075" (plan lines 13–15). The readiness record had ruled the opposite way twice: "Do not set a new cutoff after seeing the fits" (line 119) and "do not dismiss these consistent PISCO differences because each absolute miss is small" (line 171). D1 is disclosed as post hoc, and it is not effect-driven. It is outcome-driven on the gate.
- D1's justification treats each miss as an independent 10% event. The sheephead miss is the same statistic (PISCO mixed-visit share) in the same direction in every sheephead fit on record: negative binomial flat and pretrend, simple hurdle and varying-dispersion hurdle, both curves (8 of 8; doc lines 90, 171, 193; computed for the four hurdle rows of `single_species_followup_ppc.csv`), and again in the known-zero source audit (observed 0.0601 against a replicated range of 0.0612–0.0815; computed). A binomial tolerance does not license a miss that replicates across every family and curve. The honest description is a small, stable misfit of 0.005–0.0075 on a share of 0.06.
- The size of the tolerance did not matter. Sheephead needs 1 miss allowed; D1 allows 2. P(≤ 1 of 9) = 0.775, P(≤ 2 of 9) = 0.947 under the stated assumptions (computed). Nothing shows the tolerance was tuned to a marginal case.
- The 10% per-summary rate is an upper bound, so the tolerance is somewhat laxer than stated. Three of the nine summaries are integer 99th-percentile counts with inclusive ranges. In the source replicates the realized exclusion rate of a draw against its own 90% range averages 7.6% across the 27 statistics, and is 0% and 1.3% for the sheephead KFM and PISCO 99th percentiles (ranges 7–9 and 8–9) and 3.8% and 2.5% for lobster (computed from `posterior_null_source_draws.csv`). Posterior predictive ranges are also conservative because the data are used twice. The effect is modest: using the per-statistic rates from the source replicates, P(0 misses | correct model) is 0.53 for both sheephead and lobster against the nominal 0.39, and the expected number of misses is 0.6 of 9 against 0.9.
- The plan's expected end state was "sheephead bounded (one count miss within tolerance, piecewise interval already spans zero, null bias a third of the effect)" (plan lines 72–74). The script returns "cleared", because D3 is not among its gates (`GATES`, line 189) and the miss is inside D1. The same plan defines "cleared" as gates met, so the script follows the definition and contradicts the expectation. Sheephead's interval includes zero under both curves and in every specification ever fitted (section 2.1). "Cleared" for sheephead describes the count model, and the memo should say that no sheephead effect is distinguishable from zero in the same sentence.

### 1.4 Kelp keeps the flat baseline while lobster and sheephead get the pretrend term, with no stated reason, and its known-zero arm cannot test that choice

- `pilot_posterior_null_source.py` line 57 hard-codes `pretrend=(a.taxon != "kelp")`; the refit, bridge and follow-up reporters assert the same; all kelp task lists omit `--pretrend`. I found no line in the plan, the readiness record or the register giving a reason. The pretrend option entered the lobster and sheephead fits through the Point Dume influence check on 15 November (readiness lines 143, 191); kelp had no such check, so it was never switched. That looks like path dependence, not selection.
- It still runs in the direction that could favour kelp. Under the negative binomial the pretrend moved kelp rw from +0.955 [+0.002, +1.906] to +0.678 [−0.466, +1.762] and piecewise from +0.601 to +0.345 (computed from `m_mass_fit/mm_kelp_*_s1.json` and `v2_pre/t2_kelp_*_pre.json`; doc: "Kelp E10 fell from +0.96 to +0.68 and its pretrend interval included zero"). In the 15 November known-zero batch the flat-baseline kelp rw cell covered zero 16 of 20 times with mean false effect +0.384; with the pretrend term, 17 of 20 and +0.107 (computed).
- The plants-only kelp known-zero source is generated from a flat-baseline fit with no simulated pretrend and refitted with a flat baseline. It cannot reveal the false-effect mode that the 15 November batch documented for exactly this baseline. A D2 pass for kelp will say nothing about it.
- Present effect on conclusions: none yet. The kelp latent effect already includes zero with the flat baseline (section 2.1). The risk is the kelp expected-count contrast, which excludes zero (1.5), and any later statement that kelp "cleared" on the same footing as lobster.
- To close it: one pair of plants-only hurdle fits with `--pretrend`, or a sentence in the memo saying kelp is flat-baseline only and why.

### 1.5 A second estimand, the expected-count contrast, excludes zero where the latent effect does not and has no known-zero calibration

Computed from `single_species_effect_bridge.csv` and the result JSONs:

| Response, curve | Latent ten-year effect (D3 applies) | Expected-count contrast (no D2, no D3) |
|---|---|---|
| Lobster rw | +0.677 [+0.178, +1.194] | +0.748 [+0.289, +1.220] |
| Lobster piecewise | +0.630 [+0.102, +1.117] | +0.736 [+0.182, +1.279] |
| Sheephead rw | +0.292 [−0.012, +0.611] | +0.331 [**+0.071**, +0.635] |
| Sheephead piecewise | +0.184 [−0.058, +0.469] | +0.230 [−0.019, +0.482] |
| Kelp rw (pooled roster) | +0.522 [−0.041, +1.060] | +0.783 [**+0.229**, +1.302] |
| Kelp piecewise (pooled roster) | +0.363 [−0.141, +0.899] | +0.763 [**+0.235**, +1.313] |

The contrast excludes zero in 5 of 6 cells; the latent effect in 2 of 6. The known-zero refits were run without `--effect-bridge`, so the contrast has no null distribution and no bias estimate, and it is conditional on the fitted site histories. The idea predates the kelp hurdle results (`jobs/expected_bridge_smoke.tsv`, 13 November 11:13, and the "estimand correction" note in the 13 November workplan), so it was not introduced to rescue kelp. The decision report prints it next to the D3 table with a caveat. The risk is selective quotation: any sentence that cites the contrast interval as evidence that kelp or sheephead responded would bypass D2 and D3.

### 1.6 Independence is overstated: 12 source chains, 60 data sets, and two curves that are close to one test

- The plan says the null effect is positive "in all six arms and in all 24 source chains" (line 48–49). There are **12** source chains (`posterior_null_source/null_source_{lob,shp,kelp}_c{0..3}.json`); each is refitted under two curves. All 24 chain × curve means are positive, which is 12 chains counted twice.
- The two curve arms refit the same 20 simulated data sets per taxon. Their null estimates correlate at **r = 0.95** (0.97 lobster, 0.92 sheephead, 0.96 kelp; computed). "Six arms" is three sets of 20 data sets, and 115 usable fits are 60 data sets.
- The sign evidence is still strong on the independent units: 49 of 60 data sets have a positive mean null effect (binomial p = 7.6e-07), and pooled over taxa with clustering on the 12 source chains the bias is +0.064 (95% interval +0.042 to +0.086) piecewise and +0.125 (+0.090 to +0.159) rw. The positive bias is real.
- The plan says the arm means are "3 to 5 standard errors from zero". Recomputed naive t-values are 2.2 (lobster piecewise), 3.1, 3.3, 3.6, 4.1 and 4.9.
- **Gate multiplicity (computed, under the plan's own nominal assumptions).** The table evaluates 5 gates × 2 curves × 3 responses = 30 cells (27 distinct, because the source gate is one evaluation per response), plus six D3 verdicts. Twenty cells are filled so far and all pass. For a correct model, P(all gates pass for one response) is between 0.78 (curves independent) and 0.86 (curves fully dependent), taking D1 at 0.947 and D2 at 0.957 and a held-out comparison that is truly favourable; 0.64–0.75 for kelp with six summaries. So a correct model is labelled "bounded" 14–22% of the time, and all three responses clear together with probability 0.39–0.55. For a wrong model the gates are permissive: with a 25% miss rate per summary and 80% true coverage, P(all pass) is 0.23 if the curves are dependent and 0.09 if independent; with 20% and 85% it is 0.45 and 0.28.
- "Cleared under both curves" is therefore **laxer than it sounds**. The curves share the data, the known-zero data sets and the held-out splits, so the second curve adds little independent stringency. "Cleared" also does not require the effect to exclude zero or to pass D3. Sheephead is the worked example.

### 1.7 Places where `report_single_species_decision.py` is easier to pass than the written rule

1. **D2 with fewer than 20 usable fits.** The plan row reads "≥16 usable fits per arm and zero inside ≥16 of 20 intervals". The script computes the binomial tail on the usable count (lines 106–109), which allows 4 misses at any n from 16 to 20: 12 of 16 (75%), 13 of 17, 14 of 18, 15 of 19 all pass (computed). Under the plan text an arm with 16 usable fits needs all 16 to cover. No verdict is affected today (lobster and sheephead have 20 usable; pooled kelp covered 16/16 and 19/19), but the plants-only kelp arm will be judged by this line.
2. **D1 extended to the known-zero source.** The plan's D1 row covers count prediction only. The script header adds "The same tolerance is applied to the known-zero source summaries" and gates on it (lines 86–94, 159). Before the rule, the same results (1 of 9, 1 of 9, 2 of 9) were recorded as "The full source family therefore remains imperfect" (readiness line 80). The source audit's own pre-fit rule was qualitative ("If the family is credible", line 86).
3. **The held-out "gate" cannot fail a family that merely ties the negative binomial.** `holdout_holds` is true when no split has a bootstrap 90% range entirely below zero (line 165). The negative binomial compared with itself would hold. For lobster, 0 of 8 hurdle-versus-negative-binomial splits have a range above zero, one split per curve has a negative point gain (seed 103: −0.0029 rw, −0.0023 piecewise), and the mean gain is +0.003 per unit (computed from `single_species_followup_holdout.csv`). Sheephead has 2 of 8 above zero. The header calls this "evidence, not a gate", yet it is in `GATES` and printed as "holds". The comparator is the family that already fails count prediction, not the varying-dispersion hurdle, which beat the simple hurdle with a range above zero in 3 of 8 lobster splits.
4. **D3 is not a gate.** `GATES` (line 189) omits `robust`, so a response is "cleared" whatever D3 says (1.3).
5. **The numerical gate reads only the effect-bridge fit**, with R-hat ≤ 1.05. Count-prediction rows for lobster and sheephead are taken from `single_species_followup_ppc.csv` with no numerical assertion in this script (the kelp rows have one, line 80). The follow-up fits are clean (R-hat ≤ 1.003, zero divergences), so nothing changes.
6. Not a laxity, a staleness: the report on disk predates `kelp_plants_null_source/`.

D3 itself is coded as written (lines 170–173), the kelp refits are taken only from the plants-only report when it arrives (lines 99–103), and every decision fit is checked for taxon, family, curve, pretrend, roster and sampler settings (lines 53–61).

---

## 2. Attacks that failed

### 2.1 Was any choice made after a more favourable effect under the alternatives was visible? No.

Every task list in `code/joint_model/jobs/` (138 files, 11,788 task rows) was parsed and every four-chain real-data result JSON read. The counts below are of specifications **listed**; a list is not proof of a run (the 80-row `single_species_hurdle_null.tsv` was never submitted, and the flat-baseline hurdle and plants-only kelp lists were still pending). Distinct real-data estimate specifications (model and roster flags; seeds, sampler settings, placebo, permutation and hold-out runs excluded; warmup of at least 600): **lobster 77** (38 on 10 November in the stage-1 structure search, 27 during the mass and joint work of 11–14 November, 12 in the single-species stage); **sheephead 90** (39, 39, 12); **kelp 42** (7, 25, 10). Counting sampler settings as distinct gives 93, 109 and 44. On top of these: 278 lobster, 351 sheephead and 124 kelp placebo or label-shuffle fits, and about 3,300 lobster, 300 sheephead and 390 kelp simulation fits. The 10–14 November specifications used a different model structure (drift, regional and mass options) and the negative binomial, with one zero-inflation trial on 10 November (`xE.tsv`); the choices D1–D5 govern were all made within the single-species stage, so the 12, 12 and 10 are the relevant search widths.

Single-species stage, in the order results reached disk (all computed from result JSONs; 90% intervals; rw then piecewise):

**Lobster.** 12 specifications: {negative binomial, hurdle, varying-dispersion hurdle} × {rw, piecewise} × {flat, pretrend}, plus the Point Dume omission. Ten have results; hurdle flat is pending.

| When | Specification | Ten-year effect | What was observed before the next choice |
|---|---|---|---|
| 12 Nov | Negative binomial, flat | +1.745 [+1.041, +2.431]; +1.821 [+1.099, +2.533] | Design default ("Flat baseline as main", `JOINT_MODEL_DESIGN.md` line 188) |
| 12 Nov | Negative binomial, pretrend | +1.258 [+0.494, +1.993]; +1.292 [+0.527, +2.080] | Effect falls by 0.5 |
| 15 Nov 13:47 | Negative binomial, flat, count prediction | +1.748; +1.820 | 2 of 9 and 3 of 9 summaries missed |
| 15 Nov 14:15 | Pretrend, with and without both Point Dume reserves | +1.262, +1.243; +1.294, +1.282 | Shift ≤ 0.019 |
| 15 Nov | Known-zero simulations | — | Flat rw covers 16/20 with mean +0.257; pretrend 20/20 with −0.105. Pretrend adopted for the next batch |
| 16 Nov 08:13 | Simple hurdle, pretrend | **+0.677 [+0.178, +1.194]; +0.630 [+0.102, +1.117]** | 0 of 9 missed |
| 16 Nov 09:05 | Varying-dispersion hurdle, pretrend | +0.701 [+0.170, +1.216]; +0.659 [+0.155, +1.182] | 0 of 9 missed; held-out score higher than simple hurdle in 8 of 8 splits |
| 16 Nov 13:54 | Known-zero source and refits run for the simple hurdle only | — | D5 follows |

Every step lowered the estimate. The ratio of estimate to posterior SD went 4.1 (negative binomial flat) → 2.8 (pretrend) → 2.2 (hurdle). The simple hurdle has the smallest effect of the three families and a lower piecewise lower bound than the varying-dispersion hurdle (+0.102 against +0.155). The lower bound is above zero in all ten completed specifications, including the before–after-only and post-only cohorts of 12 November (+1.72 [+0.94, +2.51] and +1.11 [+0.05, +2.06]). The sign and the exclusion of zero do not depend on which specification was picked.

**Sheephead.** The same 12 specifications. Negative binomial flat +0.205 [−0.091, +0.499]; +0.150 [−0.080, +0.420]. Pretrend +0.319 [−0.065, +0.690]; +0.206 [−0.093, +0.525]. Without Point Dume +0.263; +0.160. Simple hurdle, pretrend +0.292 [−0.012, +0.611]; +0.184 [−0.058, +0.469]. Varying dispersion +0.300 [−0.016, +0.632]; +0.185 [−0.073, +0.456]. Every interval includes zero. One thing to note: for sheephead the pretrend term gives the larger estimate (+0.32 against +0.21 rw), the opposite of lobster, and the decision table's main column is the pretrend fit. It was adopted on the known-zero simulation result, the flat-baseline hurdle fit is queued (`single_species_hurdle_flat_baseline.tsv`), and no sheephead conclusion turns on it.

**Kelp.** 10 specifications: {negative binomial, hurdle, varying dispersion} × {rw, piecewise} on the pooled roster, and {negative binomial, hurdle} × two curves on the plants-only roster. All flat baseline (1.4).

| When | Specification | Ten-year effect |
|---|---|---|
| 15 Nov 14:08 | Negative binomial, pooled (13,940 units) | +0.949 [+0.011, +1.895]; +0.597 [−0.232, +1.536]. 7 of 9 missed |
| 15 Nov 14:29 | Negative binomial, plants only (11,660 units) | +0.808 [−0.166, +1.807]; +0.431 [−0.341, +1.386]. 4 of 6 missed |
| 15 Nov 15:27 | Simple hurdle, pooled | +0.522 [−0.041, +1.060]; +0.363 [−0.141, +0.899]. 1–2 of 9 missed |
| 15 Nov 17:09 | Varying dispersion, pooled | +0.509 [−0.051, +1.064]; +0.391 [−0.131, +0.879]. 2–3 of 9 missed |
| 16 Nov 16:03 | Simple hurdle, plants only (the D4 + D5 specification) | **+0.447 [−0.117, +1.000]; +0.297 [−0.188, +0.825]**. 0 of 6 missed |

**D4.** Dropping the LTER stipe stations lowered the kelp effect under both families and both curves (negative binomial −0.141 and −0.166; hurdle −0.075 and −0.066) and removed the only kelp interval that excluded zero. This **undercuts** an outcome-driven reading of D4. The measurement argument was written down before any kelp fit existed (readiness line 121: "do not silently relabel stipes as plants"). The plants-only roster was first fitted as a sensitivity and promoted on 16 November when the pooled source audit missed the LTER upper tail. One caveat on the stated basis: under the negative binomial the plants-only roster still missed 4 of 6 summaries (doc line 129: "Removing LTER stipe stations therefore does not resolve the plant-count mismatch"), so the clean 0 of 6 comes from the roster and the hurdle together. D4 changes two things at once (unit and six stations of site-year support), as the record says.

**D5.** The hurdle halves the latent estimate relative to the negative binomial for lobster and kelp and removes kelp's only interval above zero. It was not chosen for effect. Its stated basis is partly circular: "It is the only family with source and known-zero evidence" is true because the source batch of 16 November 13:54 was run for the simple hurdle alone. For lobster, the varying-dispersion hurdle also missed 0 of 9 and scored higher on held-out units in all eight splits (gains +0.0009 to +0.0039 per unit, three ranges above zero; computed). The two families' effects differ by 0.02–0.03, so no conclusion depends on which was taken.

**D1.** Covered in 1.3: gate-outcome-driven for sheephead, not effect-driven, and the tolerance was not tuned to a marginal count.

### 2.2 Does clustering on source chains undo the coverage or bias evidence? No.

Chain-clustered standard errors are equal to or smaller than naive ones in five of six arms (table in 1.2), ICC estimates are at or below zero, and the cluster bootstrap interval for pooled coverage (94.8–100%) is not wider than the naive one. With four chains per arm the clustered SE has 3 degrees of freedom and is itself imprecise; none of the verdicts moves when a t(3) allowance is used.

### 2.3 Does bias uncertainty flip a D3 verdict? No.

Lobster stays above zero under quadrature propagation with naive or clustered SE (1.2). Sheephead is not robust under any treatment (adjusted lower bounds −0.130 and −0.121; 5 and 8 bias SEs below zero). Pooled-roster kelp is not robust either (−0.161, −0.204).

### 2.4 Is D3 anti-conservative in the known-zero refits themselves? No.

After subtracting each arm's mean, 1 of 115 usable null refits would be called "robust" (lobster rw, chain 3, replicate 0), against a one-sided nominal 5% per arm. With 20 per arm this cannot be distinguished from nominal.

### 2.5 The five excluded pooled-kelp refits, and usability more widely. Clean.

Verified from `posterior_null_refit_detail.csv`: the five unusable rows are kelp chain 0 replicates 0 and 12 (rw), chain 1 replicate 0 (piecewise), chain 1 replicate 12 (rw) and chain 3 replicate 4 (rw). All have zero divergences, R-hat 1.004–1.007 and a tree-depth-ceiling fraction of 0.021–0.097; all five intervals contain zero. With them included coverage is 20/20 and 20/20 instead of 16/16 and 19/19.

The depth-13 reruns of those five rows arrived during the audit (computed from the five JSONs). All five are numerically usable at depth 13 (R-hat 1.004–1.008, at most one divergence, ceiling fraction at most 0.0057), all five intervals contain zero, and each estimate is within 0.014 of its depth-11 value (+0.066, −0.239, +0.126, +0.198 rw; +0.079 piecewise). The exclusion was a numerical label and did not hide a different answer.

Usability is not associated with the estimate. Kelp rw usable mean +0.120 (n = 16) against +0.036 for the four excluded (+0.069, −0.237, +0.127, +0.184): Welch p = 0.45, Mann–Whitney p = 0.25. Rank correlation of ceiling fraction with effect across the 40 kelp refits is 0.04 (p = 0.80), and with absolute effect 0.12 (p = 0.45). Including the excluded fits would lower the kelp rw bias from +0.120 to +0.103, so the exclusion makes D3 slightly more conservative. In the 15 November batch the seven R-hat failures were replaced by same-seed repairs: every original covered zero, every repair covers zero, and the estimates differ by at most 0.035 (computed from the original JSONs in `single_species_null_full/` against the repair rows). No other arm has an unusable fit.

### 2.6 Does the decision script reproduce its report and read only what it says? Yes.

A copy of the script with its two output paths redirected to scratch reproduces the report on disk exactly, apart from the kelp source cell (1.7 item 6). Coverage counts, arm means, tail probabilities and adjusted bounds all match independent recalculation. The plan's arithmetic checks out: P(≤ 2 of 9) = 0.947, P(≤ 1 of 6) = 0.886, P(≤ 15 of 20 covering at 0.9) = 0.043.

---

## 3. What I could not test, and why

- **Anything requiring a fit.** numpyro is not installed, so I could not check whether the null bias is additive at a non-zero true effect (D3 assumes it), fit a kelp hurdle model with the pretrend term (1.4), fit the flat-baseline lobster and sheephead hurdle models, or put the expected-count contrast through known-zero data (1.5). A known-nonzero refit arm at a true effect near +0.6 is the single check that would most firm up D3.
- **Plants-only kelp refits, bridges and held-out pairs, the before–after and post-only bridge split, and the flat-baseline hurdle fits** had not arrived. Kelp's end state is therefore unaudited; 1.4 and 1.7 item 1 are the points to check when it does.
- **Generator versus estimator as the source of the positive bias.** The paired rw-minus-piecewise difference (+0.04 to +0.07) is on the estimator side. The remainder cannot be split without refits from a generator that redraws site histories. This belongs to the model-validity auditor.
- **Exact P(effect − bias > 0).** Posterior draws are not on disk for the decision fits, so the 0.958 and 0.965 figures use a normal approximation to the posterior (the lower half-width is 0.499 against 1.645 × SD = 0.511, so the approximation is slightly conservative).
- **What was looked at when.** File times show which results existed when each rule was written. They cannot show which the author read. The plan was proposed and adopted on the same evening with D1–D3 unchanged between the committed proposal (`6d15fa7`) and the adopted text.
- **Failed, cancelled and duplicate GRIT tasks.** The record describes rescues on hpc-09 and a dead first kelp submission; I checked only that the 120 retained refit rows are the planned chain × index × curve set (five replicates at indices 0, 4, 8, 12, 16 in each of 12 chains, two curves) with no duplicates.
- **Sampler geometry** is outside this lens, but one observation for the model-validity auditor: in the lobster, sheephead and kelp rw decision fits every chain reports a mean of exactly 1,023 leapfrog steps, one doubling below the depth-11 ceiling on every transition. The preset gate (ceiling fraction below 1%) passes.

## How to reproduce

Scratch scripts are in `/private/tmp/claude-504/-Users-adrianstier-sbc-donham-kelp-mpa-cascade/00fa6c94-2e7a-4af1-8ec2-833a2b9adb7e/scratchpad/audit_inf/` (session scratch; it may be cleared): `parse_jobs.py` and `count_specs.py` (task lists to specification counts), `e10_all.py` (every result JSON to an effect table), `null_refit.py`, `d2_power.py` and `d3.py` (coverage, power, bias and its standard errors), `decision_copy.py` (the decision script with outputs redirected). Each needs only pandas, numpy and scipy and reads the repository paths named above.
