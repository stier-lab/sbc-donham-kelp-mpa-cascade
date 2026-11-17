# Adversarial audit, causal structure: single-species ten-year effects

*Created: 2026-11-16. Last updated: 2026-11-16 (21:55 PST).*
Status: AUDIT REPORT, review only. Independent of the other three audit reports in this folder (not read).
Read-only on the repository; nothing refitted (NumPyro is not installed locally). Every number below is either
copied from a named file or computed from the retained survey table
`outputs/integrated_review_20261103/private/supported_measurement_uses.parquet`. Scratch scripts are in
`/private/tmp/audit_causal/` (may be cleared; the core recipes are restated in the appendix).

Labels: **COMPUTED** = I ran it. **FROM FILE** = copied from a result on disk. **INFERRED** = follows from the code
or the numbers but was not verified by a fit.

## Bottom line

The lobster ten-year effect (+0.677 [+0.178, +1.194] random walk, +0.630 [+0.102, +1.117] piecewise) is an
**after-designation divergence** between protected stations and the regional trend. It is not a before–after change.
The model identifies it by assuming that protected stations with no before surveys had no pre-existing differential
trend. That assumption cannot be checked at the 7 post-only reserves, and at the 6 before–after reserves it rests on
48 lobsters, 40 of them at one station that was already increasing before designation. The divergence itself is
real in the raw counts. What produced it is not separable with these data.

---

## 1. Findings that would change a conclusion

### F1. E10_total is the shared curve at age 10, and post-only reserves inform it through the after-period trend

**How it is built (code, `model_multi.py` lines 107–133, 371–378; `data_multi.py` `grid`).**

- `E10_total = basis_row(10) @ inc = inc[0] + inc[1] + 0.5·inc[2]`, the mean of the shared curve at ages 8 and 12.
  Check, FROM FILE `single_species_effect_bridge_full/effect_bridge_lob_rw.json`: g(8) = 0.7189, g(12) = 0.6361,
  mean 0.6775 = reported E10. Piecewise: (0.6863 + 0.5747)/2 = 0.6305.
- With one taxon there are no paths, so E10_total = E10_direct. It excludes the reserve step `L_mpa`, the reserve
  rate `D_mpa`, the year shock and the pretrend line. All but the pretrend have mean zero.
- The curve is forced through zero at age 0 (`g(0) = 0`; the designation year counts as after).
- Protected-station log density = station level + regional year effect + station AR(1) + pretrend line (before–after
  reserves only) + `after × [g(age) + L_m + D_m·age/10 + shock_t]`.

**What post-only reserves contribute.** Their level offset `lam` has an independent Normal(0, 3) prior and every
station also has its own random intercept, so the after-period *level* is absorbed. The *change within the after
period* is not absorbed: `g(a) − g(a_first)` is identified from how the protected-minus-regional difference moves
with years since designation. Most post-only stations are first surveyed at ages 0–4 (LTER 2012 = age 0; PISCO
islands 2003–2007; KFM added sites 2005 = age 2), so they inform nearly all of g(0→10). The term is the **curve**,
not the level and not the pretrend.

**Proof that this is what happens (FROM FILE, `v2_split/e2_lob_*_post.json`, negative binomial, flat baseline).**
A fit to the 7 post-only reserves alone (10 lobsters counted at protected stations in one or two before years at
four of them, none at the other three) returned
E10 = **+1.108 [+0.045, +2.059]** (random walk) and **+1.264 [+0.151, +2.370]** (piecewise). A ten-year "change"
with an interval excluding zero was estimated from reserves with essentially no surveys before designation.

**Identified by data or by prior?** By data, under two structural assumptions that the data cannot test at these
stations: (a) absent protection, a protected station would have tracked its region's year effect in parallel with
the reference stations for the whole after period; (b) the effect is zero at designation and grows from there.
Under (a) and (b) any post-designation divergence is an effect.

### F2. The before–after contrast for lobster rests on one station, and that station was already rising

COMPUTED from the parquet (matches `evidence_summary.json`: 48, 0.83, 5).

| | Lobster | Sheephead | Kelp, pooled | Kelp, plants only |
|---|---:|---:|---:|---:|
| Reserves / before–after / post-only | 13 / 6 / 7 | 17 / 7 / 10 | 13 / 7 / 6 | 13 / 6 / 7 |
| Counted at protected stations before designation (before–after reserves) | **48** | 884 | 28,594 | 1,808 |
| Largest single reserve's share | **0.83** (Scorpion) | 0.33 (Naples) | 0.64 (Naples) | 0.72 (Point Vicente) |
| Top two reserves' share | 0.96 | 0.53 | 0.95 | 0.88 |
| Before–after reserves with fewer than 20 counted before | **5 of 6** | 1 of 7 | 3 of 7 | 3 of 6 |
| Pre-designation survey years at those reserves | 3, 3, 3, 20, 20, 20 | 3, 5, 10, 11, 18, 18, 18 | 3, 3, 7, 7, 7, 11, 11 | 3, 3, 3, 7, 7, 7 |
| Protected stations with ≥20 counted before / all protected stations | **1 of 40** | 10 of 54 | 11 of 40 | 9 of 38 |
| Before share of all animals counted at protected stations | 0.6% (58 of 10,208) | 8.4% | 19.2% | 3.8% |

Lobster detail (COMPUTED): Campus Point 0 protected and 0 reference lobsters in 3 before years; Harris Point 0 and 0
in 20 years; Point Dume SMCA 1 and 2; Point Vicente 6 and 17; Santa Barbara Island 1 and 173; Scorpion 40 and 8.
Two of the six "before–after" reserves therefore carry no before contrast at all, and two more carry single digits.

The one informative station is `KFM|a-k-09` (Scorpion). Its counts by decade, COMPUTED:

| Station | 1983–92 | 1993–2002 | 2003–12 | 2013–22 |
|---|---:|---:|---:|---:|
| a-k-09, protected (per 1000 m²) | 12 (1.83) | 28 (3.89) | 95 (13.19) | 353 (54.48) |
| a-k-08, its only KFM reference | 1 (0.15) | 7 (0.97) | 4 (0.56) | 2 (0.31) |

The protected station more than doubled in the decade **before** designation (×2.1 in density), then rose ×3.4 and
×4.1. Its single reference counted 14 lobsters in 39 years. Whether a-k-09 after 2003 departed from its own earlier
trajectory depends on how that trajectory is extrapolated; the reference series is too sparse to say. At Santa
Barbara Island the protected station had 1 lobster in 20 before years and 5 in the first decade after; 105 of its
110 after-designation animals came in 2013–2023.

**Consequence.** No statement of the form "density rose relative to before designation" is supportable for lobster
beyond one station pair.

### F3. The lobster "continuing pretrend" is not estimated from pre-designation data

The pretrend line is `phi_m × (year − T)/10` at protected stations of before–after reserves, run through the after
years (`grid_rel` carries the factor `mpa_ba`; verified in `data_multi.py`). The decision report describes the
effect as measured against that extended line.

- FROM FILE: posterior `mu_pretrend` = **+0.507 [+0.052, +1.001]** per decade (random walk) and
  +0.529 [+0.077, +0.987] (piecewise). Per reserve the posteriors are +0.44 to +0.67, all near that mean, including
  Campus Point (+0.53) and Harris Point (+0.48) where **no lobster was counted before designation in either arm**.
- COMPUTED from before years only (Poisson, station and reserve-year effects, protected × time): Scorpion
  **−0.62 ± 0.84** per decade; Santa Barbara Island −0.43 ± 2.61; Point Vicente +22 ± 9 (three years, 6 animals);
  Point Dume SMCA not estimable; the other two all zero. Precision-weighted, about −0.4 ± 0.8.

The before data cannot produce a posterior of +0.51 with SD 0.29. Something else does. In the after years the
pretrend line is exactly collinear with the reserve rate `D_m·age/10`, but `D_m` has mean zero over all 13 reserves
while `phi_m` has a free mean over the 6 before–after reserves. So `mu_pretrend` absorbs **how much faster the
before–after-flagged reserves diverged after designation than the post-only reserves did** (INFERRED from the code;
supported by the split fits: before–after-only E10 +1.72 and +1.82, post-only-only +1.11 and +1.26, difference
+0.61 and +0.56; `mu_pretrend` under the same negative binomial family was +0.70 and +0.71). A second route to the same
place: zero counts carry no slope information, so a late rise at a station with almost no animals before (Santa
Barbara Island, 1 lobster in 20 years, per-reserve pretrend +0.65 and +0.67, the largest) is fitted as well by a
continuing log-linear line as by a response to protection.

**Consequences.**

1. For lobster the "pretrend-adjusted" E10 is, to a first approximation, the post-only reserves' after-period curve.
   Adding the pretrend term moved E10 toward the post-only estimate (negative binomial: +1.75 → +1.26; post-only
   alone +1.11).
2. The adjustment is applied to 6 of 13 reserves. The other 7 are assumed to have no pre-existing differential
   trend. If a pretrend were allowed at every reserve, the linear part of the curve would be identified only by the
   58 lobsters counted before designation at protected stations.
3. If the post-only reserves carried the same +0.5 per decade the model assigns to the before–after reserves, the
   implied correction at ten years is of the same size as the effect (+0.63 to +0.68). INFERRED; no fit tests it.

Sheephead has the mirror image: `mu_pretrend` is −0.17 and −0.10 (FROM FILE), which *raises* E10 from +0.20/+0.15
(flat) to +0.32/+0.21 (negative binomial) — the adjustment is working in the direction of the result there.

### F4. "Distinguishable from zero" has a margin of 0.04 log units and no influence check at the current specification

FROM FILE (`single_species_*`, `v2_split`, `v_big`, decision report):

| Specification (lobster) | Random walk | Piecewise |
|---|---|---|
| Negative binomial, flat baseline | +1.748 [+1.036, +2.412] | +1.820 [+1.103, +2.534] |
| Negative binomial, pretrend | +1.262 [+0.506, +1.987] | +1.294 [+0.518, +2.090] |
| Simple hurdle, pretrend (current) | +0.677 [+0.178, +1.194] | +0.630 [+0.102, +1.117] |
| Current minus mean known-zero effect (D3) | +0.542 [**+0.043**, +1.059] | +0.565 [**+0.037**, +1.052] |

- The estimate fell by 61–65% across three defensible specifications, and the 90% lower bound went from +1.04 and
  +1.10 to +0.04.
- **A placebo built from real reference stations leans three to six times further positive than the D3 correction.**
  The spatial placebo removes every protected station and relabels one reference station per reserve as protected.
  Under the current structure (three regions, regional drift, first-increment prior doubled; negative binomial, flat
  baseline) the 10 relabellings gave a mean lobster "effect" of **+0.425, range +0.085 to +1.081, 10 of 10
  positive** (FROM FILE, `xG/xG_lob_rw_rec_s*.json`; +0.355, +0.076 to +0.843 with the narrower prior,
  `xC3/xC3_lob_rw_three_s*.json`). Every individual interval covers zero and the relabellings share most of their
  data. D3 subtracts +0.135 and +0.066. If the reference-station lean under the hurdle family were even +0.2, the
  corrected lower bound would be below zero. It has not been run under the hurdle family or with the pretrend term.
- **How the regional trend is modelled moves the estimate by more than the margin.** Same roster, negative binomial,
  flat baseline, random walk (FROM FILE, `xE/`): one region +1.115 [+0.487, +1.742]; three regions +1.530; seven
  regions +1.534; seven regions with one shared trend +1.182; no trend term +1.90 (zero-inflated variant, +1.895); three regions with the doubled
  first-increment prior (current) +1.742. The choice between one shared trend and separate island and mainland
  trends is worth 0.35 to 0.42 log units, and the prior scale another 0.21. None of these has been rerun at the
  current specification.
- One of the 20 known-zero lobster sources (chain 3, index 0) refitted to **+0.667 [+0.184, +1.143]** under the
  random-walk curve, against the real +0.677 [+0.178, +1.194] (FROM FILE, `posterior_null_refit_detail.csv`). The
  real estimate exceeds all 20 null refits by 0.011 (random walk) and 0.158 (piecewise). An empirical tail area
  cannot be below 1/21 = 0.048 with 20 replicates. COMPUTED.
- Every leave-one-reserve-out fit (`v_big/v_loo_lob_*`, range +1.537 to +1.898), the evidence split, the label
  shuffles and the Point Dume leave-two-out were run under the negative binomial, where the effect was two to three
  times larger. A shift of the size seen there (−0.21 when Santa Barbara Island is dropped, −0.16 for Campus Point)
  would take the current D3 interval through zero. Under the current hurdle-plus-pretrend specification there is
  **no** leave-one-out, evidence split, label shuffle, spatial or time placebo, local-trend or alternative-region
  fit on disk (COMPUTED by scanning every lobster fit JSON under `validation/`: the only hurdle lobster fits are the
  full-roster fits and count hold-outs).
- The hurdle flat-baseline fit is still pending, so whether the pretrend term or the count family did the work in
  the last step is not yet known.

### F5. The known-zero tests share the model's identifying assumption, so they cannot detect a manufactured effect

**Conditional refits (`pilot_posterior_null_source.py`).** The generator sets `F = 0` and `inc = 0` and keeps
everything else, including the pretrend line (`d = level + trend + F`; only `F` is zeroed). So:

- The sources are not "no protected-after divergence". They still contain the +0.5 per decade line at the six
  before–after reserves through the after years, which by F3 is after-designation divergence under another name. The
  refit, which has the same term, assigns it to the same place. The test shows the model reproduces its own labelling.
- Whatever the real-data fit attributed to protection is removed along with `F`, including anything it attributed
  wrongly (a siting trend at a post-only reserve, a habitat-specific response to the regional rise). The test cannot
  see misattribution; it tests estimator calibration at zero given the model's own decomposition.
- Null-refit intervals are narrower than the real one (mean width 0.80 and 0.59 against 1.02 and 1.02), so the
  refits are an easier problem than the data.

**The positive mean.** COMPUTED from the two CSVs:

| Lobster | Conditional refits (hurdle, fitted histories kept) | Outright simulation, pretrend fit (negative binomial) |
|---|---|---|
| Random walk | +0.135, 17 of 20 positive | **−0.105**, 4 of 20 positive |
| Piecewise | +0.066, 14 of 20 positive | **−0.040**, 5 of 20 positive |

When the truth is simulated outright the same estimator leans negative for lobster; when fitted site histories are
kept it leans positive. The sign flips with the generator, not the estimator (the count family also differs, so
this is suggestive, not conclusive). A plausible mechanism (INFERRED): the fitted station AR(1) histories and
pretrend lines retain protected-after divergence that the source fit did not put in `F`, and the refit recovers
part of it. A pre-existing protected-site trend absorbed into station histories would reappear in the same way, and
+0.06 to +0.135 is the right order for a 10–20% leak of a +0.65 signal. The source arrays are on GRIT, so I could
not check whether null-source counts still diverge after designation.

Also COMPUTED: random-walk and piecewise refits of the same source correlate at 0.97 (lobster), 0.92 (sheephead),
0.95 (kelp). "Positive in all six arms" is three sets of 20 sources drawn from four source chains each, not six
independent results.

**Outright simulations (`single_species_null_summary.csv`).** The simulated pretrend is also multiplied by `mpa_ba`
(`run_multi.py` line 90), so post-only reserves have no pretrend in the simulated truth either. Neither test
includes a pre-existing or habitat-specific trend at a post-only reserve. What the outright simulation does show:
a +0.5 per decade pretrend at 6 of 13 reserves, fitted with a flat baseline, produces +0.257 (random walk, zero
covered 16 of 20) and +0.148 (piecewise) of false lobster effect. Those 6 reserves have before years to anchor
them; an untestable trend at the post-only reserves would bias more, not less (INFERRED).

### F6. At mainland reserves, years since designation is confounded with the 2014–2016 regional lobster rise

COMPUTED, lobsters per 1000 m², all stations: KFM 2.3–8.3 in 2010–2014, then 15.2–25.6 in 2015–2018; PISCO 1.5–10.3
then 13.0–21.1; LTER 4.7 (2012), 4.6 (2013), 13.3, 31.2, 17.8, 29.7, 45.1. All seven mainland reserves were
designated in 2012, so ages 2–6 are exactly the rise. Pooled protected/reference log ratio (COMPUTED, +0.5 animal):

| Cohort, program | Before | Ages 0–1 or 0–5 | Rise period | Latest |
|---|---:|---:|---:|---:|
| 2012 mainland, LTER | no surveys | −0.75 (2012–13) | +0.42 (2014–18) | +0.79 (2019–23) |
| 2012 mainland, PISCO | −0.33 (17 vs 37 animals) | +0.05 (2012–13) | +1.12 (2014–18) | +0.69 (2019–23) |
| 2003 islands, KFM | n/a (station mix changes in 2005) | +1.20 (2003–08) | +2.72 (2009–13), +2.49 (2014–18) | +1.32 (2019–23) |
| 2003 islands, PISCO | no surveys | +1.90 (2003–08) | +2.48 (2009–13), +2.52 (2014–18) | +1.91 (2019–23) |

The fitted curve reaches +0.55 (random walk) and +0.59 (piecewise) by age 4, which is 81% and 94% of E10. For the
mainland cohort that interval is 2012–2016. A stronger response of the protected sites to the regional rise for any
reason other than protection (habitat, depth, recruitment) is indistinguishable from protection in that cohort. The
LTER pair that dominates it is one protected and one reference station per reserve; dropping `LTER|IVEE` takes the
LTER divergence from +0.99 to +0.11 (COMPUTED).

### F7. The divergence is not sustained in the model's own curve or in the raw ratios

FROM FILE: g at ages 4, 8, 12, 16, 20 = +0.55, +0.72, +0.64, +0.49, +0.36 (SD 0.57 at age 20) random walk;
+0.59, +0.69, +0.57, +0.43, +0.33 (SD 0.47) piecewise. COMPUTED: at the 2003 island reserves, reference density rose
×2.4 (KFM) and ×2.1 (PISCO) between 2014–18 and 2019–23 while protected density changed ×0.75 and ×1.14, so the log
ratio fell by 1.2 and 0.6. Ages beyond 11 are informed by island reserves only. "Ten years" sits at the peak of the
curve; a reference catch-up is what an earlier response at better habitat would look like, though it does not rule
out protection.

### F8. Sheephead and kelp: where before data are informative, the raw before–after change is at or below zero

COMPUTED, histories (reserve × program) with ≥3 protected before years, ≥5 protected and ≥20 total animals before:

- Sheephead, 7 histories: −1.06, −0.26, −1.50, +0.16, +0.30, −0.26, +0.92; mean −0.24, median −0.26. Model
  +0.292 and +0.184. The after-only level at the other 15 histories averages +0.74.
- Kelp plants, 3 histories (all mainland PISCO): −0.04, −0.43, −0.27. The three island KFM reserves show +5.6, +5.6
  and −0.5 from 1, 0 and 4 plants counted before 2003. Model (pooled) +0.522 and +0.363.

Neither positive estimate is a before–after result. Both intervals already span zero, so the conclusion does not
change, but the sign of the point estimate should not be read as support from the before–after reserves.

---

## Which explanations the lobster data can separate

| Causal structure | Separable? | Data that would separate it | In `evidence_by_mpa.csv` / the parquet? |
|---|---|---|---|
| Protection effect | — | — | — |
| Reserve sited where lobsters were already increasing (continuing pretrend) | **NOT** at 7 post-only reserves; **NOT in practice** at 5 of 6 before–after reserves | ≥10 before years with tens of animals at protected and reference stations | Only Scorpion: 40 vs 8 animals, differential trend −0.62 ± 0.84; the protected station itself doubled before designation |
| Reserve sited at better habitat, level difference only | **DISTINGUISHABLE** (and handled) | Station intercepts, Normal(0, 3) offsets | Yes; the after-only level (raw mean log ratio +1.95 over 13 histories) does not enter E10 |
| Better habitat responds more to regional change (habitat × year) | **NOT** | Protected and reference stations matched on habitat and depth, or before data spanning an earlier regional rise | No habitat covariates; only the island cohort diverged before 2014 |
| Reference sites degrading (displaced fishing effort) | **PARTLY** | Absolute reference trajectories; fishing effort by block | Trajectories yes: KFM references flat (8 → 6; 173 → 180), mainland references rose. Effort data no |
| Survey-program artefact confounded with protection | **DISTINGUISHABLE**, not supported | Program, month, depth zone by status | Yes; balanced (section 2) |
| Island versus mainland regional trend | **PARTLY** | Region-specific curves; reserves of both designation years in one region | Region, designation year and age are confounded: all island reserves 2003, all mainland 2012. No region-specific E10 on disk |
| LTER surveys begin in the designation year | **NOT** for those stations | Any LTER lobster survey before 2012 | None exist; LTER holds 62% of protected-after animals (6,321 of 10,150) |

---

## 2. Attacks that failed (what held)

1. **The after-designation divergence exists in the raw counts.** Pooled change in protected/reference log ratio
   from ages 0–3 to ages 6–11: +1.91 (2003 KFM), +1.04 (2003 PISCO), +0.99 (2012 LTER), +0.16 (2012 PISCO). Same
   sign as the model in all four groups and of comparable or larger size. The model is not inventing a divergence.
2. **The island divergence pre-dates the regional rise.** 2003 cohort log ratio went from +1.20 to +2.72 (KFM) and
   +1.90 to +2.48 (PISCO) by 2009–2013. F6 applies to the mainland cohort only.
3. **Not a reference decline at the two reserves with long before series.** Scorpion reference 8 → 6 animals over
   equal 20-year spans, Santa Barbara Island references 173 → 180, while protected stations went 40 → 448 and
   1 → 110.
4. **Survey timing and depth are balanced.** Mean survey month protected / reference: KFM 7.33 / 7.04, LTER
   8.00 / 8.06, PISCO 7.78 / 7.69. Share of units surveyed October–March (fishing season): KFM 0.049 / 0.031,
   PISCO 0.156 / 0.171. PISCO depth-zone shares within 3 points. Protected and reference are always compared within
   one program.
5. **Level differences at post-only reserves do not leak into E10.** Code: Normal(0, 3) offset plus station
   intercepts. An earlier fit that saved the offsets (`xC3/xC3_lob_rw_three_s2.json`, different roster) has Gull
   Island at 0.0 [−5.1, +4.7], which is the prior.
6. **Shared Arroyo Quemado stations.** Verified in code that a reference station's home reserve enters only terms
   multiplied by the protected flag, so the double membership does not change the fit. The two PISCO stations
   counted 8 lobsters in total. Dropping both histories that use them moves the equal-history bridge mean from
   +0.748 to +0.746.
7. **Point Dume.** Leave-two-reserves-out, negative binomial with pretrend: lobster +1.262 → +1.243 and
   +1.294 → +1.282 (FROM FILE). Sheephead +0.319 → +0.263 and +0.206 → +0.160, which is 18–22% of a small estimate.
8. **No single reserve drives the negative binomial flat fit.** Thirteen leave-one-out fits range +1.537 (drop Santa
   Barbara Island) to +1.898 (drop Matlahuayl).
9. **Leave-one-out of the per-history bridge contrasts** (COMPUTED from `single_species_effect_bridge_history.csv`):

   | | Mean | Leave one history out | Leave one reserve out | Reserve-flag before–after / post-only | History has ≥3 protected before years / none |
   |---|---:|---|---|---|---|
   | Lobster rw | +0.748 | +0.713 to +0.797 | +0.690 (Anacapa) to +0.845 (Harris Pt) | +0.606 (9) / +0.875 (10) | +0.678 (6) / +0.780 (13) |
   | Lobster pw | +0.736 | +0.695 to +0.783 | +0.695 (Pt Dume SMR) to +0.830 (Harris Pt) | +0.654 / +0.810 | +0.709 / +0.749 |
   | Sheephead rw | +0.331 | +0.300 to +0.350 | +0.292 (Naples) to +0.361 (South Pt) | +0.381 (12) / +0.281 (12) | +0.350 (9) / +0.319 (15) |
   | Sheephead pw | +0.230 | +0.206 to +0.249 | +0.190 to +0.256 | +0.273 / +0.187 | +0.263 / +0.211 |
   | Kelp rw | +0.783 | +0.686 to +0.920 | +0.602 (Anacapa) to +1.020 (Harris Pt) | +0.521 (11) / +1.143 (8) | +0.594 (8) / +0.920 (11) |
   | Kelp pw | +0.763 | +0.667 to +0.899 | +0.581 to +0.995 | +0.519 / +1.097 | +0.576 / +0.898 |

   The ranges are narrow, but **this stability is by construction**: every history's contrast is the same shared
   curve plus shrunken reserve terms from one fit. It measures how evenly the fitted term is spread, not how much
   any reserve's data move the fit. It is not a substitute for refitting without a reserve.
10. **The lobster time placebo does not show a false effect, though it is weak.** KFM years before 2003 with a fake
    1992 designation (1,620 units, negative binomial; `g6time/`, `R6t/`, `xD/`): −0.01 to −0.12 piecewise and
    −0.12 to −0.55 random walk, every interval covering zero (widths 1.4 to 4.2). The negative sign agrees with my
    before-only differential trend at Scorpion (−0.62 ± 0.84). A few dozen animals at two station pairs cannot
    exclude a pretrend of +0.5 per decade either.
11. **Arithmetic and evidence counts reproduce.** E10 = (g8 + g12)/2 in both lobster fits; chains agree (+0.668 to
    +0.690); the before-count summary matches `evidence_summary.json`.

Single-station dependence I could show from raw counts only (Q6): the 2003 PISCO divergence changes sign when one
reference station is dropped (+1.04 → −0.23 without `PISCO|SCI_SCORPION_E`), because only 12 reference lobsters
were counted in ages 0–5; the KFM divergence stays between +1.13 and +2.38 under any single-station drop; 68% of
protected-after lobsters are in histories with one reference station and 81% in histories with one protected
station. Because the model compares to a regional year effect, not a matched reference, this is a statement about
the raw contrasts, not a demonstrated sensitivity of the fit.

## 3. What I could not test, and why

- **Any refit at the current specification** (hurdle, pretrend): leave-one-reserve, leave-one-station or
  leave-one-program out; before–after-only and post-only-only; pretrend at all reserves or at none; local reserve
  trend (`--cluster-drift`); seven regions; label shuffles. NumPyro is not installed and cluster jobs were out of
  scope. These are the fits F3 and F4 call for. The two most informative would be (a) lobster hurdle with and
  without the pretrend term on the post-only reserves alone and on the before–after reserves alone, and (b)
  leave-one-reserve-out at the current specification.
- **Whether known-zero sources still diverge after designation.** The source count arrays are on GRIT; only
  summaries are local.
- **Results still arriving.** At 21:47 PST neither `single_species_effect_bridge_evidence/` nor
  `kelp_plants_bridge_holdout/` existed, and the hurdle flat-baseline fits
  (`jobs/single_species_hurdle_flat_baseline.tsv`) had no results. The decision report's before–after and post-only
  bridge columns are "pending".
- **Per-reserve terms in the current fits.** The hurdle JSONs do not save `lambda`, `D_mpa` or `L_mpa`, so I could
  not show reserve by reserve where the pretrend and rate terms trade off.
- **Displaced fishing effort.** No effort or landings data in the repository.
- **A model-free stand-in for the fit.** A fixed-effects Poisson regression on the same cells (station and
  region-year effects, same age basis) was unstable and dominated by the four LTER stations: +1.55 [+0.83, +2.26]
  flat, +0.49 [−0.26, +1.24] with the pretrend at before–after reserves, +0.28 [−0.19, +0.75] on post-only reserves
  alone. I do not rely on it; it only shows that a non-hierarchical estimator does not reproduce an interval
  excluding zero once a pretrend is allowed.

---

## The sentence the lobster result supports

*At 13 southern California reserves, lobster density at protected stations rose relative to the regional trend over
the decade after designation, by about a factor of two in the model (+0.63 to +0.68 log units, 90% lower bound
+0.04 to +0.18 depending on the null-bias correction); because only 58 lobsters were counted at protected stations
before designation, 40 of them at one station that was already increasing, the data cannot separate protection from
a pre-existing or habitat-specific trend at the protected sites.*

That is materially weaker than "protection increased lobster density". It is an after-designation divergence
consistent with protection, not a before–after effect.

---

## Appendix: how to reproduce

All from `supported_measurement_uses.parquet` with `Resp == "Den"` (kelp: `"Bio"`, `Source != "Landsat"`),
`MPA = series_id.split("|")[0]`, `station = Source + "|" + site`, `n = round(density × area)`, physical units
de-duplicated on `unit_id`, `after = year >= MPA_Start`.

- **F2 table:** before–after flag = ≥3 pre-designation years with both statuses surveyed (as `data.build`); sum `n`
  over protected units before designation by reserve and by station.
- **Decade counts:** `Source == "KFM"`, `site in {a-k-09, a-k-08, a-k-14}`, sum `n` and `area` by decade.
- **F3 before-only trend:** before years at before–after reserves; Poisson GLM, offset log area, station dummies,
  reserve × year dummies, one coefficient on `protected × (year − T)/10`; quasi-Poisson scale on the standard error.
- **Raw log ratios:** `log((n_prot + 0.5)/area_prot) − log((n_ref + 0.5)/area_ref)` pooled over the stated years,
  per reserve × program (membership rows, so a shared reference counts in each comparison) or per designation
  cohort × program.
- **Null comparison:** `posterior_null_refit_report/posterior_null_refit_detail.csv` (usable rows) and
  `single_species_null_summary.csv` (last attempt per seed), mean and sign of `effect` by taxon, curve and variant.
- **Bridge leave-one-out:** means of the `mean` column of `single_species_effect_bridge_history.csv`, dropping one
  history or all histories of one reserve.
- **Fit values:** keys `lob:E10_total`, `lob:g_knots`, `lob:mu_pretrend`, `lob:pretrend`, `mpas` in
  `single_species_effect_bridge_full/effect_bridge_lob_{rw,pw}.json`; split and leave-one-out fits in `v2_split/`
  and `v_big/`.
