"""Report the prewritten lobster depth-10 versus depth-11 numerical check."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
REF = json.loads((V / "m_mass_fit/mm_lob_pw_s1.json").read_text())
REPORT = BASE / "REPORT_depth_trial.md"
NAMES = {10: "depth_lob_pw_d10.json", 11: "depth_lob_pw_d11.json"}
fits = {depth: json.loads((V / "depth_trial" / name).read_text())
        for depth, name in NAMES.items() if (V / "depth_trial" / name).exists()}

lines = ["# Lobster tree-depth diagnostic", "",
         "The same lobster cohort and independent-increment density-plus-mass model are fitted at "
         "tree depths 10 and 11 from one code snapshot. This checks sampler geometry; it does not "
         "validate the count or size likelihood.", "",
         f"Status: **{len(fits)} of 2 full fits available**.", ""]
if len(fits) == 2:
    for depth, d in fits.items():
        assert d["taxa"] == {"lob": "P. interruptus"}
        assert d["curve"] == "piecewise" and d["count_obs"] == "nb"
        assert d["seed"] == 1 and d["depth"] == depth
        assert d["chains"] == 4 and d["warmup"] == 3000 and d["samples"] == 6000
        assert d["n_units"] == REF["n_units"]
        assert d["mpas"] == REF["mpas"]
        assert d["mass_data"]["lob"]["n_groups"] == REF["mass_data"]["lob"]["n_groups"]
    lines += ["| Fit | R-hat | Minimum effective sample | Divergences | Mean leapfrog steps by chain | Fraction at depth ceiling by chain |",
              "|---|---:|---:|---:|---|---|"]
    for name, d in [("original depth 10", REF), ("matched depth 10", fits[10]),
                    ("matched depth 11", fits[11])]:
        pc = d["per_chain"]
        f = pc.get("fraction_at_tree_depth_ceiling")
        lines.append(f"| {name} | {d['worst_rhat']:.4f} | {d['min_neff']:.0f} | {d['divergences']} | "
                     f"{', '.join(map(str, pc['mean_leapfrog_steps']))} | "
                     f"{', '.join(map(str, f)) if f is not None else 'not saved'} |")
    lines += ["", "| Quantity | Original depth 10 | Matched depth 10 | Matched depth 11 |",
              "|---|---|---|---|"]
    for key, label in (("E10_total", "Density"), ("E10_mass", "Mean mass"),
                       ("E10_biomass", "Biomass")):
        values = []
        for d in (REF, fits[10], fits[11]):
            x = d[f"lob:{key}"]
            values.append(f"{x['mean']:+.3f} [{x['5.0%']:+.3f}, {x['95.0%']:+.3f}]")
        lines.append(f"| {label} | " + " | ".join(values) + " |")
    lines += ["", "Compare intervals and sampler behavior together. A numerical improvement does not "
              "repair the biological observation-model checks.", ""]
else:
    lines += ["Do not interpret a partial pair.", ""]
lines += ["Plan: `docs/JOINT_MODEL_TREE_DEPTH_TRIAL_20261113.md`. Rebuild with "
          "`python3 code/joint_model/report_depth_trial.py`.", ""]
REPORT.write_text("\n".join(lines))
print("full fits", len(fits))
