# Canopy polygon-detection trial

The candidate adds a centered polygon detection offset. The retained observations, positive-value likelihood and both curve priors are unchanged. Available full fits are checked against the earlier source-checked fits before comparison.

Status: **2 of 2 full candidate fits available**.

| Curve | Model | R-hat | Minimum effective sample | Divergences | Tree-ceiling fraction by chain | Absent-share misses | Positive-value misses | Polygon-median misses |
|---|---|---:|---:|---:|---|---:|---:|---:|
| rw | original | 1.002 | 1102 | 0 | 0.0%, 0.0%, 0.0%, 0.0% | 1/7 | 21/28 | 8/47 |
| rw | polygon detection | 1.003 | 1075 | 0 | 0.0%, 0.0%, 0.0%, 0.0% | 2/7 | 20/28 | 3/47 |
| pw | original | 1.003 | 997 | 0 | 0.0%, 0.0%, 0.0%, 0.0% | 1/7 | 22/28 | 8/47 |
| pw | polygon detection | 1.005 | 1004 | 0 | 0.0%, 0.0%, 0.0%, 0.0% | 2/7 | 20/28 | 3/47 |

| Curve | Model | Reference-after absent share, observed and 90% range | Positive log-density median, observed and 90% range | Ten-year latent change, mean and 90% interval |
|---|---|---|---|---|
| rw | original | 0.1563; 0.1588–0.1998 | -1.878; -2.173–-2.026 | +0.493 [-0.221, +1.153] |
| rw | polygon detection | 0.1563; 0.1576–0.1986 | -1.878; -2.162–-2.022 | +0.502 [-0.146, +1.160] |
| pw | original | 0.1563; 0.1625–0.2010 | -1.878; -2.163–-2.040 | +0.197 [-0.252, +0.802] |
| pw | polygon detection | 0.1563; 0.1588–0.1960 | -1.878; -2.152–-2.007 | +0.207 [-0.239, +0.779] |

For rw, the polygon detection scale is 0.904 [0.647, 1.129]; absent-share misses: reference_after, quarter_2.

For pw, the polygon detection scale is 0.904 [0.664, 1.146]; absent-share misses: reference_after, quarter_2.

The candidate improves polygon medians but still misses reference-after absence and most positive-value checks. The canopy observation-model gate remains open; its ten-year quantity is diagnostic and is not promoted to the paper.

Plan: `docs/JOINT_MODEL_CANOPY_DIAGNOSTIC_20261113.md`. Rebuild with `python3 code/joint_model/report_canopy_polygon_detection.py`.
