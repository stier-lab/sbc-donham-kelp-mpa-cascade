"""Summarize retained survey-unit counts for the five diver responses.

The kelp count is stored on Bio rows; the other four are on Den rows.
Usage: python3 code/joint_model/audit_single_taxon_counts.py [uses.parquet] [output.csv]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("outputs/integrated_review_20261103/private/supported_measurement_uses.parquet")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("outputs/joint_model_20261109/validation/single_taxon_count_source.csv")
taxa = {"P. interruptus", "S. pulcher", "S. purpuratus", "M. franciscanus", "M. pyrifera"}
u = pd.read_parquet(src)
u = u[u.Taxa.isin(taxa) & (u.Resp.eq("Bio") & u.Taxa.eq("M. pyrifera") |
                             u.Resp.eq("Den") & ~u.Taxa.eq("M. pyrifera")) & u.Source.ne("Landsat") & u.density.notna()]
u = u.drop_duplicates(["Taxa", "unit_id"]).copy()
assert u.unit_id.notna().all() and (u.area > 0).all()
u["count"] = u.density * u.area
assert np.isfinite(u["count"]).all() and (u["count"] >= 0).all()
assert np.allclose(u["count"], np.round(u["count"]), atol=1e-6)
u["zone"] = u.zone.replace({"OUTER MIDDLE": "OUTER", "INMID": "MID", "OUTMID": "OUTER"})
u.loc[~u.zone.isin(["INNER", "MID", "OUTER", "DEEP"]), "zone"] = "none"
rows = []
for (taxon, source), g in u.groupby(["Taxa", "Source"]):
    visit = g.groupby(["site", "date", "zone"]).agg(
        n=("unit_id", "size"), n_zero=("count", lambda x: int((x == 0).sum())),
        max_count=("count", "max"))
    eligible = visit[visit.n >= 2]
    q90 = float(g["count"].quantile(.90))
    mixed = eligible.n_zero.gt(0) & eligible.max_count.gt(q90)
    rows.append(dict(taxon=taxon, source=source, units=len(g), stations=g.site.nunique(),
                     visits=len(visit), zero_share=float(g["count"].eq(0).mean()),
                     q90_count=q90, q99_count=float(g["count"].quantile(.99)),
                     visits_at_least_two=len(eligible),
                     share_mixed=float(mixed.mean()) if len(eligible) else float("nan")))
out.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_csv(out, index=False)
print(f"Wrote {len(rows)} program summaries to {out}")
