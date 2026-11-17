# Completion plan: single-species review to a decision

*Created: 2026-11-16. Last updated: 2026-11-17 (D7 added and D3 corrected at 22:13, before design-null results; D8 added at 23:48, before known-effect refits; D9 added 17 November 00:40, before any visit-effect fit).*
Status: ADOPTED 2026-11-16 — Adrian approved the plan as proposed ("Implement"), which fixes D1–D6 as written
below and authorized the local commit. Progress is logged at the end of this file. The frozen R pipeline
remains the paper's analysis throughout. Companion to `SINGLE_SPECIES_READINESS_20261115.md` (evidence record) and
`JOINT_MODEL_READINESS_20261113.md` (the eight-stage workplan this plan closes out).

## Why a plan is needed

The readiness review has cleared 2 of 8 stages since 9 November and cannot finish as written, for three reasons.

1. **The gates have no tolerance.** "Predicted counts must fit" is read as zero misses, but each count summary is
   checked against a 90% range, so a correct model misses about one of nine. Sheephead is currently held open by a
   single miss of 0.005–0.0075.
2. **Two tracks wait on things that may never arrive.** Urchin counts need PISCO searched-area records that are not
   in any delivered file; biomass needs a size model, and both candidates so far failed.
3. **Stage 4, the linked five-taxon model, requires every observation layer below it.** It cannot pass while
   stages 1 and 2 are open.

So the plan fixes a finish line, gives every response one of three end states, and stops.

## The finish line

One decision memo (workplan stage 7): for each response claim in the paper, the frozen estimate beside the Bayesian
single-species check, the type of evidence behind it (before–after or post-only), and an end state:

- **Cleared** — count prediction, numerical, held-out and known-zero gates met under the rules in Phase 1.
- **Bounded** — a gate is missed, the miss is quantified, and the claim is restricted accordingly.
- **Closed, unsupported** — the data cannot support the model; the limitation is stated and work stops.

No response is left "open". Adrian then chooses what the paper does with it (Phase 5).

## Phase 1 — Lock the rules before any further fit (no compute; Adrian decides)

Each rule is justified by nominal error rates or measurement definition, never by an effect. D1–D3 are set after
seeing fits and the memo must say so.

| | Decision | Proposed rule | Basis |
|---|---|---|---|
| D1 | Count-prediction tolerance | Pass at ≤2 of 9 summaries (≤1 of 6) outside the 90% range; every miss still reported with its size | Under a correct model P(≤2 of 9) = 0.95, P(≤1 of 6) = 0.89 |
| D2 | Known-zero coverage | ≥16 usable fits per arm (existing rule) and zero inside ≥16 of 20 intervals | P(≤15 of 20 at 90% nominal) = 0.04 |
| D3 | Known-zero bias | Report each arm's mean signed null effect; a real ten-year effect is "robust" only if its 90% interval still excludes zero after subtracting that arm's mean | Existing stage-3 rule: quantify the failure and bound the claim |
| D4 | Kelp count response | KFM and PISCO plant counts only; LTER stipes reported separately | Plants and stipes are different units |
| D5 | Count family | Simple hurdle for lobster, sheephead and kelp; varying dispersion not pursued | It is the only family with source and known-zero evidence; varying dispersion gained ≤0.018 per unit and missed more kelp summaries |
| D6 | Stop rules | Urchin density, all biomass, canopy and the five-taxon links close as in Phase 3 | See Phase 3 |

**D7, added 16 November 22:13 before any design-null fit at the current specification had returned** (GRIT arrays
1247233–1247254 had zero results on disk). The four audits (`outputs/joint_model_20261109/audit_20261116/`) found
that no placebo, label shuffle, evidence split or leave-one-reserve-out fit existed under the hurdle family.
They were run, and are read by rules fixed in advance:

| | Check | Rule | Basis |
|---|---|---|---|
| D7a | Label permutation (20 shuffles per response and curve; protected label dealt at random within each reserve and its references) | The observed ten-year effect is distinguishable from label noise if at most 1 of the usable shuffles is at least as large, a one-sided share of at most 2/21 = 0.095 | Randomization reference distribution; 20 shuffles cannot resolve below 0.048 |
| D7b | Reference-only placebo (10 seeds; no station was ever protected) | Flagged when the placebo mean has the sign of the observed effect and at least half its size | A reference-only fit that reproduces half the effect means the estimator or the reference set, not protection, can produce it. Seeds reuse the same few reference stations, so no interval is attached |
| D7c | Lobster evidence split and leave-one-reserve-out | Reported as a range; no pass or fail | Shows which reserves carry the effect |

D7c was extended on 17 November at 00:53, before any of these fits existed, to ten lobster fits at the current
specification that change how the shared trend is modelled (one region; seven regions; one trend shared by all
regions; the narrower first-increment prior; a local trend per reserve), because the causal audit showed that under
the negative binomial this choice moved the estimate by 0.35 to 0.42 log units. They are reported as a range with
the number of intervals that include zero; no pass or fail.

An effect is described as supported only when D3 (as a worst-case bound, below), D7a and D7b all hold under both
curves. Otherwise the memo gives the estimate and names the check it did not survive.

**D8, added 16 November 23:48 before any known-effect refit existed** (source fits 1247597 still running). The
inference audit named one check that would most firm up D3: whether the known-zero lean is the same when the true
effect is not zero. Lobster only, because lobster is the one response whose D3 verdict turns on it. The four
piecewise source fits are repeated with the fitted protection terms left in, so each simulated dataset has a known
ten-year effect (that draw's `E10_total`), and the same 40 refits are run on them. Rule: the lean is the mean of refit
estimate minus known effect, with its standard error clustered on source chain. D3 for lobster then subtracts the
larger of the known-zero lean and this lean. A negative lean (refits recover less than the known effect) leaves the
known-zero lean in place and is reported as shrinkage.

**D9, added 17 November 00:40 before any fit of the new family existed.** The extended predictive checks (twelve
fits, 400 replicates each) showed that the simple hurdle reproduces the pooled protected/reference log ratios before
and after designation in all three responses but predicts too few all-empty visits and too many visits holding both
empty and occupied units (2 to 6 predictive SD, largest for kelp), and too few counts of exactly one at PISCO. A
sensitivity family, `hurdle_visit`, adds one visit effect per program on the chance of an empty unit. It is a
sensitivity, not a replacement: D5 stands, and the new family has no known-zero arm. Rule: the visit-level misfit is
recorded as not material to a response's protection estimate when, under both curves, the ten-year effect moves by
less than 0.1 log units and its 90% interval gives the same answer about zero. Otherwise the effect is reported under
both families and the claim is restricted to what both support. Either way a response with a summary missed under
both curves of the simple hurdle is **bounded**, not cleared, on model checks.

**D3 as corrected by the audit.** The known-zero refits have a positive mean effect in all six pooled arms:
+0.063 to +0.066 piecewise and +0.117 to +0.135 random walk on the ten-year log scale. Three statements in the first
version of this section were wrong and are withdrawn. (1) There are 12 source chains, not 24; the two curves refit
the same simulated datasets (correlation 0.92–0.97), so they are not independent confirmations. (2) "Coverage is
nominal, so intervals are honest" does not follow: replicates in an arm share the fitted site histories and differ
only in observation noise, so intervals over-cover by construction and D2 has little power. (3) Against the matching
hurdle fits the mean known-zero effect is 20% (random walk) and 10% (piecewise) of the lobster effect and 40% and 34%
of the sheephead effect, not 5–10% and a third. Subtracting the mean is a worst-case bound, not a correction: the
generator keeps site histories fitted to the observed data, so part of the lean may come from the source rather than
the estimator. The label permutation (D7a) is the check that separates the two. Adjusted values are never reported
as corrected effects.

## Phase 2 — Finish the three density responses (two GRIT batches)

**Kelp, on the plants-only roster (11,660 units, 101 stations).** The clean count prediction (0 of 6) is plants-only,
but the known-zero source, the 40 refits and the expected-count bridge all ran on the pooled roster. Repeat them on
the D4 roster so one response carries all its evidence: four source chains and audit, 40 known-zero refits, two
bridges, eight paired held-out fits (hurdle against negative binomial, two curves, two seeds). Use depth 12 from the
start; five of 40 pooled kelp refits hit the depth-11 ceiling. Depth-13 reruns of those five (`1247009`) are in flight.

**Lobster and sheephead.** No new source or refit batch is needed. Remaining work is reporting from fits on disk:
split the expected-count bridge by before–after and post-only histories (`single_species_effect_bridge_history.csv`
already has per-history rows), tabulate hurdle ten-year effects with and without the pretrend term, and apply D1–D3.

**Every batch follows the same sequence**, which is what failed twice today when skipped: one-chain smoke checked
against the independent source summary → new immutable task list → submit from inside the dated snapshot → diff
remote and local result names → report script with its own source, roster and numerical assertions.

*Outcome, 17 November.* The end states expected when this plan was proposed (lobster cleared, kelp cleared if its
known-zero arm behaved, sheephead bounded) did not survive the Phase 4 audits. All three responses are bounded on
model checks, and only lobster has a ten-year effect that meets the pre-set rules, labelled fragile. See the
implementation log at the end of this file.

## Phase 3 — Close what cannot be finished

- **Urchin density.** One request for the PISCO/VRG segment records (raw count, searched length, expansion factor
  per 10 m segment). Draft for Adrian's approval; nothing is sent without it. If the records do not exist or do not
  arrive within three weeks, close as unsupported: the expanded-count likelihood is a stated limitation and urchin
  results stay with the frozen pipeline.
- **Biomass, all taxa.** Closed for this paper. Gamma, lognormal and shifted-Gamma size models all failed observed
  size prediction; LTER records group means. The Bayesian check covers density only.
- **Satellite canopy.** Stays descriptive; no cross-response link.
- **Five-taxon links (stage 4).** Deferred beyond this paper. They need the urchin and biomass layers above.

## Phase 4 — Attack the result before believing it

Run `adversarial-result-audit` on the Phase 2 outputs: three or four independent agents with distinct targets (count
model validity; inference and the number of comparisons made since 9 November; causal structure, especially
post-only histories and shared references; whether the positive null bias is generator or estimator). Each reruns
from the result JSON and writes its report to a file. Load-bearing findings are rerun by hand before acceptance.
This uses agents, so it runs only on Adrian's say-so. *Done 16–17 November under "fix it all"; reports and the
response to every finding are in `outputs/joint_model_20261109/audit_20261116/`.*

## Phase 5 — Claim audit and decision (stage 7)

One table, one row per paper claim: frozen estimate, Bayesian density check under both curves, before–after and
post-only evidence separately, end state, and whether the claim survives D3. Figures follow the standing rule: no
embedded titles, legends or caption prose. Adrian then picks one:

- **(a)** Paper unchanged; the review stays in the repository as an internal check.
- **(b)** Paper unchanged in its primary analysis; a supplement section reports the Bayesian density check as a
  robustness analysis for lobster, sheephead and kelp. *Recommended target:* it is the strongest outcome that the
  evidence can support, because urchins and biomass will not be validated.
- **(c)** Promote the Bayesian analysis. Not reachable under this plan; it would need the urchin and biomass layers,
  Scott's reference-site recommendation, a rerun of the pathway and resilience modules and concordance gate 24.

## Phase 6 — Submission items, in parallel (independent of the model)

*Corrected 2026-11-16.* The table first written here came from a September list and was stale: the manuscript is at
V43 and the reference-site, size and satellite questions went to Emily, Jenn, Tom and both Scotts in October. The
authoritative registers are in the private manuscript repository and are not duplicated here:

- `manuscript/TODO.md` — current open items (contributor confirmations, KFM reuse permission, satellite source
  decisions, final coauthor approval, Dan Reed's second review).
- `manuscript/JAE_SUBMISSION_READINESS_MATRIX.md` — final-package items (data and code archive, declarations,
  cover-letter addressee and three to five referees, double-anonymous files).
- `manuscript/COMMUNICATION_LOG.md` and `correspondence/` — what has been sent and answered.

None of these waits on Phases 1–5. This plan adds one new message only, the Phase 3 request for PISCO segment
records, drafted at `correspondence/draft_pisco_segment_records_2026-11-16.md` in that repository and not sent.

## Before anything else

1. **Commit the branch.** Done once, locally, as `6d15fa7` on 16 November under "Implement"; not pushed. Everything
   from the implementation log below is uncommitted and needs Adrian's approval.
2. Rewrite the decision table in `SINGLE_SPECIES_READINESS_20261115.md`. Done 17 November.
3. Decide the seven held `urchin-supply-pilot` tasks on GRIT (held since 22 October; a different project).

## Order and size

| Step | Needs | Size |
|---|---|---|
| Commit; fix the stale table | Approval | Minutes |
| Phase 1 decisions | Adrian | One conversation |
| Phase 2 lobster and sheephead reporting | Nothing | One session, no cluster |
| Phase 2 kelp batches | GRIT, ~200 cores | Two batches of 1–2 hours, one session |
| Phase 3 close-outs and the PISCO request | Approval to send | One session; up to three weeks' wait, not blocking |
| Phase 4 audit | Approval for agents | One session |
| Phase 5 memo, table and figures | Phases 2 and 4 | One to two sessions |
| Phase 6 | Other people; tracked in the manuscript repository | Already under way |

The modelling can reach its decision memo in about four working sessions. The submission is paced by Phase 6.

## Implementation log

*Newest first. Numbers are in the two generated reports; this log records what was done and when.*

**17 November, 08:16.** The five depth-13 kelp shuffle reruns (`1248057`) completed and all pass the sampler check.
Kelp has 20 of 20 usable shuffles under each curve and none at least as large as the observed effect; no end state
changed. Reports and figure regenerated; the figure legend now carries final counts. No fit is outstanding.

**17 November, 06:27–.** VPN back; all outstanding arrays had completed (168 tasks, none failed). Pulled everything,
regenerated both reports and the figure. Five kelp label shuffles with a chain at the depth-12 ceiling resubmitted at
depth 13 (`1248057`, new list `single_species_label_permutation_kelp_depth13.tsv`). `test_multi.py` run against
the snapshot that holds the `hurdle_visit` branch (`1248072`): all four checks pass (log density matches the
single-taxon model to 2e-16; link maps, mass layer and canopy terms match their independent calculations). Decision report now opens with the Phase 5 claim audit.
Reporter changes: placebo offset applied only where the placebo has the effect's sign; lobster ranges (D7c) and the
visit-effect sensitivity (D9) added to the decision report; known-effect reading corrected (no upward lean at a known
effect; the slope is not a shrinkage measure).

**17 November, 01:45–06:27.** Campus VPN dropped; GRIT port 22 unreachable from off campus. Jobs kept running. Local
work continued on results already pulled: readiness block, register A100, audit response ledger, decision figure.

**17 November, 00:40–00:55.** Extended count summaries returned for all twelve fits. All three responses bounded on
model checks (D9). Submitted six `hurdle_visit` sensitivity fits (`1247781`), a depth-13 rerun of the kelp piecewise
count check (`1247734`) and of the lobster post-only piecewise fit (`1247679`), and ten lobster trend-structure fits
(`1247789`).

**16 November, 23:45–17 November, 00:25.** Retained-signal measurement complete (32 source fits, `1247394`); all 16
piecewise reruns reproduce the refitted count files by hash. Lobster placebo and label shuffles complete. Known-effect
lobster sources submitted (`1247597`) and their 40 refits (`1247717`) after the sources were checked against the
retained-signal reruns.

**16 November, 22:10–23:15.** Phase 2 fits returned: kelp plants bridges and held-out pairs, flat-baseline lobster and
sheephead, evidence-split bridges, 40 kelp plants known-zero refits. Kelp piecewise main fit rerun at depth 13
(`1247383`). Lobster station-influence fits (`1247356`).

**16 November, 21:30–22:10.** Four audits returned and were re-run. Submitted, at the current specification: kelp
pretrend (`1247208`), reference-only placebo (`1247233`, `1247235`), lobster evidence split and leave-one-reserve-out
(`1247234`), label permutation (`1247253`, `1247254`), extended count checks (`1247289`). D7 written at 22:13 with
none of their results on disk.

**16 November, evening.** Plan adopted. Local commit `6d15fa7`. Plants-only kelp source, refit, bridge and held-out
batches staged in `mpa-kelp-plants-completion-20261116` and submitted.

### What is left

1. Modelling: nothing. Every planned fit has returned, every fit used in the reports passes the sampler check or is
   counted as unusable, and every response has an end state.
2. Adrian's Phase 5 choice: (a) paper unchanged, (b) a supplement section, (c) promotion. The evidence supports (a)
   or a narrow (b): lobster density as an after-designation divergence with its limits stated, sheephead and kelp
   plant density as not distinguishable from zero under this model, all three with the count-model caveat.
3. Approvals outstanding: commit of the work since `6d15fa7`; the PISCO segment-record request (drafted, not sent).
