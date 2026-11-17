# Known-zero siting and trend checks for the joint model

Written 13 November 2026 before these new simulations are fitted. Review analysis only. The paper and its exclusions stay fixed.

## Question

Could the model report a protection effect when protection changed none of the biological responses, but protected sites started different or followed other local trends? Relabelling real sites cannot answer this cleanly: the reserve and reference stations were not randomly chosen, and two Arroyo Quemado reference stations serve both Campus Point and Naples.

## Design and fixed decisions

- Generate counts on the retained survey-unit design: the actual stations, survey dates, areas, programs, designation years and repeated reference use. A physical survey unit appears once. Use no biological protection term at any level: set the shared response curve, MPA deviations and after-year shock to zero. Keep baseline protected/reference differences, regional and station histories, visit noise and count variation. The `--sim-strict-null` option implements this. Do not use `--no-direct` alone; it leaves MPA response deviations and after-year shocks in the generator.
- Test three source histories separately: ordinary station AR(1); additional station slopes with SD 0.5 log units per decade; and a protected/reference pretrend with mean 0.5 and SD 0.3 log units per decade at before-and-after MPAs. The pretrend continues after designation, so its true protection effect remains zero. The last case tests the stated flat-baseline assumption rather than a correctly specified flat-baseline model.
- Fit each generated data set with the selected count observation model, both response-curve priors and the frozen cohort. For the pretrend history, fit the flat-baseline model and its pretrend sensitivity side by side. Report before-and-after and post-only MPAs separately. Do not select an observation model or prior by the sign or size of the real-data effect.
- First run a one-data-set software smoke test. Then run 20 independent simulations for each taxon and scenario. A simulation is usable only with the previously stated convergence rule (R-hat at most 1.05 and divergences at most 1% of post-warmup draws); report every failed run and do not replace it with a new seed because its result is inconvenient. If fewer than 16 of 20 are usable, report the check as incomplete and repair sampling before interpreting coverage.

## What will count as a result

For each taxon, prior and scenario, report the mean signed error, the share of 90% intervals covering zero, the share excluding zero, interval width and the number usable. For the ordinary-history null, at least 16 of 20 usable intervals should cover zero and at most four should exclude it. These are coarse 20-run checks, not evidence that the real reserve sites were randomized. For station slopes and pretrends, show how much apparent protection the misspecified flat model can create; the pretrend sensitivity should reduce that bias. Report the full distribution even if it fails.

The existing station-label shuffles remain a descriptive stress test. Their randomization *p* values are not a causal significance test because labels are not exchangeable and shared reference memberships were collapsed in that shuffle. No manuscript claim changes on the basis of a smoke run or a single simulation scenario.

## Dependencies

Finish the matched negative-binomial/hurdle count checks and the size diagnostics before launching the full null batch. If the selected count likelihood is hurdle, extend the independent simulator to generate hurdle counts and test both a correctly specified hurdle null and a negative-binomial source alternative. Record the exact staged code and input checksums with each task list. Keep GRIT use below the account limits and leave room for other jobs.

For a hurdle fit, `E10_total` changes latent positive-count intensity, not expected observed density. The observed mean also depends on the zero probability and truncation. Report calibration on the observed-count scale as well as the latent model scale before comparing it with a negative-binomial effect. The independent expected-count arithmetic check is in `code/joint_model/test_hurdle.py`.

## Parallel provisional batch authorized 14 November

Adrian explicitly asked to run independent GRIT checks in parallel even if some must later be repeated. Start the ordinary-history strict-null **density-only** simulations for purple and red urchins under the current negative-binomial count model now. This is a baseline stress test, not completion of the full null gate: the count PPC is still failed, the mass layer is absent, and station-slope/pretrend scenarios remain. Use the exact retained physical survey layout, both curve priors and 20 seeds (101–120) per taxon/prior: 80 fits. Fit each with four separate chains, 1,500 warmup and 1,500 retained draws. Run two short software smokes first; assert true `E10_total=0`, same unit roster and no duplicated shared-reference observations. Report every run, convergence, mean signed error and zero coverage separately by taxon and prior; do not use the direction of the real-data effect to select a model. A result can guide the next model, but it cannot promote the current likelihood or replace the paper.

## Same-seed numerical repair, specified 14 November after inspecting the full batch

All 80 source/result files exist. Twelve fits exceeded the prewritten R-hat 1.05 limit, with no divergent transitions. Repair **all 12 failed seeds**, regardless of their estimated effects, using the same source generator, frozen cohort, curve prior and simulation seed. Keep four separate chains, increase warmup to 3,000 and retained draws to 6,000, and retain the original result alongside the rerun. Do not substitute a new seed or mix old and repaired results for one seed. Verify that each rerun has the same true zero, unit count, station count and simulated source checksum where available. Recompute numerical usability and 90% zero coverage for exactly seeds 101–120 per taxon/prior. This repairs computation only; it does not select a count likelihood or complete station-slope, pretrend, shared-reference or biomass null checks.

## Provisional siting scenarios launched while observation models remain under review

Adrian asked to push the remaining checks forward. Use the already specified station-slope and continuing-pretrend source histories on the same 14,429-unit roster, for both urchins, both curve priors and seeds 101–120. The station-slope source has SD 0.5 log units per decade and is fitted with the current flat-baseline model. The pretrend source has protected-minus-reference mean 0.5 and SD 0.3 log units per decade at before-and-after reserves; fit it once with the flat-baseline model and once with the pretrend sensitivity on the same simulated seed. This is 240 exploratory density-only negative-binomial fits. First run one short software smoke for each fit type and verify the source truth and survey roster. Use four separate chains, 1,500 warmup and 1,500 retained draws for the full batch. Apply the original convergence and coverage reporting rules without replacing failed seeds. A positive apparent effect under the deliberately misspecified flat model is a siting stress-test result, not proof of a protection effect. These runs cannot validate the still-failing count or biomass observation layers.

## Same-seed siting sampler repair, specified 15 November before repair runs

All 240 planned station-slope and continuing-pretrend density-only simulations returned. Fifty-two exceeded the existing R-hat 1.05 limit; none had a divergence. Rerun exactly these 52 seeds with the same simulated source settings, taxon, curve prior, fit variant and retained survey layout. Use four independent chains, 3,000 warmup and 6,000 retained draws per chain. Save each result separately from its original file. Confirm recorded zero truth, taxon, seed, 14,429 survey units and 107 stations match before substituting a repaired result for the same seed. Report any remaining numerical failures and zero coverage in all 12 taxon/prior/scenario cells; do not replace seeds or revise the threshold. This remains an exploratory negative-binomial, density-only stress test, not a biomass or observation-model pass.
