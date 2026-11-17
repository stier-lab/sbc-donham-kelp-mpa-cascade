# Lobster and sheephead pretrend count prediction

4 of 4 four-chain fits retrieved and source-checked on the retained roster.

| Response | Curve | R-hat | Divergences | Depth ceiling | Missed checks | E10, mean [90% interval] |
|---|---|---:|---:|---:|---|---|
| lob | rw | 1.002 | 0 | 0.000 | 3/9: mixed_visit_share / KFM, zero_share / LTER, q99_count / PISCO | +1.262 [+0.506, +1.987] |
| lob | piecewise | 1.002 | 0 | 0.000 | 2/9: mixed_visit_share / KFM, q99_count / PISCO | +1.294 [+0.518, +2.091] |
| shp | rw | 1.002 | 0 | 0.000 | 2/9: zero_share / PISCO, mixed_visit_share / PISCO | +0.319 [-0.065, +0.690] |
| shp | piecewise | 1.003 | 0 | 0.000 | 3/9: zero_share / PISCO, q99_count / PISCO, mixed_visit_share / PISCO | +0.206 [-0.093, +0.525] |

The detailed CSV contains observed and replicated 90% ranges. This tests prediction of the observed count units under the continuing-pretrend option; it does not establish reference-site suitability or causal effects.

Rebuild: `python3 code/joint_model/report_single_species_pretrend_ppc.py`.
