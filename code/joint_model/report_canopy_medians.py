"""Source-check and summarize canopy positive-median posterior predictions."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from data_canopy import COHORT


ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "outputs/joint_model_20261109/validation"
FILES = {"random walk": V / "canopy_medians/can_median_rw.json",
         "independent increments": V / "canopy_medians/can_median_pw.json"}
SOURCE = ROOT / "outputs/joint_model_20261109/private/canopy_quarterly.parquet"
DETAIL = V / "canopy_medians_detail.csv"
REPORT = ROOT / "outputs/joint_model_20261109/REPORT_canopy_medians.md"

q = pd.read_parquet(SOURCE)
q = q[q.site.isin(COHORT) & q.depth_band.eq("all") & q.quarter.isin((1, 2)) & q.pixels.gt(0)].copy()
q = q[q.pixels_observed >= 0.75 * q.pixels].copy()
q["MPA"] = q.site.map(lambda s: COHORT[s][0])
q["T"] = q.site.map(lambda s: COHORT[s][1])
q["station"] = q.MPA + "|" + q["group"]
q["role"] = np.where(q["group"].eq("MPA"), "protected", "reference")
q["period"] = np.where(q.year >= q["T"], "after", "before")
q["density"] = q.biomass_kg / (q.pixels_observed * 900.0)
stations = sorted(q.station.unique())
q = q[q.density > 0].copy()
q["log_density"] = np.log(q.density)


def observed_median(stratum):
    if stratum == "all":
        x = q
    elif stratum.startswith("quarter_"):
        x = q[q.quarter.eq(int(stratum.split("_")[1]))]
    elif stratum.startswith("station_"):
        x = q[q.station.eq(stations[int(stratum.split("_")[1])])]
    else:
        role, period = stratum.rsplit("_", 1)
        x = q[q.role.eq(role) & q.period.eq(period)]
    return float(x.log_density.median()), len(x)


fits = {name: json.loads(path.read_text()) for name, path in FILES.items() if path.exists()}
rows = []
for curve, fit in fits.items():
    assert fit["taxa"] == {"can": "Kelp canopy (Landsat)"}
    assert fit["canopy"]["can"]["season"] == "spring"
    for metric, value in fit["canopy_ppc"]["can"].items():
        if not metric.startswith("positive_log_q50|"):
            continue
        stratum = metric.split("|", 1)[1]
        actual, n = observed_median(stratum)
        obs = float(value["observed"])
        assert abs(obs - actual) <= .000051, (curve, metric, obs, actual)
        if stratum.startswith("station_"):
            assert n >= 20
        low, high = float(value["rep_q05"]), float(value["rep_q95"])
        rows.append(dict(curve=curve, stratum=stratum,
                         station=stations[int(stratum.split("_")[1])] if stratum.startswith("station_") else "",
                         positive_quarters=n, observed=obs, rep_q05=low,
                         rep_median=float(value["rep_median"]), rep_q95=high,
                         direction="below" if obs < low else "above" if obs > high else "inside"))

detail = pd.DataFrame(rows, columns=["curve", "stratum", "station", "positive_quarters", "observed",
                                     "rep_q05", "rep_median", "rep_q95", "direction"])
detail.to_csv(DETAIL, index=False)
lines = ["# Canopy positive-density medians", "",
         "The same spring canopy cohort and original likelihood are used here. Observed medians are checked "
         "directly against covered polygon-quarters in the source table. Each polygon row has at least "
         "20 positive quarters. This is a diagnostic, not a new pass threshold.", "",
         f"Status: **{'both full fits available' if len(fits) == 2 else f'{len(fits)} of 2 full fits available'}**.", ""]
if len(fits) == 2:
    assert set(fits["random walk"]["canopy_ppc"]["can"]) == set(fits["independent increments"]["canopy_ppc"]["can"])
    assert all(detail[(detail.curve == name) & detail.stratum.eq("all")].iloc[0].direction == "above"
               for name in fits)
    tail = pd.read_csv(V / "canopy_strata_detail.csv")
    assert all(tail[(tail.curve == name) & tail.metric.isin(("positive_log_q05|all", "positive_log_q95|all"))]
               .direction.eq("below").sum() == 2 for name in fits)
    lines += ["| Curve | R-hat | Minimum effective sample | Divergences | Polygon medians below / inside / above 90% range |",
              "|---|---:|---:|---:|---|"]
    for name, fit in fits.items():
        sub = detail[(detail.curve == name) & detail.stratum.str.startswith("station_")]
        n = sub.direction.value_counts().to_dict()
        lines.append(f"| {name} | {fit['worst_rhat']:.3f} | {fit['min_neff']:.0f} | "
                     f"{fit['divergences']} | {n.get('below', 0)} / {n.get('inside', 0)} / {n.get('above', 0)} |")
    lines += ["", "| Stratum | Observed median | Random-walk 90% range | Independent-increment 90% range |",
              "|---|---:|---:|---:|"]
    a = detail[detail.curve.eq("random walk") & ~detail.stratum.str.startswith("station_")]
    b = detail[detail.curve.eq("independent increments")].set_index("stratum")
    for r in a.itertuples():
        other = b.loc[r.stratum]
        lines.append(f"| {r.stratum} | {r.observed:.3f} | {r.rep_q05:.3f} to {r.rep_q95:.3f} | "
                     f"{other.rep_q05:.3f} to {other.rep_q95:.3f} |")
    lines += ["", "Polygon medians and sample sizes are in the detail CSV. "
              "The overall observed median is above the replicated range under both curve priors. "
              "The earlier check found both the observed fifth and 95th percentiles below their replicated ranges. "
              "A single shift in the positive-value mean cannot explain those opposite directions. "
              "A station detection effect could address absent quarters, but it would not by itself repair the "
              "positive-value distribution. Keep canopy out of the proposed joint pathway until both are checked.", ""]
else:
    lines += ["Do not interpret a partial batch.", ""]
lines += [f"Detail: `{DETAIL.relative_to(ROOT)}`. Rebuild with "
          "`python3 code/joint_model/report_canopy_medians.py`.", ""]
REPORT.write_text("\n".join(lines))
print("fits", len(fits), "source-checked medians", len(detail))
