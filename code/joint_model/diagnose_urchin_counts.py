"""Describe the observed urchin counts behind the joint-model count mismatch.

Uses only retained, unique survey units from the integrated review. This is a
data diagnostic, not a refit or a new inclusion rule.

  python3 code/joint_model/diagnose_urchin_counts.py [uses.parquet] [output.csv]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("outputs/integrated_review_20261103/private/supported_measurement_uses.parquet")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("outputs/joint_model_20261109/validation/urchin_count_source_diagnostic.csv")
u = pd.read_parquet(src)
u = u[(u.Resp == "Den") & u.Taxa.isin(["S. purpuratus", "M. franciscanus"])].drop_duplicates(["Taxa", "unit_id"]).copy()
assert u.unit_id.notna().all() and (u.area > 0).all()
u["count"] = u.density * u.area
assert np.isfinite(u["count"]).all() and (u["count"] >= 0).all()
assert np.allclose(u["count"], np.round(u["count"]), atol=1e-6)
rows = []
for (taxon, source), g in u.groupby(["Taxa", "Source"]):
    visit = g.groupby(["site", "date", "zone"]).agg(
        n=("unit_id", "size"), n_zero=("count", lambda x: int((x == 0).sum())),
        max_count=("count", "max"), mean_count=("count", "mean"))
    # PISCO normally has two swath units per site/date/zone; requiring five
    # would erase almost all of its observed within-visit pattern.
    eligible = visit[visit.n >= 2]
    q90 = float(g["count"].quantile(.90))
    mixed = (eligible.n_zero.gt(0) & eligible.max_count.gt(q90))
    rows.append(dict(taxon=taxon, source=source, units=len(g), stations=g.site.nunique(),
                     visits=len(visit), zero_share=float(g["count"].eq(0).mean()),
                     q90_count=q90, q99_count=float(g["count"].quantile(.99)),
                     max_count=float(g["count"].max()), visits_at_least_two=len(eligible),
                     visits_with_zero_and_above_program_q90=int(mixed.sum()),
                     share_mixed=float(mixed.mean()) if len(eligible) else float("nan")))
out.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_csv(out, index=False)
print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.3f}"))
