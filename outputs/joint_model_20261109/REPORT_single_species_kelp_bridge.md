# Kelp expected levels on the retained surveys

2 of 2 piecewise four-chain fits retrieved and checked. Both count families use the same 13,940 physical survey units and 19 histories. Expected counts are expressed as an after-year protected/reference log ratio, averaging histories equally. The ratio uses the same area, station, year and reference memberships as the observed survey calculation.

| Quantity | Histories | Log protected/reference level |
|---|---:|---:|
| Observed survey counts | 19 | +0.597 |
| nb expected observed counts | 19 | +0.558 [+0.491, +0.618] |
| hurdle expected observed counts | 19 | +0.495 [+0.432, +0.560] |

This compares fitted after-year levels on a common scale; it is not a protection effect or a substitute for before–after identification. The two likelihoods still need observed-count and held-out checks. The detailed CSV gives each history's expected level.

Rebuild: `python3 code/joint_model/report_single_species_kelp_bridge.py`.
