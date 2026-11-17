"""Audit matched calendar-year coverage of diver kelp and Landsat spring canopy.

This is a coverage table, not a fitted biological link. It preserves the diver
program, reference role and zone labels instead of pooling unlike measurements.

  python3 code/joint_model/canopy_diver_overlap.py
"""
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from data_canopy import COHORT

O = Path("outputs/joint_model_20261109")
u = pd.read_parquet("outputs/integrated_review_20261103/private/supported_measurement_uses.parquet")
u = u[(u.Taxa == "M. pyrifera") & (u.Resp == "Bio") & u.Source.isin(["KFM", "LTER", "PISCO"])].copy()
u["MPA"] = u.series_id.str.split("|").str[0]
u = u[u.MPA.isin({v[0] for v in COHORT.values()}) & u.biomass.notna()].drop_duplicates(["MPA", "Source", "status", "unit_id"])
u["month"] = pd.to_datetime(u.date).dt.month
q = pd.read_parquet(O / "private" / "canopy_quarterly.parquet")
q = q[(q.depth_band == "all") & q.site.isin(COHORT) & q.quarter.isin([1, 2]) & (q.pixels > 0)]
q = q[q.pixels_observed >= 0.75 * q.pixels].copy()
q["MPA"] = q.site.map(lambda x: COHORT[x][0]); q["status"] = q.group.map(lambda x: "mpa" if x == "MPA" else "reference")
cy = q.groupby(["MPA", "year"]).status.nunique()
can_years = {mpa: set(years[years == 2].index.get_level_values("year")) for mpa, years in cy.groupby(level="MPA")}
rows = []
for (mpa, source), g in u.groupby(["MPA", "Source"]):
    dy = g.groupby("year").status.nunique(); both = set(dy[dy == 2].index)
    overlap = both & can_years.get(mpa, set())
    t = COHORT[next(k for k, v in COHORT.items() if v[0] == mpa)][1]
    rows.append(dict(MPA=mpa, program=source,
                     protected_stations=g.loc[g.status == "mpa", "site"].nunique(),
                     reference_stations=g.loc[g.status == "reference", "site"].nunique(),
                     diver_zones=", ".join(sorted(g.zone.dropna().astype(str).unique())),
                     diver_months=", ".join(map(str, sorted(g.month.dropna().astype(int).unique()))),
                     diver_years_with_both_roles=len(both), spring_canopy_years_with_both_roles=len(can_years.get(mpa, set())),
                     overlapping_years=len(overlap), overlapping_before=sum(y < t for y in overlap),
                     overlapping_after=sum(y >= t for y in overlap),
                     first_overlap=min(overlap) if overlap else None, last_overlap=max(overlap) if overlap else None))
d = pd.DataFrame(rows).sort_values(["MPA", "program"])
path = O / "validation" / "canopy_diver_overlap.csv"; d.to_csv(path, index=False)
body = ["# Diver kelp and spring canopy coverage", "",
        "This table asks which MPA, survey program and calendar years have both protected and reference observations in the diver and Landsat records. It does not assume a diver transect lies inside the satellite mask or that plant, stipe and canopy biomass measure the same response.", "",
        "| MPA | Diver program | Diver stations (protected/reference) | Zone labels | Overlap years (before/after) |",
        "|---|---|---:|---|---:|"]
for r in rows:
    body.append(f"| {r['MPA']} | {r['program']} | {r['protected_stations']}/{r['reference_stations']} | {r['diver_zones']} | {r['overlapping_years']} ({r['overlapping_before']}/{r['overlapping_after']}) |")
body += ["", f"{len(d)} MPA–program rows from {d.MPA.nunique()} distinct MPAs have diver biomass data. All {int((d.overlapping_years > 0).sum())} rows overlap at least one spring canopy year. {int(((d.overlapping_before > 0) & (d.overlapping_after > 0)).sum())} rows from {d.loc[(d.overlapping_before > 0) & (d.overlapping_after > 0), 'MPA'].nunique()} MPAs have overlap on both sides of designation.", "",
         "The source table records categorical diver zones but not comparable physical depths in meters. Diver sites and satellite polygons also have different spatial footprints, and many diver surveys occur after spring. Inspect the map and site metadata before treating an annual association as a matched biological link.", ""]
(O / "REPORT_canopy_diver_overlap.md").write_text("\n".join(body))
print(path, len(d), "rows")
