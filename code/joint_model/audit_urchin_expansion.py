"""Fix F2 step 1 (docs/FIXES_PLAN_20261117.md): do PISCO/VRG urchin counts carry an expansion factor?

If a transect total is a subsampled count multiplied by an expansion factor k, large totals are heaped on multiples
of k. Rule fixed before this script was run: for each k in (2, 3, 4, 5, 6, 10) and each program, take positive counts
of at least 20 (where residues of a smooth count distribution are close to uniform) and compare the share divisible by
k with 1/k. A latent-expansion likelihood is supported for PISCO when, for some k, the PISCO excess over 1/k is at
least 0.05 with a binomial z of at least 4, and the KFM and LTER excess for that k is less than half of PISCO's.
Prints aggregates only (no survey records).

  python3 code/joint_model/audit_urchin_expansion.py uses.parquet out.json
"""
import json
import sys

import numpy as np
import pandas as pd

u = pd.read_parquet(sys.argv[1])
u = u[(u.Resp == "Den") & u.Taxa.isin(["S. purpuratus", "M. franciscanus"])].drop_duplicates(["Taxa", "unit_id"]).copy()
u["count"] = u.density * u.area
assert np.allclose(u["count"], np.round(u["count"]), atol=1e-6)
u["count"] = np.round(u["count"]).astype(int)
KS = (2, 3, 4, 5, 6, 10)
rows = []
for (taxon, src), g in u.groupby(["Taxa", "Source"]):
    for lo, hi in ((20, 10**9), (20, 99), (100, 10**9)):
        y = g["count"][(g["count"] >= lo) & (g["count"] <= hi)].values
        r = dict(taxon=taxon, program=src, count_range=f"{lo}-{hi if hi < 10**9 else 'max'}", n=int(len(y)),
                 units=int(len(g)), area_values=sorted(g.area.round(2).unique().tolist())[:8])
        for k in KS:
            if len(y):
                sh = float((y % k == 0).mean()); se = np.sqrt((1 / k) * (1 - 1 / k) / len(y))
                r[f"k{k}_share"] = round(sh, 4); r[f"k{k}_excess"] = round(sh - 1 / k, 4); r[f"k{k}_z"] = round((sh - 1 / k) / se, 2)
        rows.append(r)
verdict = {}
full = [r for r in rows if r["count_range"] == "20-max"]
for taxon in sorted({r["taxon"] for r in full}):
    p = next((r for r in full if r["taxon"] == taxon and r["program"] == "PISCO"), None)
    others = [r for r in full if r["taxon"] == taxon and r["program"] in ("KFM", "LTER") and r["n"] > 0]
    hits = []
    if p and p["n"]:
        for k in KS:
            ex, z = p[f"k{k}_excess"], p[f"k{k}_z"]
            oth = max([o[f"k{k}_excess"] for o in others] or [0.0])
            if ex >= 0.05 and z >= 4 and oth < ex / 2:
                hits.append(dict(k=k, pisco_excess=ex, pisco_z=z, kfm_lter_max_excess=oth))
    verdict[taxon] = dict(supported=bool(hits), hits=hits)
out = dict(rule="excess >= 0.05, z >= 4, KFM/LTER excess < half (counts >= 20)", rows=rows, verdict=verdict)
open(sys.argv[2], "w").write(json.dumps(out, indent=2) + "\n")
print(pd.DataFrame(rows).drop(columns=["area_values"]).to_string(index=False))
print(json.dumps(verdict, indent=2))
