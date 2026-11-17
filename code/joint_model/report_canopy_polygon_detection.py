"""Compare the prewritten polygon-detection trial with the original canopy fit."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
REPORT = BASE / "REPORT_canopy_polygon_detection.md"
F = {
    "rw": (V / "canopy_medians/can_median_rw.json", V / "canopy_polygon_detection/can_det_rw.json"),
    "pw": (V / "canopy_medians/can_median_pw.json", V / "canopy_polygon_detection/can_det_pw.json"),
}
rows = []
complete = True
for curve, (old_file, new_file) in F.items():
    old = json.loads(old_file.read_text())
    if not new_file.exists():
        complete = False
        continue
    new = json.loads(new_file.read_text())
    assert new["canopy_polygon_detection"] is True and new["taxa"] == old["taxa"]
    assert new["curve"] == old["curve"] and new["seed"] == old["seed"]
    assert new["n_units"] == old["n_units"] and new["stations"] == old["stations"]
    assert new["canopy"] == old["canopy"] and new["mpas"] == old["mpas"]
    assert new["chains"] == 4 and new["warmup"] == 3000 and new["samples"] == 6000
    orig, trial = old["canopy_ppc"]["can"], new["canopy_ppc"]["can"]
    assert set(orig) == set(trial)
    assert all(orig[k]["observed"] == trial[k]["observed"] for k in orig)
    for name, fit in (("original", old), ("polygon detection", new)):
        ppc = fit["canopy_ppc"]["can"]
        miss = lambda keys: sum(not ppc[k]["rep_q05"] <= ppc[k]["observed"] <= ppc[k]["rep_q95"] for k in keys)
        absence = [k for k in ppc if k.startswith("absent_share|")]
        positive = [k for k in ppc if k.startswith("positive_log_") and not k.startswith("positive_log_q50|station_")]
        polygon = [k for k in ppc if k.startswith("positive_log_q50|station_")]
        rows.append((curve, name, fit, miss(absence), miss(positive), miss(polygon), len(absence), len(positive), len(polygon)))

lines = ["# Canopy polygon-detection trial", "",
         "The candidate adds a centered polygon detection offset. The retained observations, positive-value "
         "likelihood and both curve priors are unchanged. Available full fits are checked against the earlier "
         "source-checked fits before comparison.", "",
         f"Status: **{sum((p[1].exists() for p in F.values()))} of 2 full candidate fits available**.", ""]
if complete:
    lines += ["| Curve | Model | R-hat | Minimum effective sample | Divergences | Tree-ceiling fraction by chain | Absent-share misses | Positive-value misses | Polygon-median misses |",
              "|---|---|---:|---:|---:|---|---:|---:|---:|"]
    for curve, name, fit, absence, positive, polygon, na, np, ng in rows:
        ceiling = fit["per_chain"].get("fraction_at_tree_depth_ceiling")
        lines.append(f"| {curve} | {name} | {fit['worst_rhat']:.3f} | {fit['min_neff']:.0f} | "
                     f"{fit['divergences']} | {', '.join(f'{x:.1%}' for x in ceiling) if ceiling else 'not saved'} | "
                     f"{absence}/{na} | {positive}/{np} | {polygon}/{ng} |")
    lines += ["", "| Curve | Model | Reference-after absent share, observed and 90% range | Positive log-density median, observed and 90% range | Ten-year latent change, mean and 90% interval |",
              "|---|---|---|---|---|"]
    for curve, name, fit, *_ in rows:
        p = fit["canopy_ppc"]["can"]
        a, m = p["absent_share|reference_after"], p["positive_log_q50|all"]
        e = fit["can:E10_total"]
        lines.append(f"| {curve} | {name} | {a['observed']:.4f}; {a['rep_q05']:.4f}–{a['rep_q95']:.4f} | "
                     f"{m['observed']:.3f}; {m['rep_q05']:.3f}–{m['rep_q95']:.3f} | "
                     f"{e['mean']:+.3f} [{e['5.0%']:+.3f}, {e['95.0%']:+.3f}] |")
    for curve, (_, path) in F.items():
        fit = json.loads(path.read_text())
        ppc = fit["canopy_ppc"]["can"]
        misses = [k.split("|", 1)[1] for k, x in ppc.items()
                  if k.startswith("absent_share|") and not x["rep_q05"] <= x["observed"] <= x["rep_q95"]]
        scale = fit["can:c_sigma_det_poly"]
        lines.append(f"\nFor {curve}, the polygon detection scale is {scale['mean']:.3f} "
                     f"[{scale['5.0%']:.3f}, {scale['95.0%']:.3f}]; absent-share misses: "
                     f"{', '.join(misses) or 'none'}.")
    lines += ["", "The candidate improves polygon medians but still misses reference-after absence and most "
              "positive-value checks. The canopy observation-model gate remains open; its ten-year quantity "
              "is diagnostic and is not promoted to the paper.", ""]
else:
    lines += ["Do not interpret a partial pair.", ""]
lines += ["Plan: `docs/JOINT_MODEL_CANOPY_DIAGNOSTIC_20261113.md`. Rebuild with "
          "`python3 code/joint_model/report_canopy_polygon_detection.py`.", ""]
REPORT.write_text("\n".join(lines))
print("candidate fits", sum((p[1].exists() for p in F.values())))
