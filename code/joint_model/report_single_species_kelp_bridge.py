"""Compare NB and hurdle kelp expected survey levels on one retained roster."""
import json
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root / "outputs/joint_model_20261109"
val = base / "validation"
bridge = pd.read_csv(val / "bridge_steps.csv")
observed = bridge[(bridge.step.eq("3a")) & bridge.taxon.eq("kelp") & bridge.response.eq("Den")
                  & bridge.what.str.contains("inside against outside, after years", regex=False)
                  & ~bridge.what.str.contains("offset", regex=False)].iloc[0]
rows, detail = [], []
for family in ("nb", "hurdle"):
    path = val / "single_species_kelp_bridge_full" / f"sskelp_bridge_pw_{family}.json"
    if not path.exists():
        continue
    d = json.loads(path.read_text())
    assert d["taxa"] == {"kelp": "M. pyrifera"} and d["n_units"] == {"kelp": 13940}, path
    assert d["stations"] == {"kelp": 107} and d["count_obs"] == family, path
    assert d["curve"] == "piecewise" and not d["pretrend"] and not d["paths"] and d["chains"] == 4, path
    assert d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"] / d.get("thin", 1), path
    level = d["level_bridge"]["kelp"]
    assert level["histories"] == int(observed.histories) == 19, path
    assert level["posterior_draws"] > 0, path
    estimate = level["equal_history_mean"]
    rows.append(dict(family=family, histories=level["histories"], rhat=d["worst_rhat"],
                     divergences=d["divergences"], mean=estimate["mean"],
                     low=estimate["low"], high=estimate["high"]))
    for name, x in level["per_history"].items():
        detail.append(dict(family=family, history=name, mean=x["mean"], low=x["low"], high=x["high"]))

pd.DataFrame(rows, columns=["family", "histories", "rhat", "divergences", "mean", "low", "high"]).to_csv(
    val / "single_species_kelp_bridge_summary.csv", index=False)
pd.DataFrame(detail, columns=["family", "history", "mean", "low", "high"]).to_csv(
    val / "single_species_kelp_bridge_detail.csv", index=False)
lines = ["# Kelp expected levels on the retained surveys", "",
         f"{len(rows)} of 2 piecewise four-chain fits retrieved and checked. Both count families use the same "
         "13,940 physical survey units and 19 histories. Expected counts are expressed as an after-year "
         "protected/reference log ratio, averaging histories equally. The ratio uses the same area, station, "
         "year and reference memberships as the observed survey calculation.", "",
         "| Quantity | Histories | Log protected/reference level |",
         "|---|---:|---:|",
         f"| Observed survey counts | {int(observed.histories)} | {observed['mean']:+.3f} |"]
for x in rows:
    lines.append(f"| {x['family']} expected observed counts | {x['histories']} | "
                 f"{x['mean']:+.3f} [{x['low']:+.3f}, {x['high']:+.3f}] |")
lines.extend(["", "This compares fitted after-year levels on a common scale; it is not a protection effect "
              "or a substitute for before–after identification. The two likelihoods still need observed-count "
              "and held-out checks. The detailed CSV gives each history's expected level.", "",
              "Rebuild: `python3 code/joint_model/report_single_species_kelp_bridge.py`.", ""])
(base / "REPORT_single_species_kelp_bridge.md").write_text("\n".join(lines))
print(f"Checked {len(rows)}/2 bridge fits and {len(detail)} histories")
