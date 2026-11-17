# Audit: what is the positive known-zero mean, and is subtracting it (rule D3) right?

*Created: 2026-11-16. Last updated: 2026-11-16.*
Status: AUDIT REPORT v1 — read-only review; no code, doc, output or git change. Auditor lens: specificity of the bias.
Scratch scripts: `/private/tmp/claude-504/-Users-adrianstier-sbc-donham-kelp-mpa-cascade/00fa6c94-2e7a-4af1-8ec2-833a2b9adb7e/scratchpad/bias/` (`load.py`, `t1.py`, `t3.py`, `t5.py`, `t6.py`, `t7.py`).
All paths below are under `outputs/joint_model_20261109/validation/` unless stated. "COMPUTED" = I recomputed it from the files named. "INFERRED" = reasoning from code or from stored summaries; not run.

## 1. Verdict: generator versus estimator

**The stored results cannot separate the two, and I am not going to pretend they do.** What they do establish:

- The offset is real, and it is in the generated data as the model reads them, not in either curve prior.
- It is not a general lean of the latent model or its priors: the code has no asymmetry, and fresh-history
  known-zero simulations with a matched model average zero.
- The two candidate sources that remain are (i) the hurdle observation layer, which has never been fitted to a
  fresh-history known-zero data set, and (ii) the retained site histories. Nothing on disk tests either directly.
- **D3's outcome does not depend on the answer** for the three responses it is applied to. Lobster excludes zero with
  or without the subtraction; sheephead and pooled kelp do not, with or without it. D3 is defensible as a
  worst-case bound. It should not be described as a bias correction, and the "robust" label for lobster rests on a
  margin of 0.04 log units against a posterior SD of 0.31.

### 1.1 The six arm means reproduce (COMPUTED, `posterior_null_refits/*.json`, 115 usable of 120)

| Taxon | Curve | n | Mean E10 | SD across replicas | SE | Mean of posterior medians | Mean posterior SD | Zero in 90% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lob | rw | 20 | +0.1352 | 0.196 | 0.044 | +0.131 | 0.246 | 19/20 |
| lob | piecewise | 20 | +0.0657 | 0.135 | 0.030 | +0.054 | 0.184 | 20/20 |
| shp | rw | 20 | +0.1175 | 0.107 | 0.024 | +0.114 | 0.152 | 18/20 |
| shp | piecewise | 20 | +0.0630 | 0.068 | 0.015 | +0.049 | 0.117 | 20/20 |
| kelp | rw | 16 | +0.1201 | 0.133 | 0.033 | +0.118 | 0.229 | 16/16 |
| kelp | piecewise | 19 | +0.0626 | 0.083 | 0.019 | +0.039 | 0.183 | 19/19 |

Usability flags and effects match `posterior_null_refit_report/posterior_null_refit_detail.csv` exactly (maximum
difference 0.0). 92 of 115 refits have a positive mean; all 24 taxon × curve × source-chain cell means are positive.
Pooled across taxa (inverse-variance): **piecewise +0.063, SE 0.011 (95% CI +0.042 to +0.085); random walk +0.121,
SE 0.018 (+0.086 to +0.156)**. Treating the 12 source chains as the units gives +0.064 (SE 0.010) and +0.125
(SE 0.015), so clustering by source chain changes nothing.

### 1.2 Variance decomposition (COMPUTED)

- **Between source chains: none.** One-way random-effects ANOVA by chain within each arm gives a between-chain
  variance of 0 in five arms and 0.0005 in the sixth (shp rw, intraclass correlation 0.04); F = 0.33 to 1.21,
  p = 0.34 to 0.81. The offset does not track which source chain a replica came from.
- **Between the two curves on the same replica: almost entirely shared.** Correlation of rw and piecewise effects
  across identical replicas: lobster 0.966, sheephead 0.922, kelp 0.953 (Spearman 0.90 to 0.93). Replica-level
  variance is 0.027 / 0.007 / 0.011 against curve-specific residual variance 0.0014 / 0.0007 / 0.0013.
- **The curve effect is multiplicative, not additive.** Paired rw-minus-piecewise difference: lobster +0.070
  (SE 0.017, 17 of 20 positive), sheephead +0.055 (SE 0.012, 16 of 20), kelp +0.046 (SE 0.019, 11 of 15). Regressing
  rw on piecewise through the origin gives slopes 1.54, 1.64 and 1.72; the ordinary-least-squares intercepts are
  +0.043, +0.026 and −0.013. A replica that reads +x under piecewise reads about 1.6x under rw.

Reading: both curves see the same replica-specific signal and the piecewise prior shrinks it by about 40%. The
random-walk prior on E10 is nearly flat (INFERRED from `model_multi.py` lines 111–114: E10 = 2.5·inc_first +
1.5·step1 + 0.5·step2 with inc_first ~ Normal(0, 1.2), prior SD about 3). So the rw value, about +0.12, is the size of
the signal present in the generated counts, and the piecewise +0.063 is that signal after shrinkage. **The larger rw
mean is therefore not evidence that the bias "tracks the refit curve" in the estimator sense.** The brief's test
(tracks the source draw → generator; tracks the curve → estimator) does not discriminate here, because a data-level
signal from either origin produces exactly this pattern.

### 1.3 Mean versus median (COMPUTED)

Random-walk posteriors are symmetric: mean minus median +0.002 to +0.004, upper/lower tail ratio 1.00 to 1.02, mean
equals the 5%/95% midpoint to within 0.003. Piecewise posteriors are mildly right-skewed (mean minus median +0.012
lobster, +0.015 sheephead, +0.023 kelp; tail ratio 1.19 to 1.30; mean above median in 70 to 84% of refits).
Summarising by the median would move the piecewise arms from +0.066 / +0.063 / +0.063 to +0.054 / +0.049 / +0.039
and leave the rw arms at +0.131 / +0.114 / +0.118. **Skew explains 18 to 37% of the piecewise offset and none of the
rw offset. It is not the explanation.**

### 1.4 The control: fresh histories, truth exactly zero (COMPUTED, `single_species_null_summary.csv` plus the 247 JSONs)

All 240 cells usable after the 7 repairs; truth 0.0 and simulated pretrend [0.5, 0.3] confirmed in every JSON;
negative-binomial counts. The pretrend fits are the correctly specified ones.

| Taxon | Curve | Pretrend fit: mean (SE) | Flat fit: mean (SE) | Conditional hurdle refit | Conditional − control (SE) | z |
|---|---|---:|---:|---:|---:|---:|
| lob | rw | −0.105 (0.062) | +0.257 (0.061) | +0.135 | +0.240 (0.076) | 3.2 |
| lob | piecewise | −0.040 (0.039) | +0.148 (0.039) | +0.066 | +0.106 (0.049) | 2.2 |
| shp | rw | +0.020 (0.048) | +0.282 (0.053) | +0.117 | +0.097 (0.053) | 1.8 |
| shp | piecewise | +0.011 (0.026) | +0.180 (0.042) | +0.063 | +0.052 (0.030) | 1.7 |
| kelp | rw | +0.107 (0.095) | +0.384 (0.084) | +0.120 | +0.013 (0.100) | 0.1 |
| kelp | piecewise | +0.031 (0.044) | +0.214 (0.056) | +0.063 | +0.032 (0.048) | 0.7 |

The readiness document's six figures (−0.105, −0.040, +0.020, +0.011, +0.107, +0.031) reproduce. Pooled control bias:
**piecewise +0.002 (SE 0.020), rw −0.008 (SE 0.035)**. Pooled conditional-minus-control: piecewise +0.063
(SE 0.025, z = 2.5), rw +0.117 (SE 0.046, z = 2.6). The gap is carried by lobster and sheephead; kelp's control is too
noisy to say anything (SE 0.044 to 0.095).

Two further fresh-history controls already on disk agree (COMPUTED, `null_parallel_repaired_trial.csv`,
`null_siting_trial.csv`; urchins, negative binomial): with no pretrend in source or fit, purple +0.008 (SE 0.078) rw
and +0.017 (SE 0.044) piecewise, red +0.005 (0.060) and +0.005 (0.036). With a simulated +0.5 pretrend and a matched
pretrend fit they are +0.144 (0.072), +0.080 (0.035), +0.112 (0.067) and +0.073 (0.031).

What this implies, with the differences between studies accounted for:

| Difference | Consequence for the comparison |
|---|---|
| Count family: negative binomial (control) versus simple hurdle (conditional) | The hurdle layer has **no** fresh-history known-zero evidence at all. `single_species_hurdle_null_summary.csv` is a header with no rows; the four files in `single_species_hurdle_null_smoke/` are one seed at 100 draws. This is the one estimator-side candidate the controls cannot rule out. |
| Histories: freshly simulated versus retained from a fit to real data | The retained latent levels, visit effects, region-year effects and pretrends are conditioned on the real counts. This is the generator-side candidate. |
| Nuisance values: generic `TRUTHS` (lobster-like for lob and shp, urchin-like for kelp; `run_multi.py` `SIM_TRUTH`) versus fitted posteriors | Control replicate SDs are 1.3 to 3.2 times the conditional ones, so the control is a weaker instrument per fit. |
| Pretrend: simulated +0.5 ± 0.3 in all three control taxa; retained in the conditional source for lob (+0.53) and shp (−0.10), absent for kelp | Matched in each study taken alone. The urchin rows above show that a partly unrecovered positive pretrend can itself give +0.07 to +0.14 with a matched fit, so "pretrend fits are unbiased" is not a safe general statement. |
| Sampler: 1,500/1,500 versus 3,000/6,000 thin 2 | Not material; all R-hat ≤ 1.05. |

Conclusion from the control: **the latent model and its priors do not lean positive at a zero truth with fresh
histories under the negative binomial** (pooled within ±0.04 piecewise, ±0.07 rw at 95%). So explanation (a) in its
plain form, "the model or its priors lean positive", is not supported. The conditional offset comes from something the
conditional study has and the control lacks: the hurdle layer, the retained histories, or both.

### 1.5 Structure of the model and of the zeroing (read from `code/joint_model/model_multi.py`)

No structural asymmetry in E10 (INFERRED from code; every line checked):

- Piecewise: `s_inc = sample("sigma_curve", HN(0.4 * inc_scale))`, `inc = s_inc * sample("z_curve", Normal(0, 1))`
  (lines 108–109). A half-normal scale times a symmetric draw is symmetric about zero.
- Random walk: `first_inc ~ Normal(0, 0.6 * inc_scale)`, `steps = s_inc * Normal(0, 1)`, `inc = first_inc +
  [0, cumsum(steps)]` (lines 111–114). Symmetric.
- `E10_total = basis_row(10.0) @ inc[g]` (lines 374, 378), a linear function: inc0 + inc1 + 0.5·inc2. No
  transformation, no positivity or monotonicity constraint, no non-zero prior mean.
- The other protection terms, `Lm` (tau_L · z), `Dm` (tau_D · z) and `omega` (sigma_shock · z), are all half-normal
  scale times Normal(0, 1) (lines 117–131). Symmetric.

What `counterfactual_zero=True` zeroes, and what it leaves:

- Zeroed (line 353, `F = jnp.zeros_like(L["F"])`, and line 371 for the reported `inc`): the whole of
  `F = grid_after * (grid_B @ inc + Lm[m] + Dm[m] * grid_age / 10 + omega)` (line 133). That is the curve, the
  reserve-level step, the reserve-level slope and the after-year shock.
- **Not zeroed, and correlated with protection status:**
  1. `L["trend"]`, the pretrend: `phi[m] * D["grid_rel"]` (line 160), where `grid_rel = (year − T)/10 * st_prot *
     mpa_ba` (`data_multi.py`, `grid()`). It is non-zero only at protected stations of before–after reserves and it
     **keeps growing after designation**. The lobster and sheephead sources were fitted with
     `pretrend=(a.taxon != "kelp")` (`pilot_posterior_null_source.py`), so their generated counts contain a
     protected-minus-reference divergence after designation: about +0.53 log units per decade for lobster
     (4-chain real fit `single_species_effect_bridge_full/effect_bridge_lob_pw.json`: mu_pretrend +0.529, SD 0.280)
     and −0.10 for sheephead (−0.099, SD 0.182). By the model's definition E10 is departure from that line, and the
     refits carry `--pretrend`, so the truth is zero in the model's own terms. It is not zero in the plain sense of
     "protected and reference trajectories are parallel".
  2. `L["level"]`: station baseline plus `st_prot * lam` (line 62) plus the station AR(1) deviation. The deviations
     are posterior draws given the real counts, so at protected stations after designation they hold whatever part
     of the real response the source fit did not assign to `F`.
  3. The visit effects `nu` (per station-date), also posterior draws given real counts.
- Not zeroed, not status-specific: region-year effects and drifts, zone, month, dispersion and hurdle parameters.

So yes, retained terms can carry a post-designation divergence: (1) by construction for lobster and sheephead, and
(2)–(3) for all three taxa to the extent the source fit's priors shrank `F`.

### 1.6 Tests of the specific generator mechanisms (COMPUTED)

- **Pretrend misattribution: fails as an explanation.** Refits recover the retained pretrend: lobster mu_pretrend
  +0.546 (piecewise refits) and +0.506 (rw) against +0.529 in the source model; sheephead −0.178 and −0.207 against
  −0.099 (a gap of 1.4 to 2 SE given 20 source draws with SD 0.18). Regressing E10 on recovered mu_pretrend across
  replicas and evaluating at the source value leaves the offset unchanged: lobster +0.069 / +0.125, sheephead
  +0.072 / +0.123. Sheephead's retained pretrend is negative, so shrinking it toward zero would push E10 down, not
  up. Kelp has no pretrend term in source or refit and shows the same offset.
- **Leak proportional to the real effect: disfavoured.** Real hurdle effects (`single_species_effect_bridge_full/`):
  lobster +0.677 rw / +0.630 piecewise, sheephead +0.292 / +0.184, pooled kelp +0.522 / +0.363. Lobster is 2.3 (rw)
  to 3.4 (piecewise) times sheephead. The known-zero means are in the ratio 1.15 and 1.04. Offset over real effect is
  20% / 10% (lobster), 40% / 34% (sheephead), 23% / 17% (kelp). A proportional model is rejected at p = 0.045
  (piecewise) and not at p = 0.13 (rw); a constant fits with Q = 0.01 and 0.13 on 2 d.f.
- **Offset proportional to interval width (a prior-pull signature): not supported either.** Offset over mean 90%
  width is 0.16 / 0.17 / 0.24 (rw) and 0.11 / 0.11 / 0.17 (piecewise). Widths differ by 24% (coefficient of variation)
  across taxa while the offsets differ by 3 to 8%.
- **Shape.** The offset is already present at the first knot in every arm: g(4) = +0.085 (kelp rw, 4.9 SE), +0.076
  (shp rw, 4.6 SE), +0.070 (lob rw, 3.4 SE), +0.079 / +0.052 / +0.033 piecewise. For kelp it is flat afterwards
  (g(20) − g(8) = −0.011, SE 0.057). For lobster it keeps rising (g(20) = +0.241; g(20) − g(8) = +0.113, SE 0.039),
  whereas the real lobster curve falls after age 8 (real rw g = 0.55, 0.72, 0.64, 0.49, 0.36). The known-zero curve
  does not mirror the real curve, which a leak of a fixed fraction of the real response would.
- **Leftover from piecewise shrinkage in the source** (INFERRED mechanism, COMPUTED prediction). Every source is a
  piecewise fit. If the part of the real response that the piecewise prior shrinks away stays in the retained
  histories, an rw refit should read about (real rw E10 − real piecewise E10): +0.047 lobster, +0.108 sheephead,
  +0.159 kelp. Observed +0.135 (SE 0.044), +0.117 (0.024), +0.120 (0.033). Chi-square 5.6 on 3 d.f., p = 0.14:
  sheephead and kelp fit, lobster is 2 SE too high. Against it: the expected-count contributions of the whole of `F`
  barely differ between curves for lobster (+0.748 against +0.736) and kelp (+0.783 against +0.763), so the piecewise
  source removes about as much total response as an rw source would. This mechanism would force the sign of the
  offset to equal the sign of the real effect, which is positive in all three taxa, so the common sign is no
  evidence against it; these three taxa cannot test it.

No single generator mechanism accounts for all three taxa. No estimator mechanism is identified in the code. That is
the honest state.

### 1.7 Verdict on D3

- **Outcome: unchanged under either reading.** Lobster: +0.677 [+0.178, +1.194] rw and +0.630 [+0.102, +1.117]
  piecewise before subtraction; lower bounds +0.043 and +0.037 after. Sheephead ([−0.012, +0.611], [−0.058, +0.469])
  and pooled kelp ([−0.041, +1.060], [−0.141, +0.899]) span zero before any subtraction.
- **If the offset is an estimator property**, D3 is right in direction and slightly lenient, because it subtracts a
  point value and ignores that value's uncertainty. Subtracting the upper one-sided 95% bound of each arm mean
  instead gives lobster lower bounds of −0.029 (rw) and −0.013 (piecewise). Adding the uncertainties in quadrature
  gives +0.038 and +0.034. Using the pooled-per-curve upper bounds (rw +0.150, piecewise +0.081) gives +0.028 and
  +0.021. Lobster's "robust" label flips on which of these is chosen.
- **If the offset is a generator property**, D3 over-corrects by the whole amount and the unadjusted intervals
  stand. Lobster is then comfortably clear of zero.
- **The number that should stand in for the bias:** per curve, pooled over the three taxa, because the arms are
  homogeneous within a curve: **piecewise +0.06 (95% CI +0.04 to +0.09); random walk +0.12 (95% CI +0.09 to
  +0.16).** This describes the offset of this conditional test. As a bias of the real estimates the defensible range
  is from 0 (fresh-history controls: +0.002 SE 0.020 and −0.008 SE 0.035) to those values. Report it as an upper
  bound and show adjusted and unadjusted intervals side by side. Do not report +0.542 and +0.565 as corrected
  lobster effects.
- Wording: lobster's lower bound after worst-case subtraction is 0.04 log units above zero on a posterior SD of
  0.31, a one-sided tail of about 4% against the 5% threshold. "Excludes zero under the worst-case offset, narrowly"
  is accurate. "Robust" overstates it.

## 2. Other findings that would change a conclusion

1. **The plan compares the offset with the wrong real effects.** `docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md`
   says the offset is "5–10% of the lobster ten-year effect (+1.26, +1.29)" and "about a third of the sheephead
   effect (+0.32, +0.21)". Those are the negative-binomial pretrend fits. The known-zero refits and D3 use the hurdle
   family, where lobster is +0.677 / +0.630. Against the matching fits the offset is 20% (rw) and 10% (piecewise) of
   the lobster effect and 40% / 34% of the sheephead effect. Separately, moving from negative binomial to hurdle
   halves the lobster ten-year effect; that is outside my lens and I flag it only.
2. **"Coverage is nominal, so intervals are honest" claims more than the test shows.** 112 of 115 intervals contain
   zero (97%). Standardised effects (mean / posterior SD) have SD 0.43 to 0.74 across replicas, not 1. The same is
   true of the fresh-history control (ratio of replicate SD to posterior SD 0.52 to 0.99), so this is how a
   shrinkage estimator behaves at a zero truth, not a defect of the conditional design. But over-coverage at zero
   says nothing about coverage at a non-zero effect, and it coexists with an offset of 0.3 to 0.75 posterior SD.
3. **The kelp rw arm mean is raised by the numerical exclusions.** Four kelp rw refits fail the depth gate; their
   estimates are in the JSONs, and the depth-13 reruns in `posterior_null_refits_depth13/` reproduce them to within
   0.014. On all 20 replicas the kelp rw mean is +0.103 or +0.104, not +0.120 (16 usable). Kelp piecewise is +0.0635
   on 20 against +0.0626 on 19. Immaterial for D3 because kelp spans zero anyway, but the reported "+0.117 to +0.135"
   range for rw depends on it.
4. **"3 to 5 standard errors from zero within an arm" is correct** (t = 2.2 to 4.9 by arm; 2.7 to 6.1 with source
   chains as clusters). I tried to argue that the 115 refits are really three histories and that the offset is
   history-level noise. The attempt fails: replicate scatter relative to posterior SD is the same in the conditional
   study as in the fresh-history control for lobster and sheephead (0.79 against 0.78, 0.70 against 0.69 under rw),
   so the replicas are not visibly under-dispersed. The offset is a real feature of this generator-plus-estimator
   pair.
5. **A real-history placebo that involves no generator gives offsets of both signs** (COMPUTED, `v2_perm/`, 40 label
   shuffles per arm, negative binomial, flat baseline): lobster −0.105 (SE 0.043) rw and −0.066 (0.026) piecewise;
   sheephead +0.139 (0.023) and +0.090 (0.017); pooled kelp −0.271 (0.047) and −0.039 (0.025). The project's own
   report says these shifts "cannot be attributed to model bias alone". I use them only to note that on real
   histories under the negative binomial the model's zero-effect offsets are taxon-specific in sign, not uniformly
   positive. A uniform +0.12 in the hurdle conditional test is therefore not something the earlier placebos
   predicted.

## 3. Attacks that failed

- **Reproduction.** All six arm means, usable counts and coverage counts match the report and the detail CSV exactly.
- **Structural asymmetry in the code.** None found. Priors on every protection term are symmetric and E10 is linear.
- **Generator bug.** `pilot_posterior_null_source.py` draws from the same hurdle likelihood the model fits
  (zero probability `expit(a − b·log1p(mu))`, zero-truncated negative binomial with mean `mu` and size `phi` by
  inverse CDF). The likelihood in `observe()` is the correct zero-truncated form. Every latent site is supplied from
  the posterior, so `Predictive` samples nothing from the prior; the script's own assertion that expected counts on
  unaffected units are identical with and without zeroing, under two different random keys, confirms it
  (`unaffected_mean_max_difference` is 0.0 in the source JSONs). Source and refit share regions, drift, `inc_scale`
  and the pretrend switch.
- **Mean versus median.** Removes at most a third of the piecewise offset and none of the rw offset.
- **Source-chain dependence.** Intraclass correlation 0 to 0.04.
- **Pretrend under-recovery** as the common cause. Recovered within noise; wrong sign for sheephead; absent for kelp.
- **"The curve prior causes it."** The curves differ by a multiplicative shrinkage on a shared signal (r = 0.92 to
  0.97), not by an additive term.
- **"It is three histories, not 115 fits."** See finding 4 in section 2.

## 4. What I could not test, and the run that would settle it

- **No refits or prior draws.** NumPyro and JAX are not installed locally, so nothing here is a new fit.
- **The retained signal itself.** The generated count arrays (`.npz`) and the source chains' posterior draws are
  not in the repository. `posterior_null_source/*.json` and the three CSVs hold only count summaries (zero share,
  99th percentile, mixed-visit share), so the post-designation protected-minus-reference contrast left in the
  zeroed expected counts cannot be computed from what is on disk. That one number per source draw would decide the
  generator question directly.
- **The hurdle layer on fresh histories.** Never run beyond one-seed smokes.
- **Plants-only kelp refits.** `validation/kelp_plants_null_refits/` does not exist. Only the source report and CSVs
  in `kelp_plants_null_source/` are present. Every kelp number above is the pooled 13,940-unit roster, to which D4
  says D3 should not be applied.

**The run that separates the two, with the present command line.** Fresh histories, hurdle family on both sides,
truth zero by construction, no pretrend in source or fit (the same structure as the kelp conditional arm):

```
python3 code/joint_model/run_multi.py simulate --taxa kelp --no-paths --scenario nopaths --sim-strict-null \
  --sim-count-obs hurdle --count-obs hurdle --curve {rw|piecewise} --seed {101..200} \
  --cpus 1 --chains 1 --warmup 3000 --samples 6000 --thin 2 --depth 12 \
  --name hurdle_fresh_null_kelp_{curve}_s{seed} --out <dated snapshot>/out/hurdle_fresh_null
```

200 single-chain tasks. `run_multi.py` refuses `--chains` above 1 with `--sim-count-obs hurdle` (lines 684–685,
"hurdle null generator fails the program-level source check"), so R-hat is unavailable unless that guard is lifted.
The hurdle simulator exists for the pooled kelp roster only (`simulate()` asserts programs KFM, LTER, PISCO). Its
failure of program-level realism does not matter for this question; because the conditional offset is the same in
all three taxa, kelp alone is enough to test whether the hurdle layer is the cause. 100 seeds per curve are needed
because fresh-history kelp estimates scatter with SD about 0.42 (rw) and 0.20 (piecewise), giving SE about 0.042 and
0.020. Reading: a mean near +0.12 (rw) and +0.06 (piecewise) means the hurdle estimator leans and D3 is right or
lenient. A mean near zero, as in every negative-binomial plain null, means the conditional offset is in the retained
histories and D3 over-corrects.

**A cheaper supplementary run**, also with the present command line, tests the one specific generator mechanism in
section 1.6. Rebuild the sources from the random-walk fit, which does not shrink the common curve, and repeat the
existing refit list on the new files:

```
python3 code/joint_model/pilot_posterior_null_source.py --taxon {lob|shp|kelp} --family hurdle --curve rw \
  --seed {301..304, the seeds in single_species_posterior_null_full.tsv} \
  --warmup 3000 --samples 3000 --draws 20 --uses <uses parquet> --out <snapshot>/out/full_rwsource \
  --name null_source_{taxon}_rwsrc_c{0..3}
```

then `single_species_null_refit_full.tsv` unchanged except for the `--null-source` path. If the arm means fall
toward zero, the offset depended on the source's curve prior and is a generator property. If they stay at +0.06 and
+0.12, this run alone does not decide it.

**The most direct measurement needs a few lines of code, not a new option.** In `pilot_posterior_null_source.py`,
also request `count_expected` under `counterfactual_zero=True` and pass it through `level_bridge.levels()`; for
before–after histories, save per draw the after-year protected/reference log level minus the before-year one, and
save each draw's `E10_total` and `mu_pretrend`. Twelve one-chain source fits, no refits. A zeroed after-minus-before
contrast near +0.12 is generator leakage; near zero rules it out.
