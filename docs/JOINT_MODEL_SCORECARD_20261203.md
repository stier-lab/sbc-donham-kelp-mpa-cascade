# Joint model: gate scorecard and claims map (draft, 3 Dec 2026)

Status: **draft**. R26 (purple urchin mass, seed 2) has returned and converges (4 Dec). R28 red urchin is back (5 Dec; final); R28 sheephead is back (6 Dec; final): M1 now passes 3/3 and the effects did not move. Still out: R31 (urchin simulations, about 11 to 12 Dec; red source check fails for LTER, see below), R33 (sheephead mass with the pre-trend term). Lobster mass and biomass now come from R29; see the lobster update. This is a review only; nothing is adopted into the paper. The frozen pipeline (`code/R/`), the paper and its figures are unchanged.

Sources: `outputs/joint_model_20261109/REPORT_fixes_20261117.md` (pulled 3 Dec 05:20 PST) and `docs/FIXES_PLAN_20261117.md` (rules, every retry, all corrections). The rules are as declared before each fit. A gate that failed stays failed and narrows the claim. Results are reported for both curve priors: random walk (rw) and piecewise (pw).

Effects are log ratios, protected relative to reference, about 10 years after protection (E10). **Intervals in the tables below are 90% intervals (5th–95th percentiles), the level declared in the validation plans and used by every gate.** An earlier version of this draft and my chat summaries called them 95% intervals; that was wrong (corrected 4 Dec). 95% intervals are given in the next section. "Total" is density × mass; for kelp it is plants.

## 90% versus 95% intervals (added 4 Dec)

The gates use 90% intervals, as declared. The paper will likely report 95% intervals. Which level to report is your call. It should be made on convention, not on these results. At 95%, the effects split as below ("Pdir" is the posterior probability that the effect has the sign of its mean).

| Effect | rw: mean, 90%, 95% (Pdir) | pw: mean, 90%, 95% (Pdir) |
|---|---|---|
| Lobster density | +0.88 [+0.36, +1.43] [+0.25, +1.55] (0.997) | +0.82 [+0.25, +1.35] [+0.16, +1.50] (0.995) |
| Sheephead density | +0.30 [+0.01, +0.58] [−0.03, +0.67] (0.964) | +0.21 [−0.05, +0.47] [−0.06, +0.56] (0.913) |
| Kelp plant density | +0.55 [+0.09, +1.01] [−0.01, +1.10] (0.974) | +0.39 [−0.06, +0.85] [−0.13, +0.95] (0.925) |
| Purple urchin density | −1.09 [−1.65, −0.52] [−1.76, −0.39] (0.998) | −0.86 [−1.47, −0.25] [−1.57, −0.11] (0.987) |
| Red urchin density | −0.59 [−1.04, −0.17] [−1.10, −0.05] (0.985) | −0.34 [−0.75, +0.09] [−0.86, +0.15] (0.906) |
| Canopy amount when present | +0.69 [+0.36, +1.05] [+0.28, +1.11] | +0.59 [+0.21, +0.98] [+0.11, +1.04] |
| Canopy presence | +1.05 [+0.02, +2.10] [−0.16, +2.39] | +0.55 [−0.25, +1.57] [−0.33, +1.93] |
| Lobster mass | +0.31 [+0.12, +0.50] [+0.08, +0.55] (0.995) | +0.26 [−0.00, +0.46] [−0.01, +0.53] (0.969) |
| Lobster biomass | +1.42 [+0.93, +1.93] [+0.84, +2.03] (1.000) | +1.35 [+0.83, +1.85] [+0.73, +1.96] (1.000) |
| Sheephead mass | +0.10 [−0.08, +0.28] [−0.12, +0.33] (0.812) | +0.05 [−0.07, +0.20] [−0.09, +0.26] (0.721) |
| Sheephead biomass | +0.24 [−0.05, +0.54] [−0.11, +0.60] (0.915) | +0.15 [−0.08, +0.39] [−0.11, +0.47] (0.856) |
| Kelp plant mass | +0.09 [−0.13, +0.29] [−0.16, +0.34] (0.758) | +0.03 [−0.17, +0.21] [−0.20, +0.26] (0.608) |
| Kelp plant biomass | +0.64 [+0.14, +1.14] [+0.03, +1.23] (0.979) | +0.42 [−0.09, +0.91] [−0.16, +1.03] (0.922) |
| Purple urchin mass | +0.27 [+0.07, +0.50] [+0.01, +0.53] (0.978) | +0.15 [−0.04, +0.37] [−0.05, +0.45] (0.881) |
| Purple urchin biomass | −0.80 [−1.42, −0.21] [−1.51, −0.06] (0.984) | −0.70 [−1.32, −0.06] [−1.44, +0.08] (0.963) |
| Red urchin mass | +0.45 [+0.22, +0.69] [+0.17, +0.74] (0.999) | +0.33 [−0.00, +0.59] [−0.01, +0.68] (0.966) |
| Red urchin biomass | −0.14 [−0.65, +0.34] [−0.72, +0.47] (0.679) | −0.01 [−0.52, +0.52] [−0.63, +0.61] (0.510) |

Sources: density from the main ppc fits (fd_ppc lobster/sheephead/kelp rw; fg_ppc kelp pw; fy_ppc purple; fb_ppc red), mass/biomass from seed-1 main fits (fm, fq, fr), canopy from fclong. The purple rw depth-13 and R26 seed-2 fits agree to within 0.01.

**What changes at 95%:** kelp plant density no longer excludes zero under either prior. Purple urchin biomass, red urchin density and kelp plant biomass exclude zero under the random walk only. Purple urchin mass is borderline (+0.01). Sheephead density and canopy presence cross zero under both priors. These two already failed their checks. Unchanged at 95% under both priors: lobster density and biomass, purple urchin density, canopy amount.

## Lobster update, 4 Dec: R29 (mass with pre-trend) and R30 (legal-size share)

**R29 replaces the F5 lobster mass and biomass rows below.** The F5 lobster mass fits lacked the pre-trend term that the cleared lobster count model has; R29 adds it and changes nothing else (declared 4 Dec 10:05, before fitting).

| | rw: mean, 90%, 95% | pw: mean, 90%, 95% |
|---|---|---|
| Density (in the mass fit) | +0.88 [+0.34, +1.42] [+0.25, +1.54] | +0.82 [+0.24, +1.34] [+0.16, +1.49] |
| Mass per animal | +0.31 [+0.10, +0.49] [+0.08, +0.55] | +0.26 [−0.00, +0.46] [−0.01, +0.53] |
| Biomass | **+1.19 [+0.63, +1.78] [+0.52, +1.89]** (3.3×) | **+1.08 [+0.48, +1.68] [+0.37, +1.81]** (2.9×) |
| Biomass, placebo-adjusted (option B) | +1.07 (placebo mean +0.12, SD 0.24) | +0.96 (same rw placebos) |

R29 gates: **M6 space placebo PASS** (biomass placebo mean +0.12, 5 of 10 positive, 0 of 10 exclude zero; mass −0.05). M8 PASS (0.92, 0.91). M9 PASS (largest biomass shift +0.20). M2 PASS (0.013). Label shuffles PASS under both priors (0 of 20 as large, mass and biomass). **M7 still FAILS** on the same two statistics (LTER upper tail; before–after size contrast, which rests on 112 animals). **M1 strict FAILS on the zero-divergence clause only**: rw seeds have 2 and 1 divergent transitions in 12,000 draws (R-hat 1.004–1.005, n_eff 800–934; pw has 0). The density effect now equals the count-gate estimate (+0.88), as expected. Biomass fell from +1.42 to +1.19, as written down before fitting.

**Size wording (option C), corrected 7 Dec:** no MPA has enough before-period size data, so the mass layer treats every MPA as post-only (`data_mass.py` sets `mpa_ba` from size data). Each MPA's size gap between protected and reference sites at protection is then absorbed by its free level term (lambda), and mass E10 measures how much that gap **grew** over the first 10 years after protection, extrapolated back to designation through the response curve. It is not the post-protection size difference itself, as this line said before. The same holds for biomass E10 of lobster and sheephead (density E10 + mass E10). No before–after size change is claimed. This also explains part of the sheephead biomass gap with the frozen pipeline, whose control–impact histories count the post-protection difference itself.

**R30, share of measured lobsters at or above legal size** (82.55 mm; supporting response; `REPORT_legal_share.md`). After protection the raw share is 37% protected vs 14% reference. Model E10 (log odds ratio): rw +1.19, 90% [+0.69, +1.73], 95% [+0.59, +1.85], odds ratio 3.3 (share 0.15 → 0.37); pw +1.02, 90% [+0.42, +1.61], 95% [+0.29, +1.73], odds ratio 2.8. Gates: L2 seeds PASS; L3 calibration PASS (18/20 and 19/20 cover; 1/20 false positives); L5 shuffles PASS both priors (0 of 20 as large); L6 placebo PASS (mean −0.42, none excludes zero); L7 predictive check PASS both priors; L9 leave-one-out range +1.09 to +1.24. **L1 strict FAILS on the zero-divergence clause** (1 divergent transition in 8,000 in each rw fit; R-hat ≤ 1.004, n_eff ≥ 1,226; pw 0).

## Sheephead update, 6 Dec: R28 (longer chains) and R32 (legal-size share)

- **R28.** The sheephead mass fits now meet the strict numerical rule in all three runs. Mass +0.10, 95% about [-0.12, +0.33] (rw); biomass +0.25, 90% [-0.05, +0.54]. Nothing moved by more than 0.01. Sheephead size and biomass still do not differ clearly in this model, and it still lacks the pre-trend term that the count model has (R33, running).
- **R32, share of measured sheephead at or above legal size (30.48 cm).** Protected reefs have a larger share of legal-size fish 10 years after protection: log odds ratio +0.63, 95% [+0.09, +1.16] under the random walk (share 0.29 at the reference baseline, 0.44 protected); +0.56, 95% [+0.01, +1.09] piecewise. It passes calibration (L3: covers truth 18/20; excludes zero in 2/20 null data sets), the label shuffle (L5: 0 of 19 and 0 of 20 as large), the reference-only placebo (L6: mean +0.10) and the predictive check (L7). Leave-one-MPA-out range +0.49 to +0.81.
- **L1 stays FAILED (R32b, 6 Dec; last attempt).** Seeds 1, 3 and 4 are strict-clean and agree within 0.01 (+0.63, +0.62, +0.62). Seed 2 has a chain that runs away in the dispersion parameter, and rerunning it reproduced the failure exactly. By the declared rule one bad run in four fails the gate. The effect is reported from seed 1 with that caveat. Under the piecewise prior the 95% interval only just excludes zero.
- **Reading.** Sheephead numbers show no protection effect. The size signal is there in the legal-size share, where the mean-mass model saw none. This matches the raw data (41.9% vs 26.7% legal after protection) and the published emphasis on size.

## Sheephead R33, 8 Dec (main fits and part of the gates)

R33 adds the pre-trend term to the sheephead mass fits, matching the cleared count model (as R29 did for lobster). Main fits are back: strict convergence in all three (rw s1 1.008/765/0, rw s2 1.006/871/0, pw s1 1.004/864/0); seeds agree (0.004).

| | rw: mean, 90%, 95% | pw: mean, 90%, 95% |
|---|---|---|
| Density (in the mass fit) | +0.30 [+0.01, +0.58] [-0.03, +0.67] | +0.21 [-0.04, +0.48] [-0.06, +0.57] |
| Mass | +0.10 [-0.08, +0.28] [-0.12, +0.33] | +0.05 [-0.07, +0.20] [-0.09, +0.26] |
| Biomass | +0.40 [+0.06, +0.75] [+0.00, +0.82] (seed 2: [-0.00, +0.82]) | +0.27 [-0.03, +0.55] [-0.05, +0.66] |

- Biomass rises from +0.24 (R28) to +0.40 (rw) because density in the mass fit now carries the pre-trend and matches the count model (+0.30); mass is unchanged.
- **Space placebo (reference stations relabelled as protected, 10 seeds): biomass mean +0.37; 6 of 10 are at least as large as the observed +0.40.** M6 passes by its declared rule (1 of 10 intervals excludes zero), but the effect is no larger than what reference-only data produce, so the R8 reading is unchanged: sheephead biomass is not supported. The 95% interval also touches zero under rw and crosses it under pw.
- M7 contrasts pass (9 of 11 shape statistics outside, as before); M8 0.89/0.92; M9 incomplete (8 of 17 leave-one-out fits; largest biomass shift -0.11). Label shuffles not back yet.
- Claim 15 stays **not supported**. The legal-size share (15b) is unaffected.

## R34 per-MPA refits and R35 Harris Point omission, 8 Dec (partial; `REPORT_r34_r35.md`)

- **R34 check 2: 20 of 22 refits back (9 Dec 14:00), all PASS** (difference 0.00 on every pooled E10; per-MPA worst R-hat ≤ 1.011). Still running: sheephead mass rw and pw (the R33-length fits).
- **R35, Harris Point SMR left out (10 of 22 back, count fits; report only).** Every effect moves away from zero; none moves toward it:

| Response | rw: with → without Harris Point | pw: with → without |
|---|---|---|
| Lobster density | +0.88 → +1.02 | +0.82 → +0.96 |
| Sheephead density | +0.30 → +0.32 | +0.21 → +0.22 |
| Purple urchin density | −1.09 → −1.14 | −0.86 → −1.01 |
| Red urchin density | −0.59 → −0.74 | −0.34 → −0.48 |
| Kelp plant density | +0.55 → +0.68 (**95% interval now excludes zero**) | +0.39 → +0.51 (spans zero) |

  Mass and canopy fits without Harris Point (16 of 22 back, 9 Dec): lobster biomass pw +1.08 → +1.21, kelp biomass rw +0.64 → +0.81, kelp mass unchanged (+0.09 → +0.13, spans zero), canopy amount rw +0.69 → +0.75, pw +0.59 → +0.65. Canopy presence rw +1.05 → +1.35, whose 95% interval now excludes zero; presence stays not supported because its shuffle-bias check (C4) fails.

  Purple urchin mass fit without Harris Point (rw, 9 Dec): biomass −0.80 → −0.79 (essentially unchanged; the one shift toward zero so far, by 0.01), density −1.07 → −1.13, mass +0.27 → +0.33.

  So no claim depends on Harris Point in the direction of being weakened by it; with it in, the pooled effects are smaller. By the declared rule this is reported, not adopted: Harris Point stays in the main analysis as a stated limitation, and kelp density keeps its main-analysis wording.

## R31 urchin simulations, 7 Dec (partial)

- **Red urchin simulator fails its own source check for LTER**: simulated LTER station-years are empty 18% of the time against 38% in the data. KFM and PISCO pass. By the rule declared before any fit, the red calibration will be reported as "generator unlike the data".
- **Purple urchin** (20 of 20 standard sets, 8 Dec evening): **KFM FAILS** the source check (positive median 75.2 vs 397 observed, ratio 0.19, rule ≥ 0.33); LTER and PISCO pass. Both urchin simulators are therefore labelled "generator unlike the data" (red for LTER, purple for KFM), as declared. Pooled M3/M4 wait for the remaining R31 fits.
- **Convergence is poor**: 7 of 20 red standard sets reach R-hat <= 1.05. Every returned simulation still counts toward M3/M4, as declared.

## Which model each line uses

| Layer | Lobster | Sheephead | Kelp plants | Purple urchin | Red urchin | Canopy |
|---|---|---|---|---|---|---|
| Counts | F5 hurdle_cell | F5 hurdle_cell, no Webster's Arch | F5 hurdle_occ; pw numerics from R16 (depth 13) | R22 pooled dispersion slopes, station-year totals; rw at depth 13; D2 with R25, pw D7 with R27 | R14b plain hurdle, station-year totals | F5 two-part canopy, long chains for C2/C6 |
| Mass | F5 skewnorm_ind + cluster trend | F5 (R28 pending for M1) | F5 | R23 (R22 counts + pre-trend; seed 2 from R26) | R23 (R14b counts + pre-trend; R28 pending for M1) | — |

## Counts (D gates)

| Taxon | Curve | Numerics | D1 | D7a shuffle | D7b ref placebo | D2 known-zero | D3 bias | D9 | E10 |
|---|---|---|---|---|---|---|---|---|---|
| Lobster | rw | PASS | PASS | PASS | PASS | PASS | ROBUST | bounded | +0.89 [+0.36, +1.43] |
| Lobster | pw | PASS | PASS | PASS | PASS | PASS | ROBUST | bounded | +0.82 [+0.25, +1.35] |
| Sheephead | rw | PASS | PASS | PASS | **FLAGGED** (placebos +0.32 vs +0.30) | PASS | **NOT ROBUST** | clear | +0.30 [+0.01, +0.58] |
| Sheephead | pw | PASS | PASS | PASS | **FLAGGED** (+0.17 vs +0.21) | PASS | **NOT ROBUST** | clear | +0.21 [−0.05, +0.47] |
| Kelp plants | rw | PASS | PASS | PASS | PASS | PASS | ROBUST | bounded | +0.55 [+0.09, +1.01] |
| Kelp plants | pw | PASS (R16) | PASS | PASS | PASS | PASS | **NOT ROBUST** | bounded | +0.39 [−0.06, +0.85] |
| Purple urchin | rw | PASS (depth 13) | PASS | PASS | PASS | PASS (19 usable) | ROBUST | bounded | −1.09 [−1.66, −0.53] |
| Purple urchin | pw | PASS | PASS | PASS (18 usable) | PASS (10 usable) | PASS | ROBUST | bounded | −0.86 [−1.47, −0.25] |
| Red urchin | rw | PASS | PASS | PASS | PASS | PASS | ROBUST | bounded | −0.59 [−1.04, −0.17] |
| Red urchin | pw | PASS | PASS | PASS | PASS | PASS | **NOT ROBUST** | bounded | −0.35 [−0.75, +0.09] |

"NOT ROBUST" means the interval adjusted for known-zero bias crosses zero. D9 "bounded" means a few count summaries (mostly the singleton share and positive medians in one program) are missed under both curves; they are listed in the report.

## Mass and biomass (M gates)

Pooled gates, shared by all taxa:
- **M3 simulation coverage** (F5, 100 per arm): standard, null and trend arms all PASS.
- **M4 robustness arms:** bimodal and coupled PASS. Visit-noise biomass coverage **FAILS** (0.83 against a rule of 0.84); visit-noise mass passes.
- **M2 seeds agree:** PASS.
- **M7 pooled predictive check** (F5): **FAIL** (21 of 49 statistics outside; 1 contrast outside, lobster's).
- **M1 strict convergence** (R-hat < 1.01, n_eff > 400) is read per fit in the table below.
- Caveat: the M3/M4 simulations ran on the F5 urchin count models, not on the cleared R22/R14b urchin count models.

| Taxon | M1 strict | M5 time placebo | M6 space placebo | M7 contrasts | M8 | M9 | R8 effect vs placebos | Mass E10 (rw; pw) | Biomass E10 (rw; pw) |
|---|---|---|---|---|---|---|---|---|---|
| Lobster | PASS 3/3 | not applicable (no KFM sizes before 2003) | **FAIL**; R17 shuffles PASS | **FAIL** (2 of 8; pre-protection sizes come from 112 animals) | PASS | PASS | biomass +1.42 vs placebo mean +0.24, 0/10 as large | +0.31 [+0.12, +0.50]; +0.26 [−0.00, +0.46] | +1.42 [+0.93, +1.93]; +1.35 [+0.83, +1.85] |
| Sheephead | **PASS 3/3** (R28, 6 Dec: 1.005/809/0, 1.005/828/0, 1.009/869/0; was 0/3) | not applicable (no KFM sizes before 2003) | PASS | PASS (9 of 11 shape statistics outside) | PASS | PASS | biomass +0.24 vs placebos +0.34; 7/10 as large | +0.10 [−0.08, +0.28]; +0.05 [−0.07, +0.20] | +0.24 [−0.05, +0.54]; +0.15 [−0.08, +0.39] |
| Kelp plants | PASS 3/3 | PASS | PASS | PASS | PASS | PASS | biomass +0.64 vs −0.17, 0/10 as large | +0.09 [−0.13, +0.29]; +0.03 [−0.17, +0.21] | +0.64 [+0.14, +1.14]; +0.42 [−0.09, +0.91] |
| Purple urchin (R23) | PASS 3/3 (seed 2 via R26: 1.009/663/0) | PASS both curves | PASS | PASS (1 of 11) | PASS | PASS | — | +0.27 [+0.07, +0.50]; +0.15 [−0.04, +0.37] | −0.80 [−1.42, −0.21]; −0.70 [−1.32, −0.06] |
| Red urchin (R23) | **FAIL** after R28 (final): 1/3 strict (pw 1.005/480; rw 1.013/304 and 1.006/384); all R-hat ≤ 1.013, 0 divergences; seeds agree to 0.001 | PASS both curves | PASS | PASS (7 of 11 shape statistics outside) | PASS | PASS | — | +0.45 [+0.22, +0.69]; +0.33 [−0.00, +0.59] | −0.14 [−0.65, +0.34]; −0.01 [−0.52, +0.52] |

## Canopy (C gates; F5, C2/C6 from the long chains)

| Part | C2 | C3 calibration | C4 shuffles: bias / calibration | C5 | C6 | C7 | E10 (rw; pw) |
|---|---|---|---|---|---|---|---|
| Amount when present | PASS | PASS | rw PASS / PASS; pw PASS / **FAIL** (100% cover zero) | PASS | PASS | PASS | +0.69 [+0.36, +1.05]; +0.59 [+0.21, +0.98] |
| Presence | PASS | PASS | **FAIL** both curves (shuffle mean +0.19, +0.16); randomization p 0.10, 0.16 | PASS | PASS | PASS | +1.05 [+0.03, +2.10]; +0.55 [−0.25, +1.57] |

C9, the predictive check on canopy amount, is reported only: 24 of 82 summaries fall outside.

## Claims map

Each line gives what the gates allow us to say, under both curve priors. "Both" means the claim holds whichever prior is used. "rw only" means the claim depends on the prior, so the paper must say so.

| # | Claim | Status | Basis |
|---|---|---|---|
| 1 | Lobster density is higher inside MPAs | **Supported, both** | All D gates pass; D3 robust; intervals exclude zero under both priors |
| 2 | Lobster biomass is higher (post-protection difference) | **Supported, both (90% and 95%), with caveats** | R29: +1.19 rw, +1.08 pw; M6 now passes; shuffles pass. Caveats: M7 contrast fails on thin before-period sizes; rw fits have 1–2 divergent transitions. R30 legal-size share agrees (odds ratio about 3) |
| 3 | Lobsters are larger (post-protection difference) | **Mass per animal: rw only. Legal-size share: both priors (R30)** | rw +0.31 excludes zero; pw lower bound is −0.00. Shuffles pass; M7 contrast fails |
| 4 | Purple urchin density is lower | **Supported, both** | All D gates pass after R22/R25/R27; D3 robust |
| 5 | Purple urchin biomass is lower | **Supported, both at 90%; rw only at 95%** | M1 passes after R26; M5–M9 pass; pw 95% interval reaches +0.08 |
| 6 | Purple urchins are larger | **rw only** | pw interval crosses zero |
| 7 | Red urchin density is lower | **rw only (90% and 95%)** | pw interval crosses zero and pw D3 is not robust |
| 8 | Red urchin biomass changes | **Not supported** | Intervals straddle zero under both priors |
| 9 | Red urchins are larger | **rw only**; rw fits miss strict convergence on n_eff (304, 384 vs 400) | pw lower bound −0.00 |
| 10 | Kelp plant density is higher | **rw only at 90%; neither prior at 95%** | pw interval crosses zero; pw D3 not robust |
| 11 | Kelp plant biomass is higher | **rw only (90% and 95%)** | pw interval crosses zero; R8 strongly favours a real effect under rw |
| 12 | Kelp plant size changes | **Not supported** | Intervals straddle zero |
| 13 | Canopy amount when present is higher | **Supported, both** | All gates pass except pw shuffle calibration (intervals too wide, the conservative direction) |
| 14 | Canopy presence is higher | **Not supported** | Shuffle bias fails under both priors |
| 15 | Sheephead density or biomass differs | **Not supported** | D7b flagged and D3 not robust; biomass no larger than placebos; M1 now passes (R28) |
| 15b | A larger share of sheephead are legal size inside MPAs | **Supported under both priors, with a convergence caveat** (L1 failed: one seed in four) | R32: +0.63 [+0.09, +1.16] rw, +0.56 [+0.01, +1.09] pw (95%); L3, L5, L6, L7 pass; L1/L2 fail on one runaway chain in seed 2 |
| 16 | Trophic cascade (lobster up → urchins down → kelp up) | **Consistent under rw; partial under pw** | Under pw only lobster up, purple down and canopy amount up hold. Red urchin and kelp plants drop out. No sheephead contribution. These are separate per-taxon effects; the model does not estimate the causal pathway |

## Decisions, 5 Dec (Adrian)
- **Report 95% intervals.** The claims map is read at 95%; gates keep their declared 90% rules.
- **Reference sites: follow Scott Gabara's advice.** Webster's Arch and Rodes Reef are excluded as references for every response; the joint model already excludes them. The San Miguel comparison (Hare Rock against Wyckoff Ledge and Miracle Mile) stays in, as a stated limitation.
- **Urchin M3/M4 on the cleared count models (R31)** is running.

## Open items
1. **R26 returned 4 Dec: PASS** (purple R23 M1 now 3/3; M2 0.002). **R28** (sheephead and red mass, longer chains; submitted 3 Dec 05:45). Each is the last retry for its gate. If a gate still fails, it stays failed.
2. **Not run:** urchin M3/M4 simulations on the cleared count models. This needs a new, validated urchin hurdle count simulator (the existing hurdle simulator is kelp-only) plus about 240 fits. The current M3/M4 passes rest on F5's negative-binomial urchin count models.
3. **Standing failures that narrow the claims:** M4 visit-noise biomass (one simulation short of the rule); M7 pooled; lobster M6/M7; sheephead D7b/D3; canopy presence C4.
4. **Before any paper use:** Adrian reviews this map. Then rerun the pathway and resilience modules, regenerate the paper figures and tables, and run the concordance gate (module 24). This follows the CLAUDE.md holds.
