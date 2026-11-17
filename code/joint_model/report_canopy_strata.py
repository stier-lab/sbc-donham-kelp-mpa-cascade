"""Report the full, source-checked canopy predictive fits by quarter and role."""
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "outputs/joint_model_20261109/validation"
R = ROOT / "outputs/joint_model_20261109/REPORT_canopy_strata.md"
DETAIL = V / "canopy_strata_detail.csv"
FITS = {
    "random walk": V / "canopy_strata/can_spring_rw_ppc.json",
    "independent increments": V / "canopy_strata/can_spring_pw_ppc.json",
}

fits = {name: json.loads(path.read_text()) for name, path in FITS.items() if path.exists()}
rows = []
for curve, fit in fits.items():
    assert set(fit["taxa"]) == {"can"}
    for metric, result in fit["canopy_ppc"]["can"].items():
        observed, lo, hi = (float(result[k]) for k in ("observed", "rep_q05", "rep_q95"))
        rows.append(dict(curve=curve, metric=metric, observed=observed, rep_q05=lo,
                         rep_median=float(result["rep_median"]), rep_q95=hi,
                         outside_90=not lo <= observed <= hi,
                         direction="below" if observed < lo else "above" if observed > hi else "inside"))

df = pd.DataFrame(rows, columns=["curve", "metric", "observed", "rep_q05", "rep_median",
                                 "rep_q95", "outside_90", "direction"])
df.to_csv(DETAIL, index=False)
lines = ["# Canopy prediction by quarter and survey role", "",
         "These fits use the same 18 comparisons and canopy likelihood as the main canopy review. "
         "The extra checks ask whether the model reproduces absent canopy quarters and the tails of positive "
         "canopy density. They were added after the initial fit, so they diagnose mismatch but do not change "
         "the planned pass thresholds.", ""]
if len(fits) < 2:
    lines += [f"Status: **pending full fits ({len(fits)} of 2)**. The short smoke fit is excluded.", ""]
else:
    first, second = (fits[name] for name in FITS)
    a, b = first["canopy_ppc"]["can"], second["canopy_ppc"]["can"]
    assert set(a) == set(b) and len(a) == 28
    for key in a:
        assert abs(float(a[key]["observed"]) - float(b[key]["observed"])) <= 0.00011, key
    lines += ["| Curve | Worst R-hat | Minimum ESS | Divergences | Checks outside 90% range |",
              "|---|---:|---:|---:|---:|"]
    for name, fit in fits.items():
        sub = df[df.curve.eq(name)]
        lines.append(f"| {name} | {fit['worst_rhat']:.3f} | {fit['min_neff']:.0f} | "
                     f"{fit['divergences']} | {int(sub.outside_90.sum())} of {len(sub)} |")
    lines += ["", "| Statistic | Observed | Random walk, replicated 90% range | Independent increments, replicated 90% range |",
              "|---|---:|---:|---:|"]
    for metric in a:
        if metric.startswith("absent_share|") or metric in (
                "positive_log_q05|reference_after", "positive_log_q95|reference_after",
                "positive_log_q05|quarter_1", "positive_log_q95|quarter_1",
                "positive_log_q05|quarter_2", "positive_log_q95|quarter_2"):
            x, y = a[metric], b[metric]
            lines.append(f"| {metric.replace('|', ', ')} | {x['observed']:.3f} | "
                         f"{x['rep_q05']:.3f} to {x['rep_q95']:.3f} | "
                         f"{y['rep_q05']:.3f} to {y['rep_q95']:.3f} |")
    lines += ["", "The full 28-statistic detail is in `validation/canopy_strata_detail.csv`. "
              "Compare any mismatch with the source quarter and pixel-coverage audit before changing the likelihood.", ""]
lines += ["Rebuild with `python3 code/joint_model/report_canopy_strata.py`.", ""]
R.write_text("\n".join(lines))
print(len(fits), "full fits", len(df), "stratum statistics")
