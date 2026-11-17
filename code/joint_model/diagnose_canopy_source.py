"""Describe canopy zeros and positive tails in the exact spring model cohort.

This is a source-data diagnostic. It does not choose a new canopy likelihood or
redefine the earlier satellite analysis.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from data_canopy import COHORT


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "outputs/joint_model_20261109/private/canopy_quarterly.parquet"
OUT = ROOT / "outputs/joint_model_20261109/validation/canopy_source_strata.csv"
REPORT = ROOT / "outputs/joint_model_20261109/REPORT_canopy_source_strata.md"

q = pd.read_parquet(SOURCE)
q = q[q.site.isin(COHORT) & q.depth_band.eq("all") & q.quarter.isin((1, 2)) & q.pixels.gt(0)].copy()
q = q[q.pixels_observed >= 0.75 * q.pixels].copy()
q["MPA"] = q.site.map(lambda s: COHORT[s][0])
q["designation"] = q.site.map(lambda s: COHORT[s][1])
q["period"] = np.where(q.year >= q.designation, "after", "before")
q["role"] = np.where(q.group.eq("MPA"), "protected", "reference")
q["coverage"] = q.pixels_observed / q.pixels
q["density"] = q.biomass_kg / (q.pixels_observed * 900)
q["absent"] = q.density.eq(0)
assert q.density.ge(0).all() and q.coverage.between(.75, 1).all()

def describe(d):
    logpos = np.log(d.loc[d.density.gt(0), "density"])
    return pd.Series(dict(n=len(d), absent_share=float(d.absent.mean()),
                          mean_coverage=float(d.coverage.mean()),
                          positive_log_q05=float(logpos.quantile(.05)) if len(logpos) else np.nan,
                          positive_log_q95=float(logpos.quantile(.95)) if len(logpos) else np.nan))

groups = []
for label, keys in (("role_period", ["role", "period"]),
                    ("role_period_quarter", ["role", "period", "quarter"]),
                    ("role_period_coverage", ["role", "period", "coverage_bin"]),
                    ("mpa_role_period", ["MPA", "role", "period"])):
    d = q.copy()
    if "coverage_bin" in keys:
        d["coverage_bin"] = pd.cut(d.coverage, [0.75, .85, .95, 1.0000001],
                                    labels=["75–85%", "85–95%", "95–100%"], include_lowest=True)
    s = d.groupby(keys, observed=True).apply(describe, include_groups=False).reset_index()
    s["stratum"] = label
    groups.append(s)
out = pd.concat(groups, ignore_index=True)
cols = ["stratum", "MPA", "role", "period", "quarter", "coverage_bin", "n", "absent_share",
        "mean_coverage", "positive_log_q05", "positive_log_q95"]
out = out.reindex(columns=cols)
OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
top = out[out.stratum.eq("role_period_quarter")]
lines = ["# Source check for spring Landsat canopy", "",
         "This uses the same 18 comparisons, polygon masks, January–June quarters and 75% pixel-coverage rule as "
         "the spring model. It shows where canopy absence and positive values occur before changing the observation "
         "model. A zero is a covered polygon-quarter with no detected canopy; an uncovered quarter is absent from "
         "the model input.", "",
         "| Role | Period | Quarter | Observations | No canopy | Mean pixels observed | Positive log density, 5th to 95th percentile |",
         "|---|---|---:|---:|---:|---:|---|"]
for r in top.itertuples():
    lines.append(f"| {r.role} | {r.period} | {int(r.quarter)} | {int(r.n)} | {r.absent_share:.1%} | "
                 f"{r.mean_coverage:.1%} | {r.positive_log_q05:.2f} to {r.positive_log_q95:.2f} |")
lines += ["", "The linked CSV also splits observations by pixel coverage and by comparison. These are descriptive "
          "checks; unequal coverage or seasons would need an observation-model test on the same 18 comparisons, "
          "not a change to the cohort.", "", f"Detail: `{OUT.relative_to(ROOT)}`. "
          "Rebuild with `python3 code/joint_model/diagnose_canopy_source.py`.", ""]
REPORT.write_text("\n".join(lines))
print("spring polygon-quarters", len(q), "comparison MPAs", q.MPA.nunique())
