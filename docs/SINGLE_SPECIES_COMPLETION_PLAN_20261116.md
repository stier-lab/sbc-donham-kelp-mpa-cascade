# Completion plan: single-species review to a decision

*Created: 2026-11-16. Last updated: 2026-11-16.*
Status: PROPOSED — awaiting Adrian's decisions D1–D6 below. Nothing in this plan has been run. The frozen R pipeline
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

D3 matters most. Tonight's 115 usable known-zero refits have a positive mean effect in all six arms and in all 24
source chains: +0.063 to +0.066 piecewise and +0.117 to +0.135 random walk on the ten-year log scale (3 to 5 standard
errors from zero within an arm, though replicates share source chains). Coverage is nominal, so intervals are honest,
but point estimates lean positive. The generator keeps site histories from a fit to the observed data, so part of
this may be the source rather than the estimator; either way it is the quantity to subtract. Against the earlier
negative-binomial pretrend fits it is 5–10% of the lobster ten-year effect (+1.26, +1.29) and about a third of the
sheephead effect (+0.32, +0.21); the hurdle-family effects still have to be tabulated (Phase 2).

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

Expected end states under the proposed rules: lobster cleared; kelp cleared if the plants-only known-zero arm
behaves like the pooled one; sheephead bounded (one count miss within tolerance, piecewise interval already spans
zero, null bias a third of the effect).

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
This uses agents, so it runs only on Adrian's say-so.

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

None of these waits on Phases 1–5, and each is waiting on a person. All messages are drafted for approval only.

| Item | Who |
|---|---|
| Diver reference-site matching rule (`[METHODS GAP]` in Methods); current affiliation | Emily |
| Prop 84 award number | Tom Bell |
| Data and materials availability scope; KFM redistribution | Li Kui, Scott Gabara, Jennifer Caselle |
| Ecological recommendation on KFM reference sites | Scott Gabara |
| CRediT roles; three to five referee suggestions; corresponding-author address | Adrian, coauthors |
| Render the supplement (`make supplement-render`; tidyverse missing locally) | Mac Studio |

## Before anything else

1. **Commit the branch.** 335 uncommitted files on `joint-model/stage1-validation`, including every task list and
   report from this review. Needs Adrian's approval; no push.
2. Rewrite the decision table in `SINGLE_SPECIES_READINESS_20261115.md`; its kelp and lobster rows predate tonight's
   results.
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
| Phase 6 | Other people | Start now |

The modelling can reach its decision memo in about four working sessions. The submission is paced by Phase 6.
