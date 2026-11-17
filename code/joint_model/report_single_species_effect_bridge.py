"""Summarize model-implied expected-count protection terms on one roster."""

import argparse
import json
from pathlib import Path

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--results", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
rows, details = [], []
for taxon in ("lob", "shp", "kelp"):
    for curve, short in (("rw", "rw"), ("piecewise", "pw")):
        path = a.results / f"effect_bridge_{taxon}_{short}.json"
        if not path.exists():
            continue
        d = json.loads(path.read_text())
        assert d["taxa"] == {taxon: {"lob": "P. interruptus", "shp": "S. pulcher", "kelp": "M. pyrifera"}[taxon]}, path
        assert d["mode"] == "fit" and not d["paths"] and d["count_obs"] == "hurdle", path
        assert d["curve"] == curve and d["pretrend"] == (taxon != "kelp"), path
        assert d["chains"] == 4 and d["warmup"] == 3000 and d["samples"] == 6000, path
        assert not d["omit_mpa"] and not d["omit_station"] and d["evidence"] == "all", path
        x = d["effect_bridge"][taxon]
        assert x["histories"] == len(x["per_history"]) and x["posterior_draws"] == 80, path
        numerical = (d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"]
                     and max(d["per_chain"]["fraction_at_tree_depth_ceiling"]) < .01)
        mean = x["equal_history_mean"]
        rows.append(dict(taxon=taxon, curve=curve, histories=x["histories"],
                         units=d["n_units"][taxon], stations=d["stations"][taxon],
                         numerical=numerical, rhat=d["worst_rhat"], divergences=d["divergences"],
                         mean=mean["mean"], low90=mean["low"], high90=mean["high"]))
        for name, est in x["per_history"].items():
            details.append(dict(taxon=taxon, curve=curve, history=name, mean=est["mean"],
                                low90=est["low"], high90=est["high"]))
df = pd.DataFrame(rows)
for taxon in ("lob", "shp", "kelp"):
    sub = df[df.taxon == taxon] if len(df) else pd.DataFrame()
    if len(sub) == 2:
        assert sub.histories.nunique() == sub.units.nunique() == sub.stations.nunique() == 1
pd.DataFrame(rows).to_csv(a.out / "single_species_effect_bridge.csv", index=False)
pd.DataFrame(details).to_csv(a.out / "single_species_effect_bridge_history.csv", index=False)
lines = ["# Expected-count protection contribution", "",
         f"{len(rows)} of 6 four-chain fits returned. For each posterior draw, the model predicts "
         "the same surveyed physical units twice: with its fitted protection term and with that "
         "term set to zero. The table gives the difference in after-year protected/reference log "
         "levels, averaging the retained comparison histories equally.", "",
         "| Taxon | Recovery curve | Histories | Mean difference [90% interval] | Numerical check |",
         "|---|---|---:|---:|---|"]
for r in rows:
    lines.append(f"| {r['taxon']} | {r['curve']} | {r['histories']} | "
                 f"{r['mean']:+.3f} [{r['low90']:+.3f}, {r['high90']:+.3f}] | "
                 f"{'pass' if r['numerical'] else 'fail'} |")
lines += ["", "This is a model-implied contrast conditional on the fitted site histories. "
          "It cannot establish that the difference was caused by protection, especially at "
          "reserves with no matched pre-protection survey history. Count prediction and "
          "known-zero calibration remain separate readiness checks.", ""]
(a.out / "REPORT_single_species_effect_bridge.md").write_text("\n".join(lines))
print("returned", len(df), "numerically usable", int(df.numerical.sum()) if len(df) else 0)
