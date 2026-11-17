"""Compare the frozen 18-site satellite analysis with the canopy model, without changing either.

  python3 code/joint_model/canopy_bridge.py
"""
import json
from pathlib import Path

import pandas as pd

BASE = Path("outputs/joint_model_20261109")
SOURCE = Path("outputs/satellite_primary_20261101/primary_satellite_effects.csv")
x = pd.read_csv(SOURCE)
assert len(x) == 18 and x.MPA.is_unique and set(x.model) == {"Stable"}
annual = pd.read_csv("outputs/satellite_primary_20261101/annual_input.csv")
assert set(annual.MPA) == set(x.MPA) and not annual.duplicated(["MPA", "year"]).any()
rows = [dict(analysis="Earlier satellite flat baseline", season="Annual maximum", quantity="Average before–after change",
             sites=len(x), observations=len(annual), estimate=float(x.estimate.mean()), low=None, high=None,
             interval="none for equal-site average")]
for season in ("max", "spring"):
    for prior in ("rw", "pw"):
        r = json.loads((BASE / "validation" / "c_fit" / f"can_{season}_{prior}.json").read_text())
        assert set(x.MPA) == set(r["mpas"]["can"]), "the 18-site cohort differs"
        e = r["can:E10_total"]
        rows.append(dict(analysis=f"Canopy model, {prior}", season="Annual maximum" if season == "max" else "January–June",
                         quantity="Change at ten years", sites=len(r["mpas"]["can"]), observations=r["n_units"]["can"],
                         estimate=e["mean"], low=e["5.0%"], high=e["95.0%"], interval="90% posterior"))
d = pd.DataFrame(rows)
(BASE / "validation" / "canopy_bridge.csv").write_text(d.to_csv(index=False))
fmt = lambda z: f"{z:+.2f}"
body = ["# Satellite canopy: same 18 reserves, different quantities", "",
        "The earlier satellite analysis and canopy model use the same 18 MPA comparisons. The table isolates a change in season, model and reported quantity; it does not treat their estimates as interchangeable.", "",
        "| Analysis | Canopy summary | Reported quantity | Estimate (log scale) |",
        "|---|---|---|---:|"]
for row in rows:
    val = fmt(row["estimate"]) if row["low"] is None else f"{fmt(row['estimate'])} [{fmt(row['low'])}, {fmt(row['high'])}]"
    body.append(f"| {row['analysis']} | {row['season']} | {row['quantity']} | {val} |")
body += ["", "The earlier +0.45 is the equal-site mean of 18 separate annual-maximum before–after estimates; it has no pooled uncertainty interval. The canopy model uses polygon observations directly and reports a pooled change at year ten. Its annual-maximum fit gives +0.36 under the trend-carrying curve and +0.10 under the more strongly shrinking curve. Switching to January–June gives +0.49 and +0.20. Both model intervals span zero.", "",
         f"The earlier analysis counts the designation year as before and uses annual maxima; the canopy model counts it as after and models quarters without detected canopy. The annual-maximum model input has {rows[1]['observations']:,} polygon-year observations, while the earlier method has {len(annual):,} paired annual MPA/reference observations. These counts are different units, not extra reserves. The comparison supports separate reporting of satellite canopy and diver kelp. It does not show that one method is correct or explain every difference between their estimates.", ""]
(BASE / "REPORT_canopy_bridge.md").write_text("\n".join(body))
print(d.to_string(index=False))
