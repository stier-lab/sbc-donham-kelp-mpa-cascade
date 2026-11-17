"""Check whether within-visit count dispersion varies with count magnitude.

Uses only retained unique density units. This is a source diagnostic, not a
model fit or an inclusion rule. Paired swaths give noisy group variances, so
the report pools moments across many visit-zone-area groups.
"""
from pathlib import Path
import json

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
src = ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"
out = ROOT / "outputs/joint_model_20261109/validation/urchin_dispersion_by_mean.csv"
u = pd.read_parquet(src)
u = u[(u.Resp == "Den") & u.Taxa.isin(["S. purpuratus", "M. franciscanus"])].drop_duplicates(
    ["Taxa", "unit_id"]).copy()
assert u.unit_id.notna().all() and (u.area > 0).all()
u["zone"] = u.zone.replace({"OUTER MIDDLE": "OUTER", "INMID": "MID", "OUTMID": "OUTER"})
u.loc[~u.zone.isin(["INNER", "MID", "OUTER", "DEEP"]), "zone"] = "none"
u["count"] = np.round(u.density * u.area).astype(int)
assert np.allclose(u["count"], u.density * u.area, atol=1e-6)
g = u.groupby(["Taxa", "Source", "site", "date", "zone", "area"], dropna=False).agg(
    n=("count", "size"), mean=("count", "mean"), variance=("count", "var")).reset_index()
g = g[(g.n >= 2) & (g["mean"] > 0)].copy()
taxon_tag = {"S. purpuratus": "pur", "M. franciscanus": "red"}
programs = ["KFM", "LTER", "PISCO"]  # data.py sorts program labels in this order
fit_dir = ROOT / "outputs/joint_model_20261109/validation/nb_count"
phi = {}
for taxon, tag in taxon_tag.items():
    p = fit_dir / f"nb_count_{tag}_rw_s1.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text())
    inv = d[f"{tag}:inv_sqrt_phi"]["mean"]
    assert len(inv) == len(programs)
    phi.update({(taxon, program): 1 / float(inv[i]) ** 2 for i, program in enumerate(programs)})
g["phi_fit"] = [phi.get((t, p), np.nan) for t, p in zip(g.Taxa, g.Source)]
# Conditional on the total in a visit-zone-area group, independent NB counts
# with a shared mean have a Dirichlet-multinomial split. This expected sample
# variance therefore does not require an estimate of the latent visit mean.
g["expected_variance"] = g["mean"] * (g.n * g["mean"] + g.n * g.phi_fit) / (1 + g.n * g.phi_fit)
g["weight"] = g.n - 1
g["excess"] = g.weight * (g.variance - g["mean"])
g["denom"] = g.weight * g["mean"] ** 2
rows = []
for (taxon, program), x in g.groupby(["Taxa", "Source"]):
    # Bin by group mean to distinguish common low- and high-count surveys.
    x = x.copy(); x["bin"] = pd.qcut(x["mean"].rank(method="first"), q=4, labels=False)
    for band, y in [("all", x), *[(f"quartile {i+1}", b) for i, b in x.groupby("bin")]]:
        excess = float(y.excess.sum()); denom = float(y.denom.sum())
        rows.append(dict(taxon=taxon, program=program, band=band, groups=len(y),
                         units=int(y.n.sum()), median_group_mean=float(y["mean"].median()),
                         mean_min=float(y["mean"].min()), mean_max=float(y["mean"].max()),
                         inverse_phi_moment=excess / denom if denom > 0 else np.nan,
                         fitted_phi=phi.get((taxon, program), np.nan),
                         observed_to_nb_variance=float((y.weight * y.variance).sum() /
                                                       (y.weight * y.expected_variance).sum()),
                         fraction_groups_variance_above_mean=float((y.variance > y["mean"]).mean())))
df = pd.DataFrame(rows)
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)
print(df.to_string(index=False, float_format=lambda z: f"{z:.3f}"))
