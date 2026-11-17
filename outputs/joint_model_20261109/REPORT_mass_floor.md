# PISCO urchin size-floor trial

These paired fits use identical count units, mass groups, held-out station-years, seeds, and recovery-curve priors. The only model change within each pair is a shifted Gamma likelihood for PISCO urchin group means. LTER size groups are omitted from both fits; its density counts remain.

Status: 9/16 full fits available. The first full shifted-Gamma fit failed convergence and size prediction, so the other seven candidate tasks were canceled. No candidate effects are interpretable.

The M7 core uses the original program-level spread and tail checks plus two protected/reference contrasts; the added sample-size strata are shown separately. M7 requires no contrast miss and at most 10% of core checks outside their 90% ranges. This trial uses 50 predictive draws per chain rather than the original M7 plan's 200, so it is an M7-style screen, not a formal M7 pass. M8 requires 85–95% held-out coverage per taxon.

| Taxon | Curve | Holdout | Model | Size-stratum misses | M7 core misses (contrast) | M8 held-out coverage (KFM / PISCO) | R-hat | Tree ceiling max |
|---|---|---:|---|---:|---:|---|---:|---:|
| pur | rw | 101 | gamma | 8/18 | 3/8 (0) | 0.92 (0.90 / 0.95) | 1.004 | 0.0% |
| pur | rw | 101 | gamma_floor | canceled | canceled | canceled | canceled | canceled |
| pur | rw | 102 | gamma | 8/18 | 3/8 (0) | 0.94 (0.94 / 0.94) | 1.004 | 0.0% |
| pur | rw | 102 | gamma_floor | canceled | canceled | canceled | canceled | canceled |
| pur | piecewise | 101 | gamma | 8/18 | 3/8 (0) | 0.93 (0.90 / 0.96) | 1.005 | 0.0% |
| pur | piecewise | 101 | gamma_floor | canceled | canceled | canceled | canceled | canceled |
| pur | piecewise | 102 | gamma | 8/18 | 3/8 (0) | 0.96 (0.97 / 0.96) | 1.006 | 0.0% |
| pur | piecewise | 102 | gamma_floor | canceled | canceled | canceled | canceled | canceled |
| red | rw | 101 | gamma | 7/18 | 3/8 (0) | 0.92 (0.92 / 0.93) | 1.003 | 0.0% |
| red | rw | 101 | gamma_floor | canceled | canceled | canceled | canceled | canceled |
| red | rw | 102 | gamma | 5/18 | 2/8 (0) | 0.93 (0.93 / 0.92) | 1.004 | 0.0% |
| red | rw | 102 | gamma_floor | canceled | canceled | canceled | canceled | canceled |
| red | piecewise | 101 | gamma | 7/18 | 3/8 (0) | 0.93 (0.93 / 0.94) | 1.008 | 1.2% |
| red | piecewise | 101 | gamma_floor | 18/18 | 6/8 (0) | 0.56 (0.96 / 0.00) | 100.570 | 100.0% |
| red | piecewise | 102 | gamma | 7/18 | 3/8 (0) | 0.93 (0.91 / 0.94) | 1.008 | 0.0% |
| red | piecewise | 102 | gamma_floor | canceled | canceled | canceled | canceled | canceled |

## Ten-year model quantities

These are latent log-scale protection contrasts from each provisional fit. They are not validated biomass effects while count and size predictive checks remain open.

| Taxon | Curve | Holdout | Model | Density (90% interval) | Mean mass (90% interval) | Biomass (90% interval) |
|---|---|---:|---|---|---|---|
| pur | rw | 101 | gamma | -0.928 [-1.871, -0.040] | +0.255 [-0.046, +0.571] | -0.673 [-1.627, +0.293] |
| pur | rw | 101 | gamma_floor | canceled | canceled | canceled |
| pur | rw | 102 | gamma | -0.929 [-1.829, +0.006] | +0.208 [-0.102, +0.519] | -0.720 [-1.679, +0.265] |
| pur | rw | 102 | gamma_floor | canceled | canceled | canceled |
| pur | piecewise | 101 | gamma | -0.288 [-1.032, +0.326] | +0.092 [-0.109, +0.335] | -0.196 [-0.921, +0.527] |
| pur | piecewise | 101 | gamma_floor | canceled | canceled | canceled |
| pur | piecewise | 102 | gamma | -0.291 [-1.043, +0.313] | +0.065 [-0.109, +0.304] | -0.226 [-1.006, +0.435] |
| pur | piecewise | 102 | gamma_floor | canceled | canceled | canceled |
| red | rw | 101 | gamma | -0.621 [-1.195, -0.019] | +0.435 [+0.077, +0.760] | -0.186 [-0.838, +0.509] |
| red | rw | 101 | gamma_floor | canceled | canceled | canceled |
| red | rw | 102 | gamma | -0.617 [-1.225, -0.042] | +0.403 [+0.061, +0.739] | -0.214 [-0.904, +0.462] |
| red | rw | 102 | gamma_floor | canceled | canceled | canceled |
| red | piecewise | 101 | gamma | -0.266 [-0.769, +0.200] | +0.222 [-0.067, +0.571] | -0.044 [-0.656, +0.572] |
| red | piecewise | 101 | gamma_floor | invalid fit | invalid fit | invalid fit |
| red | piecewise | 102 | gamma | -0.264 [-0.764, +0.212] | +0.204 [-0.077, +0.525] | -0.060 [-0.669, +0.541] |
| red | piecewise | 102 | gamma_floor | canceled | canceled | canceled |

The completed shifted-Gamma fit used the same red-urchin survey units, stations, mass groups and held-out seed as its original Gamma partner. It missed all 18 size-stratum checks and six of eight core checks; PISCO held-out coverage was zero. R-hat was 100.57, minimum effective sample size was 2, and nearly all transitions reached the depth-11 ceiling. Its apparent ten-year effect is suppressed above because the posterior is unusable. The original Gamma model also fails size prediction, while the negative-binomial urchin count model remains under review. Retain density evidence separately; do not promote urchin biomass from either fit.

Detail: `outputs/joint_model_20261109/validation/mass_floor_trial.csv`. Rebuild with `python3 code/joint_model/report_mass_floor.py`.
