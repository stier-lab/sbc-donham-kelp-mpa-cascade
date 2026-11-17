"""Descriptive density/biomass bridge on identical supported survey site-years.

Read-only on the paper and source inputs. A site-year enters only if all of its
survey units have supported biomass. Density uses those same units and years.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
U = ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"
V = ROOT / "outputs/joint_model_20261109/validation"
raw = pd.read_parquet(U)
u = raw[(raw.Resp == "Bio") & (raw.Source != "Landsat") & raw.Taxa.isin(
    ["P. interruptus", "S. pulcher", "S. purpuratus", "M. franciscanus", "M. pyrifera"])].copy()
u["MPA"] = u.series_id.str.split("|").str[0]
key = ["MPA", "Taxa", "Source", "site", "status", "year", "MPA_Start"]
assert not u.duplicated(key + ["unit_id"]).any(), "duplicate survey-unit membership"
assert (u.area > 0).all() and (u.density.dropna() >= 0).all()
assert not ((u.density == 0) & u.biomass.isna()).any(), "surveyed zero with missing biomass"
# Animal density on the biomass rows must agree with the independently retained
# density response for the same source unit. Kelp has no separate density row.
ids = ["MPA", "Taxa", "Source", "site", "status", "year", "unit_id"]
d = raw[(raw.Resp == "Den") & raw.Taxa.isin(["P. interruptus", "S. pulcher", "S. purpuratus", "M. franciscanus"])].copy()
d["MPA"] = d.series_id.str.split("|").str[0]
animal = u[u.Taxa != "M. pyrifera"].merge(d[ids + ["area", "density"]], on=ids, how="left", suffixes=("_bio", "_den"), indicator=True)
assert len(animal) == len(u[u.Taxa != "M. pyrifera"]) and (animal._merge == "both").all()
assert np.allclose(animal.area_bio, animal.area_den, equal_nan=True)
assert np.allclose(animal.density_bio, animal.density_den, equal_nan=True)
u["den_total"] = u.density * u.area
u["bio_total"] = u.biomass * u.area
sy = u.groupby(key, as_index=False).agg(units=("unit_id", "size"), missing_count=("density", lambda v: int(v.isna().sum())),
                                       missing_bio=("biomass", lambda v: int(v.isna().sum())),
                                       area=("area", "sum"), count=("den_total", "sum"), mass=("bio_total", "sum"),
                                       borrowed=("size_basis", lambda v: int(v.astype(str).str.startswith("calibrated_").sum())))
sy["density"] = np.where(sy.missing_count == 0, sy["count"] / sy.area, np.nan)
sy["biomass"] = np.where((sy.missing_count == 0) & (sy.missing_bio == 0), sy.mass / sy.area, np.nan)
assert sy.loc[sy.missing_bio > 0, "biomass"].isna().all()


def measures(d, response, offset):
    w = d.groupby(["year", "status"])[response].mean().unstack()
    if not {"mpa", "reference"} <= set(w):
        return {}
    w = w.dropna(subset=["mpa", "reference"])
    if len(w) == 0:
        return {}
    h = pd.DataFrame({"year": w.index.to_numpy(), "ratio": np.log((w.mpa + offset) / (w.reference + offset))})
    T = int(d.MPA_Start.iloc[0])
    before, after = h[h.year < T], h[h.year >= T]
    if len(after) < 3:
        return {}
    out = {"after_level": float(after.ratio.mean())}
    if len(before) >= 3:
        out["after_minus_before"] = float(after.ratio.mean() - before.ratio.mean())
    if after.year.nunique() >= 3:
        x = after.year.to_numpy() - after.year.mean()
        out["after_trend_x10"] = float(10 * np.dot(x, after.ratio - after.ratio.mean()) / np.dot(x, x))
    return out


rows = []
for taxon, tx in sy.groupby("Taxa"):
    positive_den = tx.density[tx.density > 0]
    positive_bio = tx.biomass[tx.biomass > 0]
    if positive_den.empty or positive_bio.empty:
        continue
    den_offset = float(positive_den.min() / 2)
    bio_offset = float(positive_bio.min() / 2)
    for (mpa, source), d in tx.groupby(["MPA", "Source"]):
        # Do not rescue a year by silently dropping a station with missing
        # counts or sizes. Both roles keep their original station set that year.
        count_years = d.groupby("year").missing_count.sum()
        counted = d[d.year.isin(count_years[count_years == 0].index)].copy()
        full = measures(counted, "density", den_offset)
        bio_years = counted.groupby("year").missing_bio.sum()
        supported = counted[counted.year.isin(bio_years[bio_years == 0].index)].copy()
        density_same = measures(supported, "density", den_offset)
        biomass_same = measures(supported, "biomass", bio_offset)
        years_full = counted.groupby(["year", "status"]).size().unstack().dropna().index if {"mpa", "reference"} <= set(counted.status) else []
        years_supported = supported.groupby(["year", "status"]).size().unstack().dropna().index if {"mpa", "reference"} <= set(supported.status) else []
        row = dict(Taxa=taxon, Source=source, MPA=mpa, paired_density_years=len(years_full),
                   paired_biomass_years=len(years_supported), site_years=len(d), complete_biomass_site_years=len(supported),
                   units=int(d.units.sum()), missing_count_units=int(d.missing_count.sum()),
                   missing_biomass_units=int(d.missing_bio.sum()), borrowed_units=int(d.borrowed.sum()))
        for tag, vals in (("density_all", full), ("density_matched", density_same), ("biomass_matched", biomass_same)):
            row.update({f"{tag}_{k}": v for k, v in vals.items()})
        rows.append(row)

out = pd.DataFrame(rows).sort_values(["Taxa", "MPA", "Source"])
out.to_csv(V / "bridge_biomass_same_surveys.csv", index=False)
summary = out.groupby("Taxa", as_index=False).agg(histories=("MPA", "size"), paired_density_years=("paired_density_years", "sum"),
                                                  paired_biomass_years=("paired_biomass_years", "sum"),
                                                  missing_count_units=("missing_count_units", "sum"),
                                                  missing_biomass_units=("missing_biomass_units", "sum"),
                                                  borrowed_units=("borrowed_units", "sum"))
lines = ["# Biomass bridge on the same surveys", "",
         "A comparison-year enters the biomass bridge only when every counted unit at every protected and reference station has supported biomass. Missing counts also remove that whole comparison-year from the density bridge. Density is recalculated on exactly the biomass-supported years and stations. The table shows paired years summed across histories, so a year surveyed in two programs appears twice. The three values in the CSV are after-protection level, after-minus-before (when three before years exist), and ten times the after-period slope. They are descriptive history-level contrasts, not pooled model estimates or a new primary result.", "",
         "| Taxon | Histories | Paired density years | Paired biomass years | Missing count units | Missing biomass units | Borrowed-size units |",
         "|---|---:|---:|---:|---:|---:|---:|"]
for r in summary.itertuples():
    lines.append(f"| {r.Taxa} | {r.histories} | {r.paired_density_years} | {r.paired_biomass_years} | {r.missing_count_units} | {r.missing_biomass_units} | {r.borrowed_units} |")
lines += ["", "The supported biomass file includes some calibrated borrowed sizes; the last column counts those units. This bridge cannot establish that donor sizes represent the counted animals. It keeps missing biomass missing and preserves the current researcher exclusions.", "",
          "Detailed comparisons: `validation/bridge_biomass_same_surveys.csv`. Rebuild with `python3 code/joint_model/bridge_biomass.py`."]
(ROOT / "outputs/joint_model_20261109/REPORT_bridge_biomass.md").write_text("\n".join(lines) + "\n")
print(summary.to_string(index=False))
