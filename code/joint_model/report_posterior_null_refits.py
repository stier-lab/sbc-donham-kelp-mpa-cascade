"""Audit paired conditional known-zero single-species refits."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--results", type=Path, required=True)
ap.add_argument("--manifest", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--taxa", default="lob,shp,kelp")
ap.add_argument("--omit-station", action="append", default=[],
                help="station omitted from the source and every refit")
a = ap.parse_args()
taxa = tuple(a.taxa.split(","))
a.out.mkdir(parents=True, exist_ok=True)
manifest = pd.read_csv(a.manifest)
assert not manifest.duplicated(["taxon", "chain"]).any()
lookup = {(r.taxon, int(r.chain)): r.source_sha256 for r in manifest.itertuples()}
rows = []
for taxon in taxa:
    for chain in range(4):
        for index in (0, 4, 8, 12, 16):
            for curve, short in (("rw", "rw"), ("piecewise", "pw")):
                path = a.results / f"null_refit_{taxon}_c{chain}_i{index}_{short}.json"
                if not path.exists():
                    continue
                d = json.loads(path.read_text())
                assert d["taxa"] == {taxon: {"lob": "P. interruptus", "shp": "S. pulcher", "kelp": "M. pyrifera"}[taxon]}, path
                assert d["n_units"][taxon] == int(manifest[(manifest.taxon == taxon) & (manifest.chain == chain)].iloc[0].units), path
                assert d["mode"] == "simulate" and d["scenario"] == "nopaths" and not d["paths"], path
                assert d["truth"]["strict_null"] and d["truth"][taxon]["E10_total"] == 0, path
                assert d["null_source_sha256"] == lookup[taxon, chain] == d["truth"]["source_sha256"], path
                assert d["null_index"] == d["truth"]["source_index"] == index, path
                assert d["null_source_family"] == "hurdle" and d["count_obs"] == "hurdle", path
                assert d["curve"] == curve and d["pretrend"] == (taxon != "kelp"), path
                assert d["chains"] == 4 and d["warmup"] == 3000 and d["samples"] == 6000, path
                assert list(d["omit_station"]) == list(a.omit_station) and not d["omit_mpa"], path
                effect = d[f"{taxon}:E10_total"]
                low, high = float(effect["5.0%"]), float(effect["95.0%"])
                depth = max(d["per_chain"]["fraction_at_tree_depth_ceiling"])
                numerical = (d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"] / d.get("thin", 1)
                             and depth < .01)
                rows.append(dict(taxon=taxon, chain=chain, index=index, curve=curve,
                                 usable=numerical, rhat=d["worst_rhat"], divergences=d["divergences"],
                                 max_depth_fraction=depth, effect=effect["mean"], low90=low,
                                 high90=high, width=high-low, covers_zero=low <= 0 <= high,
                                 source_sha256=d["null_source_sha256"]))
df = pd.DataFrame(rows)
df.to_csv(a.out / "posterior_null_refit_detail.csv", index=False)
lines = ["# Conditional known-zero refits", "",
         f"{len(df)} of {40 * len(taxa)} planned four-chain fits returned. Source hashes, physical-unit counts, "
         "zero truth, fitting settings and numerical diagnostics are checked per result.", "",
         "| Taxon | Recovery curve | Numerically usable | Zero within 90% interval | Mean signed effect | Mean interval width |",
         "|---|---|---:|---:|---:|---:|"]
for taxon in taxa:
    for curve in ("rw", "piecewise"):
        part = df[(df.taxon == taxon) & (df.curve == curve)] if len(df) else pd.DataFrame()
        good = part[part.usable] if len(part) else pd.DataFrame()
        if len(good):
            lines.append(f"| {taxon} | {curve} | {len(good)}/20 ({len(part)} returned) | "
                         f"{int(good.covers_zero.sum())}/{len(good)} | {good.effect.mean():+.3f} | "
                         f"{good.width.mean():.3f} |")
        else:
            lines.append(f"| {taxon} | {curve} | 0/20 ({len(part)} returned) | pending | pending | pending |")
lines += ["", "This is a conditional stress test. The source holds nuisance and site histories "
          "from a fit to the observed data while setting its modeled protection term to zero. "
          "It does not reproduce independent site assignment or validate causal identification. "
          "Results from numerically unusable fits remain in the detail CSV and are excluded from "
          "the coverage fractions above. No manuscript result changes follow from this table alone.", ""]
(a.out / "REPORT_posterior_null_refits.md").write_text("\n".join(lines))
print("returned", len(df), "usable", int(df.usable.sum()) if len(df) else 0)
