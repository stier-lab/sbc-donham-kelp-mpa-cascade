"""Check observed-count prediction for lobster and sheephead pretrend fits."""
import json
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root / "outputs/joint_model_20261109"
val = base / "validation"
source = pd.read_csv(val / "single_taxon_count_source.csv")
names = {"lob": ("P. interruptus", 11156, 105), "shp": ("S. pulcher", 14257, 141)}
columns = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
rows, detail = [], []

for tag, (name, units, stations) in names.items():
    for curve, short in (("rw", "rw"), ("piecewise", "pw")):
        path = val / "single_species_pretrend_ppc_full" / f"sspretrend_{tag}_{short}.json"
        if not path.exists():
            continue
        d = json.loads(path.read_text())
        assert d["taxa"] == {tag: name} and d["n_units"] == {tag: units}, path
        assert d["stations"] == {tag: stations} and d["count_obs"] == "nb", path
        assert d["curve"] == curve and d["pretrend"] and d["chains"] == 4, path
        assert not d["paths"] and not d.get("mass_data"), path
        stats = d["count_ppc"][tag]
        assert len(stats) == 9, path
        misses = []
        for label, v in stats.items():
            metric, program = label.split("|", 1)
            target = source[(source.taxon == name) & (source.source == program)]
            assert len(target) == 1, (path, label)
            assert abs(v["observed"] - float(target[columns[metric]].iloc[0])) <= .000051, (path, label)
            distance = max(v["rep_q05"] - v["observed"], v["observed"] - v["rep_q95"], 0)
            if distance:
                misses.append(label)
            detail.append(dict(taxon=tag, curve=curve, statistic=label, observed=v["observed"],
                               rep_q05=v["rep_q05"], rep_q95=v["rep_q95"], outside_by=distance))
        depth = d.get("per_chain", {}).get("fraction_at_tree_depth_ceiling", [])
        rows.append(dict(taxon=tag, curve=curve, rhat=d["worst_rhat"], divergences=d["divergences"],
                         depth_fraction=max(depth) if depth else float("nan"), missed=len(misses),
                         missed_labels=", ".join(misses),
                         effect=d[f"{tag}:E10_total"]["mean"],
                         low90=d[f"{tag}:E10_total"]["5.0%"],
                         high90=d[f"{tag}:E10_total"]["95.0%"]))

pd.DataFrame(rows, columns=["taxon", "curve", "rhat", "divergences", "depth_fraction", "missed",
                            "missed_labels", "effect", "low90", "high90"]).to_csv(
    val / "single_species_pretrend_ppc_summary.csv", index=False)
pd.DataFrame(detail, columns=["taxon", "curve", "statistic", "observed", "rep_q05", "rep_q95",
                               "outside_by"]).to_csv(val / "single_species_pretrend_ppc_detail.csv", index=False)
lines = ["# Lobster and sheephead pretrend count prediction", "",
         f"{len(rows)} of 4 four-chain fits retrieved and source-checked on the retained roster.", "",
         "| Response | Curve | R-hat | Divergences | Depth ceiling | Missed checks | E10, mean [90% interval] |",
         "|---|---|---:|---:|---:|---|---|"]
for x in rows:
    lines.append(f"| {x['taxon']} | {x['curve']} | {x['rhat']:.3f} | {x['divergences']} | "
                 f"{x['depth_fraction']:.3f} | {x['missed']}/9: {x['missed_labels'].replace('|', ' / ') or 'none'} | "
                 f"{x['effect']:+.3f} [{x['low90']:+.3f}, {x['high90']:+.3f}] |")
lines.extend(["", "The detailed CSV contains observed and replicated 90% ranges. This tests prediction "
              "of the observed count units under the continuing-pretrend option; it does not establish "
              "reference-site suitability or causal effects.", "",
              "Rebuild: `python3 code/joint_model/report_single_species_pretrend_ppc.py`.", ""])
(base / "REPORT_single_species_pretrend_ppc.md").write_text("\n".join(lines))
print(f"Checked {len(rows)}/4 pretrend fits and {len(detail)} observed statistics")
