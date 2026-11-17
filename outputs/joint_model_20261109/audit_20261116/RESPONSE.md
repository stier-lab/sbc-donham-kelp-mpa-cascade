# Response to the four audits of the single-species density review

*Created: 2026-11-17. Last updated: 2026-11-17.*
Status: v2 — every finding has a disposition and every fit it called for has returned.

The audits are `audit_inference.md`, `audit_causal.md`, `audit_bias_source.md` and `audit_model_validity.md` in this
folder. Each finding below was re-run by the lead session before it was accepted. Numbers are in the two generated
reports, `../REPORT_single_species_decision.md` and `../REPORT_single_species_robustness.md`; this file records what
was done about each finding and does not repeat them. Rules D7–D9 were written into
`docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md` before the fits they govern returned. The frozen R pipeline remains
the paper's analysis.

Disposition codes: **fixed** (code, rule or text changed), **run** (the missing fit or check was run),
**withdrawn** (an earlier claim was wrong and is retracted in the record), **stated** (a limit the data cannot
remove, now written into the decision report), **not run** (with the reason).

## Inference and multiplicity (`audit_inference.md`)

| Finding | Disposition |
|---|---|
| 1.1 D2 (known-zero coverage) cannot detect the lean it guards against; "coverage is nominal, so intervals are honest" does not follow | **Withdrawn** in the plan (D3 section). **Stated** in the decision report: replicates share site histories, intervals over-cover by construction, and the mean signed effect is the informative quantity. D2 kept as adopted, read literally (≥16 usable and ≥16 covering). |
| 1.2 Lobster's D3 verdict holds by 0.03–0.04 log units; 20 replicates cannot resolve it | **Fixed**: the report gives the bias with its standard error clustered on source chain, the bound with that uncertainty added, and the share of known-zero refits at least as large as the observed effect. "Robust" replaced by "holds/does not hold" for a worst-case bound. **Run**: 20 label shuffles per curve as an independent reference distribution (D7a). |
| 1.3 Sheephead "cleared" only through D1, and its miss is systematic | **Fixed**: a summary missed by every hurdle fit of a response bounds it whatever the count. Sheephead is **bounded**. |
| 1.4 Kelp keeps a flat baseline with no stated reason | **Run**: plants-only kelp with the pretrend term, both curves (robustness report, baseline sensitivity). **Stated**: no known-zero arm exists for the alternative baseline. |
| 1.5 The expected-count contrast excludes zero where the latent effect does not and has no known-zero calibration | **Fixed**: the contrast is labelled descriptive only in the decision report, with what it does and does not zero, and is removed from the decision figure. It is not used for any end state. |
| 1.6 Independence overstated: 12 source chains, 60 datasets, two curves close to one test | **Withdrawn** ("all 24 source chains"). **Stated** in the report. Standard errors are clustered on source chain throughout. |
| 1.7 Places the script was easier to pass than the written rule: D2 with fewer than 20 usable; D1 extended to the source; held-out cannot fail a tie; D3 not a gate; numerical gate; stale report | **Fixed**: D2 literal; the source extension and the held-out definition are disclosed in the header and the report; the ten-year effect has its own end state built from D3, D7a and D7b; the divergence tolerance uses kept draws in every reporter. |
| Untested: a known-nonzero refit arm near +0.6, "the single check that would most firm up D3" | **Run** (D8): four lobster sources with the fitted effect left in, 40 refits, all usable. At a known effect of about +0.53 the refits show no upward lean (−0.01 and −0.06, each within two standard errors of zero) and the 90% interval holds the known effect in 20 of 20 and 19 of 20. The known-zero offset is therefore not additive; D8 keeps the larger, known-zero lean, so the lobster bound is unchanged and conservative. |

## Causal structure (`audit_causal.md`)

| Finding | Disposition |
|---|---|
| F1 E10 is the shared curve at age ten; post-only reserves inform it through the after-period trend | **Stated**. **Run**: lobster fitted on before–after reserves only and on post-only reserves only. |
| F2 The lobster before–after contrast rests on one station that was already rising | **Stated** in the decision report with the counts (58 lobsters at protected stations before designation, 48 at the six before–after reserves, 40 at Scorpion). |
| F3 The lobster pretrend is not estimated from pre-designation data | **Stated**. **Run**: flat-baseline hurdle fits for lobster and sheephead; before–after reserves with and without the pretrend term. |
| F4 The margin is 0.04 log units and no influence check existed at the current specification | **Run** at the current specification (all returned; every one of 44 alternative fits has a positive point estimate, and the 90% interval includes zero in 13 of them): 13 leave-one-reserve-out fits per curve, the evidence split, fits without LTER Isla Vista and without all four LTER stations, 10 reference-only placebos and 20 label shuffles per curve, and ten fits that change the trend structure. **Fixed**: the audit's own test (does the reference-only lean, used as the offset, take the lower bound below zero?) is in the decision report. It does, and lobster is labelled *supported, fragile*. |
| F5 The known-zero tests share the model's identifying assumption | **Stated**: neither known-zero refits nor the two design nulls address reserve siting. |
| F6 At mainland reserves, years since designation is confounded with the 2014–2016 regional lobster rise | **Stated**. **Run**: trend-structure fits and the fits without LTER stations bear on it; region-specific curves are **not run** (the model has one shared curve, and all island reserves date from 2003 and all mainland from 2012, so region, cohort and age cannot be separated by any fit). |
| F7 The divergence is not sustained in the model's curve or in the raw ratios | **Stated**: the estimate is at age ten, near the curve's peak. |
| F8 Where before data are informative, sheephead and kelp raw before–after changes are at or below zero | **Stated**; neither response is described as supported. |
| The sentence the lobster result supports | Adopted as the wording of the lobster end state. |

## Source of the known-zero lean (`audit_bias_source.md`)

| Finding | Disposition |
|---|---|
| Verdict: stored results cannot separate generator from estimator | **Run**: the 16 source fits were repeated with the same seeds and reproduce the refitted count files byte for byte. The curve-shaped signal left in each zeroed latent field was measured directly and related to each refit (robustness report, "What the known-zero sources kept"). Kelp's lean is leftover signal in the simulated data; lobster's and sheephead's is not explained by it, so D3 applies to them in full. |
| D3 is a worst-case bound, not a correction; do not report adjusted values as corrected effects | **Fixed** in rule text, script header, report columns and wording. |
| 2.1 The plan compared the lean with the negative-binomial effects | **Withdrawn**: 20% and 10% of the lobster hurdle effect, 40% and 34% of sheephead's. |
| 2.2 "Coverage is nominal" claims too much | **Withdrawn** (as 1.1 above). |
| 2.3 Kelp rw arm mean raised by numerical exclusions | **Fixed** for the response that counts: the plants-only arm was run at depth 12 from the start and the depth-limited fits rerun at depth 13 under new task lists. |
| 2.5 Real-history shuffles under the negative binomial gave offsets of both signs | **Run** under the hurdle; **stated** that a shuffle mean is not a measure of estimator lean when protected stations really differ. |
| The fresh-history hurdle null (200 one-chain kelp fits) | **Not run**. The simulator exists for the pooled kelp roster only and fails its own program-level source check, and the direct measurement above answered the question for kelp. For lobster and sheephead no fresh-history hurdle simulator exists; their lean is treated as an estimator property and subtracted in full. |
| The rw-source rebuild | **Run** as a measurement (16 rw source fits with the retained signal measured), without the 120 refits. |

## Count-model validity (`audit_model_validity.md`)

| Finding | Disposition |
|---|---|
| 1.1 D1 passes the negative binomial for sheephead and half the time for lobster | **Stated**: D1 separates the families only for kelp. **Run**: both families refitted with 400 predictive replicates and an extended set of summaries. |
| 1.2 Five of nine checks are not 10% events under the hurdle | **Stated**: the hurdle's zero-share summaries cannot fail, so D1 is in effect six summaries (four for kelp). |
| 1.3 The sheephead miss is 2.4–2.9 SD | **Fixed**: sheephead bounded. |
| 1.4 Plants-only kelp's 0 of 6 is mostly three checks removed | **Withdrawn**: "the pooled misfit was substantially a mixed measurement definition" is corrected in the readiness record and the register. |
| 1.5 Summaries the gate does not look at | **Run** in the real predictive check (singleton share, positive median, visit-level empty and mixed shares, pooled protected/reference log ratios). The approximation was right: every response misses visit-level clustering of empty units under both curves, so all three are **bounded** on model checks. The pooled log ratios are reproduced. **Run** (D9): a sensitivity family with a visit effect on the chance of an empty unit, six fits. No ten-year effect moves by more than 0.07 and no answer about zero changes, so the misfit is not material to these estimates under D9. The misses shrink but remain, so the responses stay **bounded**. |
| 1.6 Monte Carlo noise in 200-draw ranges | **Fixed**: 400 replicates, with the predictive SD and tail share stored. |
| 1.7 Divergence rule denominator | **Fixed** in every reporter. |
| Untested: zero share and positive mean by protection status and period | **Run** as the pooled log ratio before, after and change, by replicate. |
| Untested: between-visit and between-year structure | **Stated**: predictive replicates condition on the fitted visit effects. |
| Process note: an auditor ran `pkill` on local Python processes | No result was lost; the other audits completed and every cluster job was unaffected. |

## What no fit can settle

- Reserve siting. Every check here treats the stations a reserve was drawn around as exchangeable with its references.
- A pre-designation trend at lobster reserves. The surveys hold 58 lobsters at protected stations before designation.
- Island against mainland. Region, designation year and reserve age are confounded.
- Urchins, biomass, canopy and the five-taxon links, closed under plan D6.
