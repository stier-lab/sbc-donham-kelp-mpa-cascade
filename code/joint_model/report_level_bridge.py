"""Compare model expected protected/reference levels with the Table 2 bridge."""
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "outputs/joint_model_20261109/validation"
REPORT = ROOT / "outputs/joint_model_20261109/REPORT_level_bridge.md"
DETAIL = V / "level_bridge_sheephead.csv"
FILES = {"random walk": V / "level_full/level_shp_rw.json",
         "independent increments": V / "level_full/level_shp_pw.json"}
fit = {name: json.loads(path.read_text()) for name, path in FILES.items() if path.exists()}
bridge = pd.read_csv(V / "bridge_steps.csv")
paper = bridge[(bridge.step.eq("0")) & bridge.taxon.eq("shp") & bridge.response.eq("Den")].iloc[0]
survey = bridge[(bridge.step.eq("3a")) & bridge.taxon.eq("shp") & bridge.response.eq("Den")
                & bridge.what.str.contains("inside against outside, after years", regex=False)].iloc[0]
rows = []
for name, result in fit.items():
    assert result["count_obs"] == "nb" and result["taxa"] == {"shp": "S. pulcher"}, result["taxa"]
    level = result["level_bridge"]["shp"]
    assert level["histories"] == int(survey.histories) == 24
    for history, v in level["per_history"].items():
        rows.append(dict(curve=name, history=history, mean=v["mean"], low=v["low"], high=v["high"]))
pd.DataFrame(rows, columns=["curve", "history", "mean", "low", "high"]).to_csv(DETAIL, index=False)
lines = ["# Sheephead: model expected levels and Table 2", "",
         "This check compares three different summaries. The model expected-level row uses the same 24 retained "
         "comparison histories and after years as the observed survey row. The paper's Table 2 uses 20 histories "
         "and a multilevel model. None of these inside/outside levels is the protection-caused change at ten years.", "",
         "| Quantity | Histories | Log contrast |",
         "|---|---:|---:|",
         f"| Paper Table 2, multilevel mixture of contrasts | {int(paper.histories)} | {paper.random_effects:+.3f} (SE {paper.se:.3f}) |",
         f"| Retained survey after-year inside/outside level, simple mean | {int(survey.histories)} | {survey['mean']:+.3f} |"]
for name in FILES:
    if name not in fit:
        lines.append(f"| Model expected after-year inside/outside level, {name} | pending | — |")
        continue
    result = fit[name]; level = result["level_bridge"]["shp"]; value = level["equal_history_mean"]
    lines.append(f"| Model expected after-year inside/outside level, {name} | {level['histories']} | "
                 f"{value['mean']:+.3f} [{value['low']:+.3f}, {value['high']:+.3f}] |")
checks = [f"{name}: R-hat {result['worst_rhat']:.3f}, minimum effective sample "
          f"{result['min_neff']:.0f}, divergences {result['divergences']}"
          for name, result in fit.items()]
lines += ["", "Status: **" + ("both fits available" if len(fit) == 2 else "pending full fits") + "**. "
          + ("Convergence: " + "; ".join(checks) + ". " if checks else "")
          + "Check count predictions before interpreting the model rows. The model rows "
          "smooth observed counts using the original negative-binomial likelihood. Shared physical references are "
          "used in both comparison memberships but enter the likelihood only once.", "",
          f"Per-history estimates: `{DETAIL.relative_to(ROOT)}`.", ""]
REPORT.write_text("\n".join(lines))
print(len(fit), "full fits", len(rows), "history rows")
