"""Compare NB and hurdle kelp-plant count prediction on identical surveys."""

import argparse
import json
from pathlib import Path

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--hurdle-dir", type=Path, required=True)
ap.add_argument("--nb-dir", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
rows = []
for curve, short in (("rw", "rw"), ("piecewise", "pw")):
    models = (("nb", a.nb_dir / f"sskelp_nolter_ppc_{short}.json"),
              ("hurdle", a.hurdle_dir / f"kelp_plants_hurdle_{short}.json"))
    source = None
    for family, path in models:
        if not path.exists():
            continue
        d = json.loads(path.read_text())
        assert d["taxa"] == {"kelp": "M. pyrifera"} and d["n_units"] == {"kelp": 11660}, path
        assert d["stations"] == {"kelp": 101} and d["count_obs"] == family, path
        assert d["curve"] == curve and d["chains"] == 4 and not d["paths"], path
        assert d["warmup"] == 3000 and d["samples"] == 6000, path
        expected_omit = {"LTER|ABUR", "LTER|GOLB", "LTER|IVEE", "LTER|MOHK", "LTER|AQUE", "LTER|NAPL"}
        assert d["stations_removed"] == {"kelp": 6} and set(d["omit_station"]) == expected_omit, path
        ppc = d["count_ppc"]["kelp"]
        assert len(ppc) == 6 and all("LTER" not in key for key in ppc), path
        observed = {key: value["observed"] for key, value in ppc.items()}
        if source is None:
            source = observed
        else:
            assert observed == source, (curve, "observed count summaries differ across families")
        depth = max(d["per_chain"]["fraction_at_tree_depth_ceiling"])
        numerical = (d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * 4 * d["samples"]
                     and depth < .01)
        for stat, value in ppc.items():
            miss = max(value["rep_q05"] - value["observed"], value["observed"] - value["rep_q95"], 0)
            rows.append(dict(curve=curve, family=family, statistic=stat,
                             observed=value["observed"], low90=value["rep_q05"],
                             high90=value["rep_q95"], outside_by=miss,
                             numerical=numerical, rhat=d["worst_rhat"],
                             divergences=d["divergences"], depth_fraction=depth))
df = pd.DataFrame(rows)
df.to_csv(a.out / "kelp_plants_hurdle_ppc.csv", index=False)
lines = ["# Kelp plant-count likelihood check", "",
         "KFM and PISCO count plants. These fits use the same 11,660 physical survey units and "
         "101 stations; the six LTER stipe stations are excluded by measurement definition. "
         "Both recovery curves were fixed before fitting.", "",
         "| Curve | Count family | Source summaries outside 90% range | Numerical check |",
         "|---|---|---:|---|"]
for curve in ("rw", "piecewise"):
    for family in ("nb", "hurdle"):
        part = df[(df.curve == curve) & (df.family == family)] if len(df) else pd.DataFrame()
        if len(part):
            lines.append(f"| {curve} | {family} | {int((part.outside_by > 0).sum())}/6 | "
                         f"{'pass' if part.numerical.all() else 'fail'} |")
        else:
            lines.append(f"| {curve} | {family} | pending | pending |")
lines += ["", "The detail CSV gives each program's observed statistic and predictive range. "
          "A pass here concerns count prediction only. Held-out prediction, realistic "
          "known-zero calibration and the before–after/post-only distinction remain separate checks. "
          "No effect estimate is selected from this comparison.", ""]
(a.out / "REPORT_kelp_plants_hurdle.md").write_text("\n".join(lines))
print("returned fits", int(len(df)/6))
