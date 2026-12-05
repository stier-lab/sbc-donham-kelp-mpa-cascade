# Environmental layers for the joint model's stations

5 December 2026. Review only. No response data or effect sizes were read or joined; nothing here has been set beside a result. The paper and `code/R/` are unchanged.

## What is here

| File | Content |
|---|---|
| `station_env_all.csv` | 144 rows: 142 diver stations (110 PISCO, 26 KFM, 6 LTER; two Arroyo Quemado PISCO stations are references for both Campus Point and Naples) with every layer below |
| `mpa_env_summary.csv` | 17 MPAs: protected mean, reference mean and protected minus reference for each layer, plus MPA size, age, human gravity, 2014–2016 heatwave exposure |
| `covariate_correlations.csv` | Spearman correlations among the MPA-level candidates |
| `station_env_coverage.csv`, `input_hashes.json` | Non-missing counts per column; source paths and SHA-256 |
| `station_env_covariates.csv`, `station_bathymetry_relief.csv`, `station_substrate_cdfw.csv` | The three build stages |

Rebuild: `python3 code/tools/build_station_env_covariates.py`, then `extract_station_bathymetry.py`, `extract_station_substrate.py`, `summarize_mpa_env.py`.

## Layers and coverage

| Hypothesis | Layer | Source | Stations covered | Status |
|---|---|---|---|---|
| Reef relief | Diver relief classes (0–10 cm, 10 cm–1 m, 1–2 m, >2 m) scored 0–3; substrate shares | PISCO/MLPA UPC, DataONE `MLPA_kelpforest_upc.10` (public, includes VRG) | 97 of 110 PISCO; 0 KFM; 0 LTER | Built |
| Reef relief | Transect depth-profile roughness | SBC LTER, from `sbc-kelp-fish` | 6 of 6 LTER | Built; not on the PISCO scale |
| Reef relief | Slope, rugosity, detrended depth SD within 200 m | NOAA NCEI 1/3 arc-second DEMs (8.5 m cells, 2008–2012) | 135 of 142 | Built; coarse (see limits) |
| Reef extent | Hard-bottom share within 200 m and 500 m | CDFW ds3091 10-m raster (from the state seafloor mapping) | 142 of 142 | Built |
| Temperature | Mean SST and warm-quarter SST, 1984–2021 | Bell et al., EDI `knb-lter-sbc.162`, kelp pixels within 1 km | 142 of 142 | Built |
| Nutrients | Surface nitrate (derived from temperature in the source) | same | 142 of 142 | Built; not separable from SST |
| Productivity | NPP | same | 142 of 142 | Built |
| Waves | Mean quarterly maximum Hs; winter-quarter mean | same (CDIP MOP origin) | 142 of 142 | Built |
| Depth | Station depth range; kelp-pixel depth | `site_decisions.csv`; Bell | 110 (PISCO only); 142 | Built |
| Fishing outside | Distance from each protected station to its MPA boundary | CDFW MPA polygons (Tom Bell delivery) | 54 of 54 protected | Built |
| Fishing outside | Human gravity | Kumagai 2024 patch grid (tracked `per_mpa_kelp_env.csv`) | 17 MPAs | Already held |
| MPA design | Size, age, type | `MPAfeatures_subset.csv`, site metadata | 17 MPAs | Already held |
| Heatwaves | Cumulative intensity 2014–2016 | tracked `per_mpa_mhw_exposure.csv` | 15 of 17 MPAs | Held; **both Point Dume MPAs are missing for 2012–2018** |
| Urchin fishery | Red urchin landings by block | Not held. Lobster landings in `sbc-lobster-fishery` are by port, not block | 0 | Gap |

## Checks

- All 54 protected stations fall inside an MPA polygon and no reference station does. Coordinates and roles agree with the state boundaries.
- Diver relief and DEM slope agree across stations (Spearman 0.65, n = 93). Diver relief and CDFW hard-bottom share do not (0.07, n = 97): the CDFW layer measures how much reef surrounds a station, not how tall it is. Treat them as two different covariates.
- The two new stage tables reproduce on rerun; input hashes are recorded.

## What the layers show before any result is involved

1. **Protected stations sit on higher-relief reef than their references in 13 of 17 MPAs** (median difference 0.23 on the 0–3 scale; PISCO stations only). This is a siting pattern, and it matters most for the MPAs with no before-period data, where the protected-versus-reference contrast cannot be separated from habitat. Hard-bottom share shows no such pattern (8 of 17).
2. **Temperature, nitrate, longitude and latitude are one axis** (SST with nitrate −1.00, with longitude 0.97). Only one of them can be a moderator.
3. **MPA age is tied to that axis and to human pressure.** The 2003 MPAs are the island ones: cooler on average (15.6 vs 16.8 °C) and far from people (gravity 154 vs 8,747). Age correlates −0.60 with SST and −0.71 with gravity, so "older MPAs respond more" and "colder or remoter MPAs respond more" cannot be told apart with 17 MPAs.
4. **Relief and waves trade off** (−0.52): the steep sites are the sheltered Catalina and Santa Cruz ones.
5. Wave exposure is nearly independent of temperature (0.16) and of age (0.00), so it is the cleanest second moderator.

## Limits

- Diver relief is missing for every KFM and LTER station and for 13 PISCO stations (9 at Santa Barbara Island, 4 at South Point). KFM substrate data are not held here.
- The NCEI DEMs are interpolated from sparse soundings in places (some windows are near-planar). They support slope, not fine rugosity. The state's 2-m bathymetry would be the right source; it is held only for four mainland blocks (Box, `SBChannel_bathydata_2m`) and would need a block-by-block USGS/CSUMB download for the islands.
- CDFW describes the 10-m substrate raster as suitable for display, with shallow gaps interpolated; 200-m shares are an index. `mapped_share_*` gives the support.
- Bell values are climatological means over kelp pixels within 1 km, so stations a few hundred metres apart share most of their value. Within-MPA contrasts in SST, nitrate and waves are small by construction.
- Station depth is missing for KFM and LTER.

## Related work found in other projects

- `sbc-lobster-fishery/analyses/landings-environment` (May 2026) already ran moderator regressions on an earlier set of Donham–Stier lobster effect sizes: MPA cohort dominated, and reef-per-boundary-km, reef continuity and percent rocky were null. It holds CDFW MPA overview-sheet percent rock for 11 MPAs and a USGS habitat raster for 4. Its effect sizes predate the current analysis.
- `sbc-oceanography` holds in-situ bottom temperature for about 26 Channel Islands logger sites (2000–2025), MUR and OISST, CDIP and NDBC waves, chlorophyll and upwelling indices. Not extracted here; the logger sites would give bottom rather than surface temperature at the islands.
- `sbc-kelp-metapopulation` logged today that Tom Bell's island wave-model package (367 points, daily Hs 2004–2023) exists on Drive but is not yet downloaded. It would give station-scale waves at the islands, where the Bell product is coarsest.
- `docs/MALAKHOFF_2021_REPLICATION.md` in this repository is a partial reconstruction of Malakhoff and Miller, not cleared for the paper.
- `code/R/16_environmental_moderators.R` (frozen pipeline) already tests per-MPA moderators on the paper's effect sizes; this folder adds station-level values, relief, reef extent and boundary distance.

## First pass: what the layers help predict (exploratory, 5 Dec 2026)

Declared in `docs/MODERATOR_PLAN_DRAFT_20261205.md` before running. `first_pass/moderator_grid.csv` and `.png` hold every slope; `code/tools/explore_env_moderators.R` rebuilds them. Outcomes are the integrated review's per-history recovery slopes (162 histories) and before-after level changes (62), not joint-model effects.

- 139 slopes could be estimated. Four have p < 0.05; about seven are expected by chance. One has q < 0.10.
- That one is lobster density level change against waves, from 6 MPAs; its rank correlation is -0.49 (p = 0.36). Not robust.
- The only pattern with any coherence is waves: kelp biomass recovers more slowly at wavier MPAs (-0.11 log units per year per SD, 95% interval -0.22 to -0.001, 15 MPAs), and purple urchin trends are less negative there (t = 1.7 density, 2.0 biomass). Direction matches the published wave hypothesis; the evidence does not clear chance across the grid.
- SST, diver relief, DEM slope, hard-bottom share, MPA area, gravity, cohort, boundary distance and the protected-minus-reference relief difference predict nothing consistent. Sheephead rows are flat for every moderator (all |t| <= 1.1 for recovery slope).
- Reading: with 5 to 17 MPAs per response, this pass could only have detected large moderator effects. It does not show the layers are irrelevant; it shows they do not explain much of the between-MPA variation in these per-history estimates.
