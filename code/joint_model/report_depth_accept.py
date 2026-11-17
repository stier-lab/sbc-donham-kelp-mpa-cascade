"""Compare the exploratory lobster target-acceptance trial on one cohort."""
import json
from math import sqrt
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
FOLDER = BASE / "validation/depth_accept"
REPORT = BASE / "REPORT_depth_accept.md"
FILES = {0.95: FOLDER / "depth_lob_pw_a95.json", 0.99: FOLDER / "depth_lob_pw_a99.json"}
fits = {a: json.loads(p.read_text()) for a, p in FILES.items() if p.exists()}
lines = ["# Lobster target-acceptance trial", "",
         "This exploratory pair ran before the depth trial finished. It compares target acceptance "
         "0.95 with 0.99 at depth 10 on the same retained lobster count and size histories. "
         "The completed depth-11 trial subsequently removed ceiling hits without shifting the estimates, "
         "so the acceptance change is not needed for that numerical issue.", "",
         f"Status: **{len(fits)} of 2 full fits available**.", ""]
if len(fits) == 2:
    a, b = fits[0.95], fits[0.99]
    for fit, accept in ((a, 0.95), (b, 0.99)):
        assert fit["taxa"] == {"lob": "P. interruptus"} and fit["curve"] == "piecewise"
        assert fit["count_obs"] == "nb" and fit["seed"] == 1 and fit["depth"] == 10
        assert fit["accept"] == accept and fit["chains"] == 4
        assert fit["warmup"] == 3000 and fit["samples"] == 6000
        assert all("std" in fit[f"lob:{q}"] for q in ("E10_total", "E10_mass", "E10_biomass"))
    assert a["n_units"] == b["n_units"] and a["mpas"] == b["mpas"]
    assert a["mass_data"]["lob"]["n_groups"] == b["mass_data"]["lob"]["n_groups"]
    lines += ["| Acceptance | R-hat | Minimum effective sample | Divergences | Depth-ceiling fractions by chain | Mean leapfrog steps by chain |",
              "|---:|---:|---:|---:|---|---|"]
    for accept, fit in fits.items():
        pc = fit["per_chain"]
        lines.append(f"| {accept:.2f} | {fit['worst_rhat']:.4f} | {fit['min_neff']:.0f} | "
                     f"{fit['divergences']} | {', '.join(f'{x:.1%}' for x in pc['fraction_at_tree_depth_ceiling'])} | "
                     f"{', '.join(map(str, pc['mean_leapfrog_steps']))} |")
    lines += ["", "| Quantity | Mean at 0.95 | Mean at 0.99 | Difference / combined Monte Carlo SE |",
              "|---|---:|---:|---:|"]
    within = True
    for key, label in (("E10_total", "Density"), ("E10_mass", "Mean mass"),
                       ("E10_biomass", "Biomass")):
        x, y = a[f"lob:{key}"], b[f"lob:{key}"]
        mcse = sqrt(x["std"] ** 2 / x["n_eff"] + y["std"] ** 2 / y["n_eff"])
        ratio = abs(x["mean"] - y["mean"]) / mcse
        within = within and ratio <= 3
        lines.append(f"| {label} | {x['mean']:+.3f} | {y['mean']:+.3f} | {ratio:.2f} |")
    ceiling_a = sum(a["per_chain"]["fraction_at_tree_depth_ceiling"])
    ceiling_b = sum(b["per_chain"]["fraction_at_tree_depth_ceiling"])
    numerical = (a["divergences"] == 0 and a["worst_rhat"] <= 1.01 and a["min_neff"] >= 400
                 and ceiling_a < ceiling_b and within)
    lines += ["", f"Numerical repair under the prewritten checks: **{'supported' if numerical else 'not established'}**. "
              "A sampler repair does not validate the count or biomass observation model.", ""]
else:
    lines += ["Do not interpret a partial pair.", ""]
lines += ["Plan: `docs/JOINT_MODEL_TREE_DEPTH_TRIAL_20261113.md`. Rebuild with "
          "`python3 code/joint_model/report_depth_accept.py`.", ""]
REPORT.write_text("\n".join(lines))
print("full fits", len(fits))
