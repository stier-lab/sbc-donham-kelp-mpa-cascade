# Single-species model review

*Last updated: 2026-11-17. Sections dated earlier describe batches that were running at the time; the block
immediately below supersedes their status statements, and where it withdraws an earlier interpretation it says so.*

*Route to a decision: `SINGLE_SPECIES_COMPLETION_PLAN_20261116.md` (adopted 16 November; rules D1–D9).
Current numbers: `outputs/joint_model_20261109/REPORT_single_species_decision.md` and
`REPORT_single_species_robustness.md`, both regenerated from results on disk.*

## 17 November: four audits, the checks they asked for, and the end states

Four independent audits of the 16 November results (`outputs/joint_model_20261109/audit_20261116/`) attacked the
inference, the causal reading, the source of the known-zero lean and the count model. Each load-bearing finding was
re-run before it was accepted, and `audit_20261116/RESPONSE.md` lists what was done about every one. No choice was
found to have been made toward a larger effect: the lobster estimate fell at every modelling step.

**What was withdrawn.** Five statements in this record or the plan were wrong: that known-zero coverage showed the
intervals to be honest; that the known-zero lean was 5–10% of the lobster effect (it is 20% and 10% of the hurdle
effect); that 24 source chains agreed (there are 12); that sheephead was cleared; and that plants-only kelp passing
count prediction showed the pooled misfit to be a mixed measurement definition.

**What was run.** At the current specification (simple hurdle; pretrend for lobster and sheephead; plants-only kelp):
plants-only kelp known-zero source, 40 refits, held-out pairs and bridges; flat-baseline lobster and sheephead;
kelp with the pretrend term; 60 reference-only placebos and 120 label shuffles; lobster evidence split, 26
leave-one-reserve-out fits, fits without the LTER stations and ten trend-structure fits; 12 fits with 400 predictive
replicates and an extended set of count summaries; 32 repeats of the known-zero source fits with the signal they
retained measured directly; a lobster known-effect arm (4 sources, 40 refits); and six fits of a sensitivity family
with a visit effect on the chance of an empty unit. Rules for reading the nulls, the known-effect arm and the
sensitivity family (D7, D8, D9) were written before those fits returned.

**End states.** Model checks and the ten-year effect are judged separately.

| Response | Model checks | Ten-year effect, log units [90%] | What the effect survives |
|---|---|---|---|
| Spiny lobster | **Bounded.** The nine gate summaries pass, but under both curves the hurdle misses how empty units cluster within KFM visits and the share of counts equal to one at KFM and PISCO. | +0.68 [+0.18, +1.19] random walk; +0.63 [+0.10, +1.12] piecewise | **Supported, fragile.** Above all 20 label shuffles under each curve; lower bound +0.04 after the worst-case known-zero offset; unchanged without the four LTER stations (+0.63, +0.62). The point estimate is positive in all 44 alternative fits (+0.36 to +0.84). Fragile because: the reference-only placebo averages +0.20 and +0.16, positive in all ten seeds, with one piecewise placebo fit (+0.64) larger than the observed effect, and as the offset takes the lower bound to −0.02 and −0.06; before–after reserves alone give +0.45 [−0.41, +1.28] and +0.41 [−0.18, +1.11] and post-only reserves alone +0.68 [−0.08, +1.47] and +0.63 [−0.08, +1.35]; and the 90% interval includes zero in 13 of the 44 alternative fits (3 random walk, 10 piecewise, six of them leave-one-reserve-out fits). |
| California sheephead | **Bounded.** One gate summary and two extended summaries are missed under both curves, all at PISCO. | +0.29 [−0.01, +0.61]; +0.18 [−0.06, +0.47] | **Not supported.** The interval includes zero before any offset. The reference-only placebo returns about the same value as the observed surveys (+0.29 and +0.16, positive in 19 of 20 fits), and under the piecewise curve 2 of 20 label shuffles are at least as large as the observed effect (1 of 20 under the random walk). |
| Giant kelp (plants) | **Bounded.** 0 of 6 gate summaries missed, but six extended summaries are missed under both curves, by up to 6 predictive SD. | +0.45 [−0.10, +1.01]; +0.30 [−0.19, +0.83] | **Not supported.** The interval includes zero; with a pretrend term +0.33 and +0.17. The effect is above every label shuffle under both curves, and the reference-only placebo leans the other way (−0.29 and −0.06), so the two design nulls do not flag it; it fails only the known-zero bound. |

The lobster result supports one sentence: at 13 southern California reserves, lobster density at protected stations
rose relative to the regional trend over the decade after designation, by about a factor of two in the model;
because only 58 lobsters were counted at protected stations before designation, 40 of them at one station that was
already increasing, the data cannot separate protection from a pre-existing or habitat-specific trend there. With a
flat baseline the same fits give +1.02 and +0.99.

**The known-zero lean.** Repeating the source fits with the same seeds reproduced the refitted count files exactly, so
the signal each simulated dataset kept could be measured. Kelp sources kept +0.15 to +0.17 of curve-shaped signal and
refits recover a fraction of it; at zero retained signal a kelp refit returns +0.01 to +0.04. The kelp lean is
therefore in the simulated data. Lobster and sheephead sources kept +0.05 and +0.01, yet their refits return +0.05
(piecewise) and +0.10 to +0.11 (random walk) at zero retained signal. That part is unexplained, is treated as an
estimator property, and is subtracted in full as a worst-case bound.

**Completed 17 November, 06:30** (the campus VPN was down from 01:45 to 06:27; jobs ran through it). Every planned
fit returned: 60 reference-only placebos, 120 label shuffles, 30 lobster subset and leave-one-reserve-out fits, 10
trend-structure fits, 40 known-effect refits, 6 visit-effect fits and three depth-13 reruns.

- **Lobster ranges (D7c).** Leave one reserve out: +0.54 to +0.83 (random walk), +0.52 to +0.79 (piecewise), lowest
  without South Point, highest without Matlahuayl. Five trend structures: +0.45 to +0.84 and +0.36 to +0.77; the
  interval includes zero with a single region under both curves and with one shared trend under the piecewise curve.
- **Known-effect arm (D8).** With the fitted lobster effect left in the simulated data (mean +0.53), refits return
  +0.51 and +0.47: a lean of −0.01 (SE 0.04) and −0.06 (0.04) where the known-zero lean is +0.14 and +0.07, and the
  known effect is inside the 90% interval in 20 of 20 and 19 of 20 refits. The known-zero offset does not carry over
  to a real effect of this size. D8 keeps the larger lean, so the lobster bound of +0.04 stands and is conservative.
- **Visit-effect sensitivity (D9).** Letting the chance of an empty unit vary by visit moves no ten-year effect by
  more than 0.07 and changes no answer about zero. The count misfit is not material to these estimates; it is
  reduced but not removed, so all three responses stay bounded.
- **Kelp shuffle reruns (returned 08:16).** The five kelp label shuffles that hit the depth-12 tree-depth ceiling
  were rerun at depth 13 and all pass the sampler check (R-hat at most 1.005, no divergences, at most 0.4% of one
  chain's draws at the ceiling). Their estimates (−0.32 to +0.15) are below the observed kelp effect. Kelp now has 20
  of 20 usable shuffles under each curve, none at least as large as the observed effect (one-sided share 0.048), and
  its end state is unchanged.

The decision report now opens with the plan's Phase 5 claim audit: one row per Table 2 claim for these taxa, and the
three options. The evidence supports (a) paper unchanged or a narrow (b).

# Single-species model review

*Last updated: 2026-11-17. Sections dated earlier describe batches that were running at the time; the block
immediately below supersedes their status statements, and where it withdraws an earlier interpretation it says so.*

*Route to a decision: `SINGLE_SPECIES_COMPLETION_PLAN_20261116.md` (adopted 16 November; rules D1–D9).
Current numbers: `outputs/joint_model_20261109/REPORT_single_species_decision.md` and
`REPORT_single_species_robustness.md`, both regenerated from results on disk.*

## 17 November: four audits, the checks they asked for, and the end states

Four independent audits of the 16 November results (`outputs/joint_model_20261109/audit_20261116/`) attacked the
inference, the causal reading, the source of the known-zero lean and the count model. Each load-bearing finding was
re-run before it was accepted, and `audit_20261116/RESPONSE.md` lists what was done about every one. No choice was
found to have been made toward a larger effect: the lobster estimate fell at every modelling step.

**What was withdrawn.** Five statements in this record or the plan were wrong: that known-zero coverage showed the
intervals to be honest; that the known-zero lean was 5–10% of the lobster effect (it is 20% and 10% of the hurdle
effect); that 24 source chains agreed (there are 12); that sheephead was cleared; and that plants-only kelp passing
count prediction showed the pooled misfit to be a mixed measurement definition.

**What was run.** At the current specification (simple hurdle; pretrend for lobster and sheephead; plants-only kelp):
plants-only kelp known-zero source, 40 refits, held-out pairs and bridges; flat-baseline lobster and sheephead;
kelp with the pretrend term; 60 reference-only placebos and 120 label shuffles; lobster evidence split, 26
leave-one-reserve-out fits, fits without the LTER stations and ten trend-structure fits; 12 fits with 400 predictive
replicates and an extended set of count summaries; 32 repeats of the known-zero source fits with the signal they
retained measured directly; a lobster known-effect arm (4 sources, 40 refits); and six fits of a sensitivity family
with a visit effect on the chance of an empty unit. Rules for reading the nulls, the known-effect arm and the
sensitivity family (D7, D8, D9) were written before those fits returned.

**End states.** Model checks and the ten-year effect are judged separately.

| Response | Model checks | Ten-year effect, log units [90%] | What the effect survives |
|---|---|---|---|
| Spiny lobster | **Bounded.** The nine gate summaries pass, but under both curves the hurdle misses how empty units cluster within KFM visits and the share of counts equal to one at KFM and PISCO. | +0.68 [+0.18, +1.19] random walk; +0.63 [+0.10, +1.12] piecewise | **Supported, fragile.** Above all 20 label shuffles under each curve; lower bound +0.04 after the worst-case known-zero offset; unchanged without the four LTER stations (+0.63, +0.62). The point estimate is positive in all 44 alternative fits (+0.36 to +0.84). Fragile because: the reference-only placebo averages +0.20 and +0.16, positive in all ten seeds, with one piecewise placebo fit (+0.64) larger than the observed effect, and as the offset takes the lower bound to −0.02 and −0.06; before–after reserves alone give +0.45 [−0.41, +1.28] and +0.41 [−0.18, +1.11] and post-only reserves alone +0.68 [−0.08, +1.47] and +0.63 [−0.08, +1.35]; and the 90% interval includes zero in 13 of the 44 alternative fits (3 random walk, 10 piecewise, six of them leave-one-reserve-out fits). |
| California sheephead | **Bounded.** One gate summary and two extended summaries are missed under both curves, all at PISCO. | +0.29 [−0.01, +0.61]; +0.18 [−0.06, +0.47] | **Not supported.** The interval includes zero before any offset. The reference-only placebo returns about the same value as the observed surveys (+0.29 and +0.16, positive in 19 of 20 fits), and under the piecewise curve 2 of 20 label shuffles are at least as large as the observed effect (1 of 20 under the random walk). |
| Giant kelp (plants) | **Bounded.** 0 of 6 gate summaries missed, but six extended summaries are missed under both curves, by up to 6 predictive SD. | +0.45 [−0.10, +1.01]; +0.30 [−0.19, +0.83] | **Not supported.** The interval includes zero; with a pretrend term +0.33 and +0.17. The effect is above every label shuffle under both curves, and the reference-only placebo leans the other way (−0.29 and −0.06), so the two design nulls do not flag it; it fails only the known-zero bound. |

The lobster result supports one sentence: at 13 southern California reserves, lobster density at protected stations
rose relative to the regional trend over the decade after designation, by about a factor of two in the model;
because only 58 lobsters were counted at protected stations before designation, 40 of them at one station that was
already increasing, the data cannot separate protection from a pre-existing or habitat-specific trend there. With a
flat baseline the same fits give +1.02 and +0.99.

**The known-zero lean.** Repeating the source fits with the same seeds reproduced the refitted count files exactly, so
the signal each simulated dataset kept could be measured. Kelp sources kept +0.15 to +0.17 of curve-shaped signal and
refits recover a fraction of it; at zero retained signal a kelp refit returns +0.01 to +0.04. The kelp lean is
therefore in the simulated data. Lobster and sheephead sources kept +0.05 and +0.01, yet their refits return +0.05
(piecewise) and +0.10 to +0.11 (random walk) at zero retained signal. That part is unexplained, is treated as an
estimator property, and is subtracted in full as a worst-case bound.

**Still returning from GRIT when this block was written** (the campus VPN dropped at 01:45 on 17 November; jobs
continued): sheephead and kelp label shuffles, lobster leave-one-reserve-out, the known-effect refits, the
visit-effect sensitivity fits and the trend-structure fits. The two generated reports show each as pending until its
results are pulled, and the sheephead and kelp rows above do not depend on them.

## 16 November, late: completion plan adopted; four tracks closed for this paper

Adrian adopted `SINGLE_SPECIES_COMPLETION_PLAN_20261116.md` as proposed. Its rules D1–D5 now decide the three density
responses, and its stop rules (D6) close the tracks below. Each is closed on what the data can support, not on any
estimate, and each stays in the frozen pipeline exactly as the paper already reports it.

| Track | End state | Why it stops | What would reopen it |
|---|---|---|---|
| Purple and red urchin density | Closed, unsupported, pending one request | The best candidate (count-dependent dispersion) still misses 8 of 12 upper-count checks. The delivered PISCO and VRG swath files give one expanded count per transect with no searched length, so a subsampled count cannot be told from a complete one; only 2 of 84 sites use both methods, none in the same site-year. | Per-segment raw counts and searched length. One request is drafted in the manuscript repository; it closes three weeks after it is sent if nothing arrives. |
| Biomass, all taxa | Closed for this paper | Gamma and lognormal size models miss the observed size summaries; the shifted-Gamma floor model failed convergence and held-out prediction; LTER records group means without individual spread. The 91-of-100 simulated calibration result does not repair observed prediction. | A size likelihood that passes paired prediction, held-out, convergence and calibrated-simulation checks. |
| Satellite canopy | Descriptive only | The polygon-detection model converged but missed reference-after absence and 20 of 28 positive-value checks under each prior. | Absence and positive values replicated on the 18-comparison roster. |
| Five-taxon links | Deferred beyond this paper | They need the urchin and biomass layers above; the current alternative-prior full fit has minimum effective sample size 205. | The layers above. |

The Bayesian check therefore covers density for lobster, sheephead and plant-count kelp only. Their gates and effects
are in `outputs/joint_model_20261109/REPORT_single_species_decision.md`, which is regenerated from results on disk.

## 16 November, evening: every batch returned and reported, including all 120 known-zero refits

All GRIT work for the day finished with no failed tasks. The three batches described further down as running have
completed: 40 lobster known-zero refits (`1244720`), 6 expected-count bridges (`1244646`) and 2 plants-only kelp
hurdle fits (`1244847`), followed by 40 sheephead known-zero refits (`1244824`). Eighty-nine finished result files
had stayed on the cluster because `hpc/pull.sh` read only the shared `mpa-joint` scratch tree while these batches ran
in their own dated snapshots; it now takes `SNAP=<snapshot>` and `<gate>[:<local dir>]`, and remote and local result
names were diffed by name rather than trusting a pull's exit status.

Results now on disk. **Plants-only kelp count prediction passes:** on the 11,660 KFM and PISCO plant-count units and
101 stations, with the six LTER stipe stations excluded by measurement definition, the hurdle family leaves 0 of 6
program summaries outside the 90% predictive range under both curves, against 4 of 6 for the negative binomial. This remains a count-prediction result only. **Corrected 2026-11-16 (audit_model_validity.md, 1.4):** this overstated the role of the measurement definition. On the same six KFM and PISCO checks the pooled-roster hurdle already left 0 of 6 outside under the piecewise curve and 1 of 6 under the random walk (KFM mixed visits, by 0.0026). Dropping the LTER stipe stations removed the LTER upper-tail miss rather than repairing it. The gain on the retained checks is real but modest: the KFM mixed-visit discrepancy moves from about −1.5 to −0.9 predictive SD. The improvement over the negative binomial comes from the hurdle family, and the plants-only roster stands on the measurement definition (D4), not on this comparison. **Expected-count protection contribution**, 6 of 6 fits
numerically usable: lobster +0.748 [+0.289, +1.220] rw and +0.736 [+0.182, +1.279] piecewise (19 histories);
sheephead +0.331 [+0.071, +0.635] and +0.230 [-0.019, +0.482] (24); kelp +0.783 [+0.229, +1.302] and
+0.763 [+0.235, +1.313] (19) — a model-implied conditional contrast, not independent causal evidence, and the
sheephead piecewise interval spans zero. **Conditional known-zero refits returned 80 of 120 planned:** lobster and
sheephead are 20/20 numerically usable per curve, recovering zero inside the 90% interval in 19/20, 20/20, 18/20 and
20/20 with mean signed effects +0.135, +0.066, +0.117 and +0.063; both random-walk arms recover zero less often than
their piecewise counterparts. The known-zero **source** generator now passes 9/9 summaries for all three taxa with
one or two marginally outside the replicated range, which supersedes the earlier program-level source failure
recorded below for the hurdle generator.

The kelp arm then completed as `1246936` (indices 80–119 of the immutable `single_species_null_refit_full.tsv`,
four chains, 160 cores, hpc-09 and hpc-13 excluded), so **all 120 planned known-zero refits have returned**. A first
attempt (`1246890`) had died in seconds on all 40 tasks: it was submitted from the shared `mpa-joint` directory,
whose staged `array.slurm` hardcoded its own base and therefore ran an old `run_multi.py` that rejects
`--sim-strict-null`. `sbatch` copies the script from the submit path, so the submit directory — not the exported base
— selects the code. Resubmitting from the snapshot worked unchanged, and the shared tree was restaged so all copies
of `array.slurm` now match the Mac.

**The complete 120-fit table.** Kelp adds 16/20 numerically usable random-walk fits recovering zero in 16/16, mean
signed effect +0.120 and mean interval width 0.750, and 19/20 usable piecewise fits recovering zero in 19/19, +0.063
and 0.589. Coverage is therefore 19/20, 20/20, 18/20, 20/20, 16/16 and 19/19 across the six taxon-by-curve arms, and
the random-walk arms again recover zero less often and more widely than their piecewise counterparts. The five
excluded kelp fits fail the preset numerical gate on tree depth alone — one chain at the depth-11 ceiling for 2.1 to
9.7 percent of transitions — with worst Rhat 1.0074 and zero divergences, and **all five contain zero in their 90%
interval**, so excluding them removes no non-covering fit and the coverage conclusion is the same either way. Those
five rows have been resubmitted unchanged except for `--depth 13` as `1247009`
(`jobs/single_species_null_refit_kelp_depth13.tsv`, results in `out/depth13` and
`validation/posterior_null_refits_depth13`). That is a numerical-geometry sensitivity, not a substitution: the
immutable depth-11 job list and its results are untouched, the preset gate stands, and because the five already cover
zero the rerun cannot select on the direction of a result. Nothing here changes the paper, the supplement, the frozen
pipeline or the integrated review.

## 16 November: single-species GRIT follow-up

The conditional source batch is GRIT `1244597`. Three array tasks assigned to hpc-09 had no start log after 16 minutes; those tasks alone were canceled and resubmitted as `1244670` on other nodes with the unchanged task rows (`single_species_posterior_null_rescue.tsv`). The external-source refit smoke similarly stalled on hpc-09 and was replaced by `1244666`, which completed on hpc-05. Its JSON confirms the 11,156 lobster physical units, source-file SHA256, hurdle family, zero simulated effect and exact source replicate index. Its one-chain, 100-sample estimate is a software check, not calibration. Refits for each taxon are released only after that taxon's four-chain source audit.

Lobster's four source chains have now passed the hash, unit-order, nonnegative-count and unchanged-unaffected-mean checks. Across 80 replicas, eight of nine program summaries contain the observed unaffected-survey value in their central 90% range. The exception is LTER's mixed-visit share: observed 10/28, versus at most 9/28 in the central range. This one-group boundary miss also has a lower replicated median (5/28), so it remains a source limitation. The preselected 40 lobster known-zero refits are running as a conditional stress test (GRIT `1244720`); this source check does not clear causal readiness. Four additional hpc-09 source tasks have not produced files after more than 40 minutes; duplicate attempts are running in a separate output directory as `1244768`, without overwriting originals.

A separate expected-count bridge was added to compare each fitted after-year history with its own model prediction after setting the protection term to zero while keeping the same physical units and site histories. The one-chain smoke (`1244637`) produced the expected 19 lobster histories. Six four-chain fits (`1244646`) are running for lobster, sheephead and diver kelp under both recovery curves. This is a model-implied conditional contrast, not independent causal evidence; all numerical and source checks remain required. The task lists and reporter are `single_species_effect_bridge_{smoke,full}.tsv` and `report_single_species_effect_bridge.py`.

The full 80-replica kelp conditional source check is now available. Seven of nine reference/pre-protection summaries cover the observed values; KFM mixed visits are too common in the generated counts (observed 0.175, replicated 90% range 0.193–0.250), and the LTER 99th-percentile count is too high (observed 474, replicated range 501–669). The LTER upper-tail miss is also present in the earlier pooled observed-data hurdle PPC. Because LTER records stipes and KFM/PISCO record plants, the next predeclared measurement trial repeats the existing KFM/PISCO-only roster with the simple hurdle likelihood under both curves and the same nine source checks, numerical settings and source-unit assertions. It tests a coherent plant-count response, not an outcome-based site selection. If the KFM/PISCO checks pass, compare matched held-out prediction and known-zero calibration before any use; if they fail, retain the current primary R analysis and report the mismatch.

All 12 conditional source chains have now returned and passed the file-hash, exact physical-unit order, count validity and unchanged-unaffected-mean assertions (`validation/posterior_null_source/REPORT_posterior_null_source.md`). Across 80 histories per taxon, lobster misses one of nine unaffected-survey checks (LTER mixed visits), sheephead one of nine (PISCO mixed visits, observed 0.0601 versus replicated 90% range 0.0612–0.0815), and kelp two of nine as above. The full source family therefore remains imperfect. The fixed 40 sheephead calibration fits were released as a conditional stress test (GRIT `1244824`, at most 80 fit cores); pooled-kelp calibration remains held. The KFM/PISCO-only kelp hurdle smoke (`1244811`) reproduced the same 11,660 physical units, 101 stations and six observed count summaries as the earlier plants-only roster. Two full four-chain fits under both recovery curves are running as `1244847`. Running allocation after these submissions was 273 cores, below the 300-core account ceiling with room for login and unrelated work. None of these jobs changes the frozen manuscript analysis.

### Conditional known-zero source

An independent check of the older kelp null simulator on reference and pre-protection units still showed large program-level zero and upper-tail mismatches (`REPORT_hurdle_null_source.md`), so that simulator remains rejected. A one-chain, eight-draw structural pilot instead used observed hurdle-fit posterior nuisance and site histories, set the modelled protection contribution to zero, and drew new counts on the exact retained survey units. Expected counts on reference and pre-protection units were unchanged to machine precision. Its unaffected-unit zero shares and 99th percentiles were close to the observed values in lobster, sheephead and kelp, with small LTER tail discrepancies in sheephead and kelp. The pilot is not inferential and does not by itself clear source realism.

The next source batch is fixed before fitting: four independent one-chain observed-data fits per taxon (lobster, sheephead, diver kelp), each with 3,000 warmup and 3,000 retained draws, will export 20 known-zero survey-count replicas. On each taxon, compare the 80 generated histories with observed reference/pre-protection zero shares, 99th-percentile counts and mixed-visit shares by program, and check all physical unit IDs and the zeroed protection term. Assess the source family from all 80 histories; do not select individual replicas because they resemble the observed data. If the family is credible, use the 20 replica indices fixed in the task list for paired calibration refits. Those fits will report zero coverage, signed bias and interval width under both recovery curves and the continuing-pretrend sensitivity where applicable; do not choose a source or model from the estimated protection effect. Generated count arrays remain on GRIT and out of the public repository.

One item in the earlier to-do list was already closed: the 50 lognormal mass-calibration simulations were retrieved and independently recalculated (91 of 100 mass and biomass intervals covered their generated truth; `JOINT_MODEL_READINESS_20261113.md`, section 0). That aggregate calibration result does not repair the observed size predictive and holdout failures.

All 60 four-chain follow-up fits have returned and passed source-roster and numerical checks. On the retained lobster data, both hurdle families miss 0/9 observed count summaries under either recovery curve. Varying dispersion has a small positive paired within-cell holdout log-score gain over the negative binomial in all eight curve/split pairs (+0.0003 to +0.0090 per unit); the simple hurdle loses one split per curve. For sheephead, both hurdle families miss the PISCO mixed-visit summary under each curve (outside the replicated 90% range by 0.0046–0.0075). Their held-out gains over the negative binomial are also small. All four additional kelp level bridges passed the 19-history roster check. These findings are source and measurement checks, not calibrated causal effects. Full per-fit and paired-score results: `outputs/joint_model_20261109/REPORT_single_species_followup.md` and its linked CSVs.

All previously queued kelp fits have returned and passed their source and numerical checks. On the same 13,940 units, the negative-binomial count model misses 7/9 observed summaries under each recovery curve. The simple hurdle misses 1–2/9; the varying-dispersion hurdle misses 2/9 under the random-walk curve and 3/9 under the piecewise curve. In four paired within-cell holdout splits, the varying-dispersion hurdle improves mean count log score over the simple hurdle by 0.016–0.018 per withheld unit and over the negative binomial by 0.070–0.079. The split-level whole-cell bootstrap ranges for the former gain are positive; program-specific ranges are less consistent. These are measurement checks, not evidence of a protection effect.

The piecewise kelp level bridge uses 19 identical histories. The observed after-year protected/reference log level is +0.597, versus +0.558 [0.491, 0.618] from negative-binomial expected counts and +0.495 [0.432, 0.560] from simple-hurdle expected counts. These levels are descriptive and cannot replace a before–after estimate. The hurdle known-zero generator failed program-level source realism; its full simulation batch remains barred from interpretation.

The next batch was specified before its fits: on the retained lobster and sheephead rosters, compare simple hurdle and varying-dispersion hurdle with the existing negative binomial under both recovery curves and the continuing-pretrend option. Run the same nine source-checked count summaries per response, then four paired within-cell holdout splits (seeds 101–104) for all three families. A better held-out score alone cannot close the count gate; require source-statistic agreement, convergence and credible calibration. Complete the kelp common-scale level bridge under the random-walk curve and varying-dispersion hurdle under both curves. Do not compare latent E10 across observation families. No researcher exclusion, primary paper model or manuscript result changes in this batch.

The immutable task lists are `code/joint_model/jobs/single_species_followup_{smoke,ppc,holdout,bridge}.tsv`. The isolated GRIT snapshot is `/home/hpc-scratch/astier/mpa-single-species-followup-20261116`; it copies the code used for the successful kelp fits. Its runner, model and data-loader SHA256 values are `fbb7890f…`, `ff7d91b4…` and `f5ca4bab…`; the retained survey file is `cd092c20…`. Seven one-chain software checks precede the 60 four-chain fits. The full throttles were 8 count checks, 48 holdouts and 4 bridges, or at most 240 fit cores before unrelated work and login overhead. The seven unrelated held urchin tasks were left untouched. Seven one-chain smokes completed as GRIT `1244084` and were checked against the independent source summaries, the retained lobster/sheephead/kelp rosters, holdout accounting and the 19-history kelp bridge. The full jobs are `1244097` (four simple-hurdle count checks), `1244132` and `1244135` (four varying-dispersion count checks), `1244102` and `1244139` (48 lobster/sheephead held-out fits), and `1244127` (four kelp bridges). All 60 tasks have finished and have been checked; the earlier 240-core allocation was the observed running peak for this batch. Seven unrelated urchin tasks remained held or dependency-pending and were untouched. A returned fit is not evidence of causal readiness until source, convergence, count prediction and known-zero calibration checks pass.

Status: 16 November 2026. This review concerns the experimental Bayesian single-taxon fits. The frozen R analyses remain the paper's primary analyses. The five-taxon links are on hold while the separate response models are checked. Keep the existing researcher exclusions, survey roster, two recovery curves, and before–after/post-only distinction. Do not select a likelihood or cohort because its effect is larger or more precise.

*Superseded 17 November.* The decision table that stood here predated the 16 November results. The current end
states are in the first block of this document and in `outputs/joint_model_20261109/REPORT_single_species_decision.md`;
the closed tracks (urchin density, biomass, canopy, five-taxon links) are in the table under "16 November, late". The
sections below keep the staged checks in the order they were run.

For the urchin count gate, both delivered PISCO swath CSVs contain `method`, `site`, `transect` and `count`, but no searched-area or searched-length field for a subsampled count. The retained PISCO urchin data include 3,361 units labelled `SBTL_SWATH_PISCO` and 1,219 labelled `SBTL_SWATH_VRG` per species. Only two of 84 sites use both methods, and none has both in the same site-year. Their different count distributions therefore cannot be interpreted as a method effect independently of site; this source audit does not justify changing the primary observation model or creating a new area correction. The count-model mismatch remains open.

## First batch: density-only count prediction

The independent source-unit summary is generated by `code/joint_model/audit_single_taxon_counts.py`. Compare each fitted `count_ppc` observed statistic with that summary before reading its predictive interval. The first batch covers lobster, sheephead and diver kelp, both existing recovery curves, the negative-binomial observation model and no mass layer. Use the current survey file and an isolated GRIT code snapshot. Run one short smoke fit per response first; verify the source count, output schema and observed-statistic match. Then run four-chain fits with 3,000 warmup, 6,000 samples and 50 count-predictive draws per chain. The smoke fit is a software check only. Repeat with the pretrend option if the basic count layer predicts the source data adequately; otherwise fix measurement first.

The core count checks are the observed zero share, 99th percentile and the fraction of visits containing both a zero and a count above that program's 90th percentile, by program. For every response and curve, report the number of observed statistics outside the fitted 90% predictive ranges and the absolute miss. Do not set a new cutoff after seeing the fits. Check convergence and tree-depth saturation before interpreting ten-year effects. Keep source summaries and fitted JSON so this decision can be regenerated.

The diver-kelp count does not have one physical unit across programs: KFM and PISCO count plants, whereas LTER counts stipes. Program baselines can absorb a constant level difference but cannot establish that stipes per plant is constant through time. Even if the count predictive check passes, a pooled plant/stipe trend remains a measurement assumption. Before treating this as one biological response, compare KFM/PISCO-only results with the full fit on a stated cohort and report which MPA histories are lost; do not silently relabel stipes as plants. The current kelp biomass model already leaves LTER stipe-derived mass groups out of its size likelihood.

The KFM/PISCO-only kelp software smoke (GRIT `1243309`) retained 11,660 count units at 101 stations, exactly 2,280 units and six LTER stations fewer than the full kelp count fit. All 13 MPAs remain represented. Two four-chain fits under the original curve priors completed as `1243331`. They use the same negative-binomial count likelihood and no pretrend, matching the full kelp count-prediction fits for a source-unit sensitivity. Any effect difference must be read alongside changed station/year coverage; it is not a pure conversion from stipes to plants.

Both plants-only fits have returned with the expected rosters and clean numerical checks. Under the random-walk curve, ten-year E10 changes from +0.949 [+0.011, +1.895] across all programs to +0.808 [−0.166, +1.807] without LTER, a −0.141 log-unit shift and an interval that now crosses zero. Under the piecewise curve it changes from +0.597 [−0.232, +1.536] to +0.431 [−0.341, +1.386], a −0.166 shift. The changed site/year support and failed pooled count prediction prevent attributing either shift solely to the plant/stipe unit change. The paired plants-only count-predictive rerun is pending.

The original plants-only sensitivity did not request posterior count-predictive draws. A separate isolated rerun on the same 11,660 units and six-station omission used `--count-ppc 50` under both original curve priors. Its one-chain software check was GRIT `1243577`, and the full fits were `1243583`. The task lists are `single_species_kelp_units_ppc_smoke.tsv` and `single_species_kelp_units_ppc.tsv`; the result is a measurement diagnostic, not a new primary cohort choice.

The plants-only smoke and both four-chain fits matched all six KFM/PISCO observed summaries and the expected 11,660-unit/101-station roster. Both full fits had R-hat at most 1.010, zero divergences and no tree-depth ceiling hits. Under each curve, four of six observed count statistics still fall outside the replicated 90% range: the zero share and 99th-percentile count in both KFM and PISCO. Removing LTER stipe stations therefore does not resolve the plant-count mismatch. See `REPORT_single_species_kelp_count_candidates.md` for the observed values, predictive ranges and miss sizes.

The cross-roster count-prediction report is generated by `code/joint_model/report_single_species_kelp_ppc.py` at `REPORT_single_species_kelp_count_candidates.md`, with a row and detailed CSV for each returned fit. It checks source values and numerical diagnostics and deliberately omits latent E10 comparisons across count families.

This batch does not clear causal calibration, size measurement or the paper's analysis choice. The linked five-taxon model remains deferred.

## Parallel known-zero siting check

Because the source simulation and fitting machinery already ran for both urchins, run the same continuing-pretrend source on lobster, sheephead and diver kelp without waiting for the count-prediction batch. Keep the same physical survey roster and both curve priors. For each taxon/prior, use source seeds 101–120 with true protection effect zero and a protected-minus-reference pretrend of mean 0.5 and SD 0.3 log units per decade at before-and-after reserves. Pair the flat-baseline fit and the pretrend fit on each simulated seed. A run is numerically usable only if R-hat is at most 1.05 and divergences are at most 1% of retained draws; report every seed, and repair any numerical failure with the same seed and a documented sampler change. As in the earlier urchin plan, report mean signed error and the share of 90% intervals covering zero; fewer than 16 usable runs per cell leaves that cell incomplete. A pretrend fit should reduce false protection effects under this source history. The simulation assumes the present negative-binomial count likelihood is correct, so it remains provisional if the observed-count check fails.

The three one-chain software smokes completed as GRIT job `1243150`. They returned true protection effect zero and the expected 11,156 lobster, 14,257 sheephead and 13,940 diver-kelp survey units; they do not supply usable uncertainty estimates. The 240 four-chain paired fits are job `1243160`, throttled at 54 concurrent tasks (216 cores, 12 GB each). The lobster/sheephead/kelp count-prediction fits are job `1243140` (six tasks, four cores each). At submission, the core runner, model, data-loader, array script, task lists and survey-file hashes matched their isolated GRIT snapshots. The null source file is `jobs/single_species_null_full.tsv`; the count file is `jobs/single_species_count_full.tsv`.

## Point Dume influence, separate from count prediction

The earlier spatial placebo implicated the Point Dume reference stations for lobster and sheephead. On the same retained cohort and negative-binomial count likelihood, fit lobster and sheephead separately under both curve priors with the continuing-pretrend option. Pair each full-cohort fit with a fit omitting **both** Point Dume SMCA and Point Dume SMR. This is a leave-two-reserves-out influence check: it cannot determine whether the original reference stations are ecologically valid, and it must not redefine the primary roster. Compare ten-year density effects, uncertainty, convergence and which histories remain. The exact reserve labels were verified in the retained source table. These eight fits are deferred until the count-prediction batch frees its cores; do not interpret them if the count likelihood fails source prediction.

The three one-chain software checks completed as GRIT job `1243284`: the lobster roster falls from 11,156 to 10,961 units and 105 to 94 physical stations when the two Dume reserves are omitted; sheephead retains 14,015 units and 131 stations after omission. All three passed the expected argument and roster checks. The eight full paired fits are job `1243298`. Their effect intervals are read alongside the observed-count limitations.

Both lobster Point Dume pairs have returned with clean numerical checks and the expected rosters. Under the random-walk curve, ten-year density E10 is +1.262 [0.506, 1.987] on all retained reserves and +1.243 [0.449, 2.007] without both Dume reserves, a −0.019 log-unit shift. Under the piecewise curve it is +1.294 [0.518, 2.091] and +1.282 [0.479, 2.094], a −0.012 shift. This is small influence in both curve specifications, conditional on the imperfect lobster observed-count prediction.

Both sheephead pairs have returned. Under the random-walk curve, E10 is +0.319 [−0.065, +0.690] on all reserves versus +0.263 [−0.107, +0.658] without both Dume reserves, a −0.056 shift. Under the piecewise curve it is +0.206 [−0.093, +0.525] versus +0.160 [−0.111, +0.476], a −0.046 shift. Every sheephead interval includes zero. All eight Dume fits passed numerical and roster checks. These small shifts do not establish reference-site suitability.

At 21:53 UTC, the Dume and kelp-unit dependencies were cleared after checking that the unrelated pending urchin jobs were held and the running allocation was 238 cores. Together these two batches can add at most 40 cores, keeping the intended running total near 278. Their scientific interpretation remains conditional on the observed-count checks.

The sheephead shared-reference audit was regenerated from the current retained survey file. Its 20 taxon–station–MPA rows and report have identical checksums to the prior run. The two physical Arroyo Quemado reference stations contribute once each to the likelihood but belong to both Campus Point and Naples comparisons; the existing default model does not use their arbitrary home-MPA label in the protection term. This checks the model's record handling, not ecological suitability of either reference.

## Results as full batches finish

The lobster continuing-pretrend known-zero batch is complete: 80/80 numerically usable fits across both curves and paired baseline choices. Under the random-walk curve, flat-baseline fits covered zero in 16/20 runs with mean apparent effect +0.257; pretrend fits covered zero in 20/20 with mean −0.105. Under the piecewise curve, both choices covered zero in 20/20, but the mean apparent effect fell from +0.148 to −0.040 with the pretrend term. These are simulations with the current negative-binomial count model as both generator and fitted likelihood. They show why the real-data pretrend sensitivity matters; they do not validate the observed lobster count distribution or establish a causal protection effect. Full per-seed results are in `REPORT_single_species_null.md` and `validation/single_species_null_summary.csv`.

The sheephead random-walk cell is also complete: all 40 paired fits were usable. Flat-baseline intervals covered zero in 16/20 runs, with mean apparent effect +0.282. The pretrend option covered zero in 20/20, with mean +0.020. As for lobster, this is a known-zero check under the fitted negative-binomial source model, not observed-count validation.

The sheephead piecewise known-zero cell has now completed as well: 40/40 fits usable. Flat-baseline intervals covered zero in 18/20 runs, with mean apparent effect +0.180; pretrend intervals covered zero in 20/20, with mean +0.011. Both sheephead curves therefore show reduced apparent effects when the simulated pretrend is modeled. Kelp results follow below.

Before numerical repairs, all 40 kelp random-walk known-zero fits had returned, but only 17 flat and 18 pretrend fits met the numerical rule. Their zero-coverage counts were 13/17 and 15/18, respectively; among the 16 same-seed usable pairs, coverage was 12/16 versus 13/16 and mean fitted effect +0.459 versus +0.171. Five kelp random-walk fits had R-hat just above 1.05 (seeds 108, 110, 111 flat; 110 and 115 pretrend); repair keeps these same simulated seeds. The complete results after repair follow below.

All 240 original known-zero fits have now returned. The piecewise kelp cells have 19/20 usable fits each; the one numerical failure per cell is seed 108 flat and seed 111 pretrend. The 7 kelp failures across both curves have zero divergences but R-hat 1.0503–1.0830. GRIT job `1243560` reruns exactly these 7 with the same source seeds and truth, 3,000 warmup, 3,000 samples and depth 12. The local task list is `code/joint_model/jobs/single_species_null_repair.tsv`. The report checks source-truth and roster equality before substituting any repair and retains the attempt label in the per-seed CSV. No lobster or sheephead fit is rerun.

All seven repairs returned and passed the R-hat/divergence rule while preserving simulated truth and roster, giving 20 usable fits in each of the 12 taxon/curve/baseline cells. In the kelp random-walk cell, flat and pretrend fits now cover the known zero effect in 16/20 and 17/20 runs, with mean fitted effects +0.384 and +0.107. In the piecewise cell both cover 20/20, with means +0.214 and +0.031. These source-simulation checks remain conditional on the negative-binomial generator, which fails observed kelp count prediction.

The lobster piecewise observed-count fit has R-hat 1.005, no divergences or tree-depth ceiling hits, and all nine observed source summaries match the independent source audit. Three of its nine observed statistics fall outside the fitted 90% predictive ranges: KFM mixed visits (+0.0136 above), LTER 99th-percentile count (0.195 below), and PISCO 99th-percentile count (0.9605 below). All six original count fits have now returned; exact misses are in `REPORT_single_species_count.md`.

The sheephead piecewise observed-count fit passed its source and numerical checks (R-hat 1.003, zero divergences and zero tree-depth ceiling hits). Two of nine predictive statistics miss: PISCO zero share is 0.0037 above the 90% range and PISCO mixed-visit share is 0.0125 below. The random-walk partner misses the same two checks; do not dismiss these consistent PISCO differences because each absolute miss is small.

The lobster random-walk observed-count fit returned with clean numerical diagnostics (R-hat 1.006, zero divergences and depth hits) and two of nine misses: KFM mixed visits and LTER zero share. The KFM mixed-visit mismatch is shared by the two lobster curves. The kelp random-walk fit also converged, but seven of nine checks miss: zero shares and high-count tails across programs, plus LTER mixed visits. This is a material prediction failure for the current pooled plant/stipe negative-binomial count layer. The piecewise partner repeats it; the plants-only sensitivity is still needed to assess the role of LTER stipes.

The kelp piecewise fit returned with the same seven misses. Before testing replacements, the next measurement trial was fixed: the existing hurdle and count-dependent-dispersion hurdle families, on exactly the same retained kelp count units, under both recovery curves. Use the same nine source-checked statistics and full sampler settings as the negative-binomial fits; record the size and direction of every miss and convergence. These families alter the meaning of the latent count-intensity effect, so do not compare their `E10_total` to negative-binomial E10 or adopt a result from predictive fit alone. Any candidate that improves observed prediction still needs held-out count checks, source-design calibration and a model-based expected-count effect bridge. The two one-chain software smokes passed source and roster checks as GRIT job `1243510`; four full fits are job `1243545`. The snapshot is `/home/hpc-scratch/astier/mpa-single-kelp-count-alt-20261115`, copied from the verified count-fit code; task lists and the retained source table were SHA256-checked after staging.

The first full alternative, the piecewise hurdle fit, passed numerical and source checks. It misses one of nine observed statistics, versus seven of nine for piecewise negative-binomial: its LTER 99th-percentile count is predicted at 488–634 while 440 was observed. The remaining alternative fits and matched held-out checks are needed before judging whether this family is useful. A better source-count fit alone does not make its latent protection effect comparable with the negative-binomial effect.

To check transfer to withheld survey units without waiting for the full predictive fits, a matched holdout batch was fixed and staged separately. It uses the same 13,940 kelp units, both recovery curves, negative-binomial, hurdle and count-dependent-dispersion hurdle count families, and the same held-out unit IDs for each family within seeds 101 and 102. Twelve full fits are listed in `single_species_kelp_holdout.tsv`; the one-chain source-path smoke is GRIT `1243591`. Report unit-level paired log-score differences and coverage by program, not a nominal randomization p-value. Held-out units share survey cells with training units, so this tests count measurement, not transfer to a new site or year. The immutable task list and staged snapshot were SHA256-checked.

The holdout smoke returned the expected 13,940 total units, with 11,187 training and 2,753 held out under seed 101; it produced one score per held-out unit and a fixed holdout checksum. The 12 full matched fits are GRIT job `1243603`.

All four hurdle-versus-negative-binomial held-out pairs favor hurdle on identical withheld units. Mean log-score gains per count unit are +0.054 and +0.061 for the random-walk curve, and +0.052 and +0.062 for the piecewise curve, across seeds 101 and 102. Each whole-survey-cell bootstrap 90% range is above zero; exact ranges are in the linked CSV. These are still interim comparisons while the varying-dispersion family runs. Withholding units within sampled cells does not test transfer to new stations or years. `REPORT_single_species_kelp_holdout.md` and its CSV update as fits arrive.

The hurdle improvement is present in all three survey programs in each of those four pairs: log-score gains per withheld unit range from +0.019 to +0.027 in KFM, +0.133 to +0.164 in LTER and +0.052 to +0.084 in PISCO. The gain is largest in LTER, but it is not solely an LTER-stipe artifact. The paired program-specific bootstrap lower bounds are positive in all four splits; `single_species_kelp_holdout_scores.csv` retains the exact values and coverages.

A common-scale kelp check uses the existing `--level-bridge` calculation. It converts both the negative-binomial and hurdle fits to expected observed counts before calculating the same after-year protected/reference level on each of the 19 retained comparison histories. Independent observed-count arithmetic reproduces the established survey bridge exactly. The one-chain hurdle software check (`1243754`) returned 13,940 units, 107 stations and 19 finite history summaries; paired full piecewise fits are job `1243762`. This is a comparison of expected after-year levels, not a protection-caused change at ten years. Rebuild with `code/joint_model/report_single_species_kelp_bridge.py` after retrieval.

An attempted hurdle-specific known-zero generator used the fitted hurdle zero/dispersion parameters with the older urchin-like latent abundance simulator. Four short same-roster fits (`1243807`) returned valid zero-effect truths and paired seeds, but an independent source-only check showed the generated count distributions are unrealistic by program: KFM zero share 0.400–0.459 versus 0.617 observed, LTER 0.688–0.921 versus 0.233, and PISCO 0.423–0.520 versus 0.311. Its high-count tails also depart greatly from the data. The pooled zero share looked similar by coincidence. **The 80-fit full batch was not submitted.** The result is recorded in `REPORT_hurdle_null_source.md`; it does not calibrate hurdle effects. A future generator must reproduce program-level counts before its zero-effect coverage has value.

For lobster and sheephead, the original observed-count checks used a flat baseline while the Point Dume fits used the continuing-pretrend option. Four matched four-chain pretrend count-predictive fits, both curves for each taxon, are GRIT job `1243736`. They use the same retained survey file, negative-binomial observation model and source statistics as the flat-baseline fits. The first submission (`1243725`) failed immediately because the generic array runner defaulted to `run.py` rather than `run_multi.py`; it produced no fit results. The corrected job explicitly sets `SCRIPT=run_multi.py`. Rebuild the source-checked comparison with `code/joint_model/report_single_species_pretrend_ppc.py` after retrieving its outputs.

All four pretrend count-predictive fits returned with R-hat at most 1.003, no divergences and no depth-ceiling hits. Lobster random-walk misses 3/9 observed summaries (KFM mixed visits, LTER zero share, PISCO high-count tail); piecewise misses 2/9 (KFM mixed visits, PISCO high-count tail). Sheephead random-walk misses 2/9 (PISCO zero share and mixed visits); piecewise misses 3/9 (those two plus the PISCO high-count tail). The E10 estimates agree with the independently run full-roster Point Dume sensitivity fits. Adding pretrends does not remove the repeated KFM lobster or PISCO sheephead count mismatches.

The lognormal calibration write-up previously marked incomplete is present in `REPORT_validation_round2.md`: all 50 scheduled simulations were usable, with 91% coverage over 100 mass and biomass intervals. This closes the reporting gap only. The lognormal family still fails the observed size-predictive checks, so this result does not clear biomass readiness.
