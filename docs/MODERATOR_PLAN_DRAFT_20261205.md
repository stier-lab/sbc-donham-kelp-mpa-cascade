# Environmental moderators of MPA responses: draft plan

5 December 2026. **Draft for Adrian's review. Nothing in it has been run.** The covariate tables in `outputs/env_moderators_20261205/` were built without reading any response data or effect size, so the choices below can still be fixed before a covariate is set beside a result. The standing rule applies: no moderator, cohort or specification is chosen by the direction or significance of a result.

## Why a short list

The joint model has 13 to 17 MPAs per response. That supports one moderator at a time, and at most two together. The covariates are also tangled (see the README): temperature, nitrate, latitude and longitude are one axis, and MPA age is tied to that axis and to human pressure.

## Proposed moderators (to be fixed before any fit)

| # | Moderator | Variable | Why this one | Published expectation |
|---|---|---|---|---|
| 1 | Temperature / biogeography | `sst_c_all` (MPA mean SST) | Stands for the whole temperature–nutrient–longitude axis; one number per MPA with full coverage | Larger responses of warm-water predators (sheephead, lobster) at warmer MPAs (Caselle et al. 2015; Hamilton et al. 2010) |
| 2 | Wave exposure | `wave_hsmax_m_all` | Nearly independent of SST (0.16) and of MPA age (0.00) | Kelp responds more to protection where waves are weaker (Cavanaugh et al. 2011; Reed et al. 2011) |
| 3 | Reef relief | `relief_index_all` (diver relief, PISCO stations) | The variable the literature uses; checked against DEM slope (0.65) | Predator control of urchins is weaker, and state shifts rarer, on high-relief reef (Randell et al. 2022) |

Reported for the record, not as tests: MPA age (confounded with 1), human gravity (confounded with age), MPA size, hard-bottom share, distance to boundary, 2014–2016 heatwave exposure (missing for both Point Dume MPAs).

## Proposed design

- **Model.** Add one standardized MPA-level covariate to the protection effect in the cleared count model for each taxon: the 10-year effect becomes E10 + beta x z(moderator). Same priors, families, pre-trend and cluster terms as the cleared fits. Prior on beta: Normal(0, 0.5) on the log-ratio scale per SD. Both curve priors reported.
- **Responses.** Density for the five taxa; biomass and legal-size share only where those models are cleared. Sheephead size and kelp plants are the two responses where MPAs differ most, so they are the ones with something to explain, but all five are run and reported.
- **Tests.** 3 moderators x 5 taxa = 15 slopes, all reported in one table with 95% intervals. No selection among them. Read as exploratory: a slope whose interval excludes zero under both curve priors is "consistent with" the hypothesis, nothing stronger.
- **Checks declared now.** (a) Recovery: simulate with a known slope at the real design and confirm the interval covers it in at least 16 of 20 data sets, and that a zero slope is excluded in no more than 4 of 20. (b) Leave-one-MPA-out for any slope whose interval excludes zero. (c) Refit with MPA cohort (2003 vs 2012) added, and say plainly when the slope does not survive it. (d) Numerical rule as for the count fits.
- **Relief as a confounder, separately.** Protected stations have higher diver relief than their references in 13 of 17 MPAs. Proposed sensitivity: add station-level relief (PISCO stations) as a covariate on the station mean and report how much each protection effect moves. This is a check on the main results, not a moderator test, and should be run whether or not the moderator analysis goes ahead.

## Decisions needed before anything runs

1. Accept, change or drop the three moderators.
2. Whether relief should use diver relief (PISCO only; drops KFM and LTER stations from the MPA mean) or DEM slope (all programs; coarser).
3. Whether the relief-confounder sensitivity goes ahead on its own.
4. Whether this belongs in the paper (one supplementary table) or stays out.

## Not proposed

- Variable selection or multi-moderator models beyond the cohort check.
- Urchin-fishery pressure: no block-level landings are held, and CDFW block data would be restricted.
- Station-scale moderators of SST, nitrate or waves: the source values barely differ between stations in one MPA.

## First pass (exploratory), declared 5 Dec 2026 11:35 PST before running

Adrian asked for a first look at what the layers help predict. Declared before any covariate is joined to a result:

- **Outcomes.** Per-history effects already on disk from the integrated review (`outputs/integrated_review_20261103/model_results.csv`, rho = 0): the post-protection recovery slope (log ratio per year; 162 histories) and the before-after level change (62 histories). The joint model did not save per-MPA effects, so it is not used here.
- **Responses.** All nine: density and biomass for red urchin, purple urchin, lobster, sheephead; kelp biomass.
- **Moderators.** All ten, each alone, standardized across MPAs: SST, wave height, diver relief, DEM slope, hard-bottom share (200 m), log human gravity, log MPA area, cohort (2003 vs 2012), log distance of protected stations to the boundary, and protected-minus-reference relief.
- **Model.** `metafor::rma.mv`, sampling variance = SE squared, random intercepts for MPA and history within MPA, t-tests. Spearman rank correlation of MPA-mean effects as a second column. Benjamini-Hochberg across the full grid.
- **Reporting.** Every slope in one table and one heat map, k shown, nothing dropped. Nothing here selects a moderator, cohort or specification for the paper or the joint model. After this pass the three-moderator plan above is no longer blind to results; if it is run later, all three are reported regardless of what this pass shows.
