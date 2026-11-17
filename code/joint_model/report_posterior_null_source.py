"""Validate conditional known-zero count sources without exporting synthetic unit data."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from data_multi import build_multi


def statistics(y, p, visit_zone, unaffected, programs, thresholds):
    values = {}
    for pi, program in enumerate(programs):
        mask = unaffected & (p == pi)
        counts = y[mask]
        ids = visit_zone[mask]
        group, inverse = np.unique(ids, return_inverse=True)
        n = np.bincount(inverse, minlength=len(group))
        zeros = np.bincount(inverse, weights=counts == 0, minlength=len(group))
        high = np.zeros(len(group)); np.maximum.at(high, inverse, counts)
        eligible = n >= 2
        values[f"zero_share|{program}"] = float(np.mean(counts == 0))
        values[f"q99_count|{program}"] = float(np.quantile(counts, .99))
        values[f"mixed_visit_share|{program}"] = float(np.mean((zeros[eligible] > 0) &
                                                                (high[eligible] > thresholds[program])))
    return values


ap = argparse.ArgumentParser()
ap.add_argument("--uses", required=True)
ap.add_argument("--source-dir", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--expected-draws", type=int, default=20)
ap.add_argument("--taxa", default="lob,shp,kelp")
ap.add_argument("--omit-station", action="append", default=[],
                help="station omitted from both the source fit and this audit")
a = ap.parse_args()
source_dir, out = Path(a.source_dir), Path(a.out)
out.mkdir(parents=True, exist_ok=True)
summary, detail, manifests = [], [], []
taxa = tuple(a.taxa.split(","))
planned = {}
for taxon in taxa:
    data, edges = build_multi(a.uses, (taxon,), edges=[], omit_stations=a.omit_station)
    assert not edges
    D = data[taxon]
    p = np.asarray(D["unit_prog"], dtype=int)
    cell = np.asarray(D["unit_cell"], dtype=int)
    unaffected = np.asarray(D["grid_after"])[np.asarray(D["t"])[cell], np.asarray(D["s"])[cell]] == 0
    visit_zone = np.asarray(D["v"])[cell] * 8 + np.asarray(D["zone"])[cell]
    observed_y = np.asarray(D["y"])
    # Keep the same source-wide high-count threshold used by count_checks;
    # only the units scored here are restricted to reference/before surveys.
    thresholds = {program: float(np.quantile(observed_y[p == pi], .90))
                  for pi, program in enumerate(D["programs"])}
    observed = statistics(observed_y, p, visit_zone, unaffected, D["programs"], thresholds)
    planned[taxon] = len(observed)
    simulated = {k: [] for k in observed}
    for chain in range(4):
        stem = f"null_source_{taxon}_c{chain}"
        json_file, npz_file = source_dir / f"{stem}.json", source_dir / f"{stem}.npz"
        if not (json_file.exists() and npz_file.exists()):
            continue
        meta = json.loads(json_file.read_text())
        assert meta["ok"] and meta["taxon"] == taxon and meta["n_draws"] == a.expected_draws
        assert meta["null_source_file"] == npz_file.name
        assert list(meta.get("omit_station", [])) == list(a.omit_station), json_file
        digest = hashlib.sha256(npz_file.read_bytes()).hexdigest()
        assert digest == meta["null_source_sha256"]
        assert meta["unaffected_mean_max_difference"] < 1e-5
        with np.load(npz_file, allow_pickle=False) as z:
            assert np.array_equal(z["unit_id"].astype(str), np.asarray(D["unit_id"]).astype(str))
            assert z["counts"].shape == (a.expected_draws, len(observed_y)) and np.issubdtype(z["counts"].dtype, np.integer)
            assert (z["counts"] >= 0).all()
            for i, y in enumerate(z["counts"]):
                stats = statistics(y, p, visit_zone, unaffected, D["programs"], thresholds)
                for key, value in stats.items():
                    simulated[key].append(value)
                    detail.append(dict(taxon=taxon, chain=chain, draw=i, statistic=key, value=value))
        manifests.append(dict(taxon=taxon, chain=chain, source_sha256=digest,
                              source_seed=meta.get("source_seed", 301+chain), draws=a.expected_draws, units=len(observed_y)))
    for key, values in simulated.items():
        if not values:
            continue
        low, median, high = np.quantile(values, [.05, .5, .95])
        obs = observed[key]
        summary.append(dict(taxon=taxon, statistic=key, n_draws=len(values), observed=obs,
                            low=float(low), median=float(median), high=float(high),
                            outside_by=float(max(low-obs, obs-high, 0))))

pd.DataFrame(summary).to_csv(out / "posterior_null_source_summary.csv", index=False)
pd.DataFrame(detail).to_csv(out / "posterior_null_source_draws.csv", index=False)
pd.DataFrame(manifests).to_csv(out / "posterior_null_source_manifest.csv", index=False)
lines = ["# Conditional known-zero source check", "",
         "The generator retains the fitted site and survey structure but sets the modeled protection "
         "contribution to zero. These are checks on reference and pre-protection survey units; "
         "they do not test interval coverage or establish causal identification.", "",
         "| Response | Source summaries | Outside 90% replicated range | Source chains |",
         "|---|---:|---:|---:|"]
table = pd.DataFrame(summary)
for taxon in taxa:
    part = table[table.taxon.eq(taxon)] if not table.empty else pd.DataFrame()
    chains = sum(x["taxon"] == taxon for x in manifests)
    lines.append(f"| {taxon} | {len(part)}/{planned[taxon]} | {int((part.outside_by > 0).sum()) if len(part) else 0} "
                 f"| {chains}/4 |")
lines += ["", "The summary CSV gives every observed statistic and 5th–95th percentile range. "
          f"The draw CSV and manifest identify up to {4 * a.expected_draws} generated histories per taxon when complete. "
          "The source arrays remain on GRIT.", ""]
(out / "REPORT_posterior_null_source.md").write_text("\n".join(lines))
print("source chains", len(manifests), "statistics", len(summary),
      "misses", sum(x["outside_by"] > 0 for x in summary))
