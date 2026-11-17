# Biomass bridge on the same surveys

A comparison-year enters the biomass bridge only when every counted unit at every protected and reference station has supported biomass. Missing counts also remove that whole comparison-year from the density bridge. Density is recalculated on exactly the biomass-supported years and stations. The table shows paired years summed across histories, so a year surveyed in two programs appears twice. The three values in the CSV are after-protection level, after-minus-before (when three before years exist), and ten times the after-period slope. They are descriptive history-level contrasts, not pooled model estimates or a new primary result.

| Taxon | Histories | Paired density years | Paired biomass years | Missing count units | Missing biomass units | Borrowed-size units |
|---|---:|---:|---:|---:|---:|---:|
| M. franciscanus | 17 | 348 | 116 | 0 | 5010 | 102 |
| M. pyrifera | 19 | 328 | 320 | 0 | 9 | 0 |
| P. interruptus | 5 | 59 | 51 | 0 | 18 | 13 |
| S. pulcher | 19 | 258 | 257 | 7 | 8 | 0 |
| S. purpuratus | 17 | 348 | 110 | 0 | 5212 | 92 |

The supported biomass file includes some calibrated borrowed sizes; the last column counts those units. This bridge cannot establish that donor sizes represent the counted animals. It keeps missing biomass missing and preserves the current researcher exclusions.

Detailed comparisons: `validation/bridge_biomass_same_surveys.csv`. Rebuild with `python3 code/joint_model/bridge_biomass.py`.
