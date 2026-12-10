# Joint model: locked reporting rules (7 Dec 2026)

Status: DRAFT for Adrian's sign-off. Written 7 Dec 14:55 PST while R31 (urchin simulations), R33 (sheephead mass with pre-trend), R34 (per-MPA effects) and R35 (Harris Point omission) are queued or running, and before any of their results exist. Once signed, these rules decide how every pending result is worded. Nothing here is chosen from an effect's direction or size; each rule cites its basis.

Sources: `docs/JOINT_MODEL_SCORECARD_20261203.md` (gates and claims map), `docs/FIXES_PLAN_20261117.md` (declarations R1–R35), decisions of 5 Dec (95% intervals; Scott Gabara's reference-site advice).

## 1. What is reported

| Rule | Locked choice | Basis |
|---|---|---|
| Effect | E10: log ratio, protected relative to reference, 10 years after protection | Declared estimand since 9 Nov |
| Interval | 95% posterior interval in the paper and claims map; gates keep their declared 90% rules | Adrian, 5 Dec; convention |
| Priors | Every effect reported under both curve priors (random walk, piecewise), side by side | Standing constraint |
| Biomass | Density × mass per individual; for kelp, plants × mass per plant | Model definition |
| Size wording | Where no MPA has before-period sizes (lobster, sheephead), size and biomass E10 are the growth of the protected–reference gap after protection; the gap present at protection is not counted, and no before–after size change is claimed | Option C, 4 Dec; corrected 7 Dec |
| Kelp count unit | KFM and PISCO plant counts; LTER stipes reported separately | D4 |
| Reference sites | Webster's Arch and Rodes Reef out for every response; San Miguel (Hare Rock vs Wyckoff Ledge, Miracle Mile) in, as a stated limitation | Adrian, 5 Dec, following Scott Gabara |

## 2. Claim wording (pooled effects)

| Label | Condition |
|---|---|
| **Supported, both priors** | 95% interval excludes zero under both priors, and the response's gates pass (or every miss is listed as a caveat in the same sentence) |
| **Prior-dependent ("rw only")** | Excludes zero under the random walk only; the paper must say the result depends on the prior |
| **Not supported** | Crosses zero under both priors, or a bias/placebo gate fails (D3 not robust, D7b flagged, C4 shuffle bias) |
| Convergence (R36, 9 Dec, Adrian's decision) | Every fit whose numbers are reported meets the paper rule: R-hat < 1.1 (R39, Adrian 10 Dec; 1.01 under R36, 9 Dec) and n_eff > 400 for every parameter, divergences at most 0.1% of retained draws, the count always reported (Vehtari et al. 2021; Okamoto et al. 2020; Shelton et al. 2022). A fit that misses it is not reported as a result until it meets it; replicate fits (shuffles, placebos, leave-one-out, simulations) count when R-hat ≤ 1.05 and divergences ≤ 1% |
| Caveat, D3 | "Robust" only if the interval adjusted by the known-zero lean still excludes zero; the adjusted value is a worst-case bound, never reported as a corrected effect |

A gate that fails after two serious attempts stays failed and is written down; no gate is loosened.

## 3. Per-MPA wording (R34, declared 7 Dec)

- **Clear change**: the MPA's E10 95% interval excludes zero under both priors.
- **Possible change**: excludes zero under one prior only.
- **No clear change**: otherwise.
- An MPA whose E10 has R-hat > 1.05 is marked and can be "possible" at most.
- Per-MPA values are shrunk toward the regional mean. For before–after MPAs they are departures from the before level (net of the pre-trend where the fit has one); for post-only MPAs they are the change from protection to year 10. The pages say which.
- Accepted only if each refit's pooled E10 matches its cleared fit within 0.02 (R34 check 2).

## 4. Harris Point sensitivity (R35, declared 7 Dec)

For each response and prior: pooled E10 and 95% interval with and without Harris Point SMR, the change in the mean, and whether the 95% answer about zero changes. A response whose answer changes is described as depending on Harris Point. No pass or fail.

## 5. Pending results: how they will be read

| Pending | Rule fixed now |
|---|---|
| R31 urchin M3/M4 on cleared count models | Each taxon's coverage read by the declared M3/M4 thresholds. Red is already labelled "generator unlike the data" (LTER source check failed); its coverage is reported but cannot clear M3/M4. Purple likewise if its KFM source check fails. If M3/M4 fail on the cleared models, urchin biomass claims (5, 8) keep their 95% wording and add the failed gate as a caveat; they are not upgraded |
| R33 sheephead mass with pre-trend | Replaces the R28 sheephead mass/biomass rows, as R29 did for lobster. Claim 15 changes only if the new 95% interval excludes zero under both priors and M6/R8 pass |
| R34 per-MPA | Section 3 |
| R35 Harris Point | Section 4 |

## 6. What the joint model does not claim

- No causal pathway: lobster, urchin and kelp effects are separate per-taxon effects (claim 16).
- No before–after size change for lobster or sheephead.
- No canopy presence effect (C4 fails).
- Environmental moderators: first pass only (4 of 139 slopes at p < 0.05); not in the paper unless Adrian decides otherwise and a plan is declared first.

## 7. Before any paper use (CLAUDE.md holds)

Adrian reviews the claims map; then rerun the pathway and resilience modules, regenerate paper figures and tables, and run concordance gate 24. The paper, its figures and `code/R/` are not touched by this work.
