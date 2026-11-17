"""Count measured urchins below 25 mm in retained source records and model groups.

The original size records may include animals outside the PISCO swath count range.
This audit distinguishes what was measured from what the biomass pool retained.
"""
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code/integrated_review"))
import common as C

TAXA = ["M. franciscanus", "S. purpuratus"]
SRC = {"VRG": "PISCO", "UCSB": "PISCO", "KFM": "KFM"}
s = C.read_tracked(C.DATA / "data/processed/source_build/analysis_sizes.csv")
s["Taxa"] = s.classcode.map(C.TAXA)
s["Source"] = s.campus.map(SRC)
s = s[s.Taxa.isin(TAXA) & s.Source.notna() & s["size"].gt(0) & s["count"].gt(0)].copy()
s = s.loc[~pd.Series([C.blocked(a, b, t) for a, b, t in zip(s.Source, s.site, s.Taxa)], index=s.index)]
rows = []
for (taxon, source), x in s.groupby(["Taxa", "Source"]):
    below = x[x["size"] < 25]
    rows.append(dict(Taxa=taxon, Source=source, source_rows=len(x), measured_animals=float(x["count"].sum()),
                     below25_rows=len(below), below25_animals=float(below["count"].sum()),
                     below25_share=float(below["count"].sum() / x["count"].sum())))

g = pd.read_parquet(ROOT / "outputs/joint_model_20261109/private/mass_groups.parquet")
g = g[g.Taxa.isin(TAXA)]
for row in rows:
    x = g[(g.Taxa == row["Taxa"]) & (g.Source == row["Source"])]
    row["model_groups"] = len(x)
    row["model_group_animals"] = float(x.n.sum())
    expected = row["measured_animals"] - (row["below25_animals"] if row["Source"] == "PISCO" else 0)
    assert abs(row["model_group_animals"] - expected) < 1e-8, row

# LTER delivers size-class group means rather than the individual-size source above.
for taxon, x in g[g.Source == "LTER"].groupby("Taxa"):
    rows.append(dict(Taxa=taxon, Source="LTER", source_rows=None, measured_animals=float(x.n.sum()),
                     below25_rows=None, below25_animals=float((x.n - x.n25).sum()),
                     below25_share=float((x.n - x.n25).sum() / x.n.sum()),
                     model_groups=len(x), model_group_animals=float(x.n.sum())))

out = pd.DataFrame(rows).sort_values(["Taxa", "Source"])
path = ROOT / "outputs/joint_model_20261109/validation/size_threshold_audit.csv"
out.to_csv(path, index=False)
print(out.to_string(index=False))
