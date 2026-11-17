"""Summarize single-species count and known-zero fits; tolerate pending jobs.

Run after fetching GRIT JSON into validation/single_species_count_full and
validation/single_species_null_full. This never selects an observation model.
"""
import json
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root / "outputs/joint_model_20261109"
val = base / "validation"
src = pd.read_csv(val / "single_taxon_count_source.csv")
names = {"lob": "P. interruptus", "shp": "S. pulcher", "kelp": "M. pyrifera"}
units = {"lob": 11156, "shp": 14257, "kelp": 13940}
stations = {"lob": 105, "shp": 141, "kelp": 107}
columns = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
count_details = []


def read_count(tag, curve, short):
    path = val / "single_species_count_full" / f"sscount_{tag}_{short}.json"
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    assert d["taxa"] == {tag: names[tag]} and d["n_units"][tag] == units[tag], path
    assert d["stations"][tag] == stations[tag], path
    assert d["curve"] == curve and d["count_obs"] == "nb" and d["chains"] == 4, path
    assert not d.get("mass_data") and not d["pretrend"] and not d["paths"], path
    stats = d["count_ppc"][tag]
    assert len(stats) == 9, (path, len(stats))
    misses = []
    for label, v in stats.items():
        metric, program = label.split("|", 1)
        target = src[(src.taxon == names[tag]) & (src.source == program)]
        assert len(target) == 1, (path, label)
        assert abs(v["observed"] - float(target[columns[metric]].iloc[0])) <= .000051, (path, label)
        distance = max(v["rep_q05"] - v["observed"], v["observed"] - v["rep_q95"], 0)
        count_details.append(dict(taxon=tag, curve=curve, statistic=label, observed=v["observed"],
                                  rep_q05=v["rep_q05"], rep_q95=v["rep_q95"], outside_by=distance))
        if distance > 0:
            misses.append(label)
    depth = d.get("per_chain", {}).get("fraction_at_tree_depth_ceiling", [])
    return dict(taxon=tag, curve=curve, rhat=d["worst_rhat"], min_eff=d["min_neff"],
                divergences=d["divergences"], max_depth_fraction=max(depth) if depth else float("nan"),
                missed=len(misses), missed_labels=", ".join(misses),
                effect=d[f"{tag}:E10_total"]["mean"],
                low90=d[f"{tag}:E10_total"]["5.0%"], high90=d[f"{tag}:E10_total"]["95.0%"])


count = [x for tag in names for curve, short in (("rw", "rw"), ("piecewise", "pw"))
         if (x := read_count(tag, curve, short)) is not None]
count_df = pd.DataFrame(count, columns=["taxon", "curve", "rhat", "min_eff", "divergences",
                                        "max_depth_fraction", "missed", "missed_labels", "effect", "low90", "high90"])
count_df.to_csv(val / "single_species_count_summary.csv", index=False)
pd.DataFrame(count_details, columns=["taxon", "curve", "statistic", "observed", "rep_q05",
                                     "rep_q95", "outside_by"]).to_csv(val / "single_species_count_detail.csv", index=False)
lines = ["# Single-species observed-count checks", "", f"{len(count)} of 6 full fits retrieved and source-checked.", "",
         "| Response | Curve | R-hat | Divergences | Max tree-depth fraction | Observed checks outside 90% range | Missed checks |",
         "|---|---|---:|---:|---:|---:|---|"]
for x in count:
    lines.append(f"| {x['taxon']} | {x['curve']} | {x['rhat']:.3f} | {x['divergences']} | "
                 f"{x['max_depth_fraction']:.3f} | {x['missed']}/9 | {x['missed_labels'].replace('|', ' / ') or 'none'} |")
lines += ["", "## Statistics outside the fitted range", "",
          "| Response | Curve | Statistic | Observed | Replicated 90% range | Outside by |",
          "|---|---|---|---:|---|---:|"]
for x in count_details:
    if x["outside_by"] > 0:
        lines.append(f"| {x['taxon']} | {x['curve']} | {x['statistic'].replace('|', ' / ')} | {x['observed']:.4g} | "
                     f"[{x['rep_q05']:.4g}, {x['rep_q95']:.4g}] | {x['outside_by']:.4g} |")
lines += ["", "These are density-only negative-binomial fits on the current retained roster. "
          "A four-chain fit that predicts observed counts still needs siting and pretrend calibration. "
          "The short software smokes are excluded from this report.", ""]
(base / "REPORT_single_species_count.md").write_text("\n".join(lines))


source_truth = {}


def read_null(tag, curve, short, seed, variant):
    path = val / "single_species_null_full" / f"ssnull_{tag}_{short}_s{seed}_{variant}.json"
    if not path.exists():
        return None
    original = json.loads(path.read_text())
    repair_path = val / "single_species_null_repair" / (path.stem + "_repair.json")
    repaired = json.loads(repair_path.read_text()) if repair_path.exists() else None
    if repaired is not None:
        for key in ("truth", "taxa", "n_units", "stations", "curve", "seed", "pretrend", "scenario", "paths", "chains"):
            assert repaired[key] == original[key], (repair_path, key, "repair changed simulated source or roster")
        assert repaired["warmup"] == 3000 and repaired["samples"] == 3000 and repaired["depth"] == 12, repair_path
    d = repaired if repaired is not None else original
    assert d["taxa"] == {tag: names[tag]} and d["n_units"][tag] == units[tag], path
    assert d["stations"][tag] == stations[tag], path
    assert d["curve"] == curve and d["seed"] == seed and d["chains"] == 4, path
    assert d["truth"]["strict_null"] and d["truth"][tag]["E10_total"] == 0, path
    assert d["truth"]["pretrend"] == [.5, .3] and d["pretrend"] == (variant == "pretrend"), path
    assert d["scenario"] == "nopaths" and not d["paths"], path
    key = (tag, curve, seed)
    if key in source_truth:
        assert d["truth"] == source_truth[key], (path, "paired fits changed simulated source")
    else:
        source_truth[key] = d["truth"]
    eff = d[f"{tag}:E10_total"]
    return dict(taxon=tag, curve=curve, seed=seed, variant=variant,
                attempt="repair" if repaired is not None else "original",
                usable=d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"] / d.get("thin", 1),
                rhat=d["worst_rhat"], divergences=d["divergences"],
                effect=eff["mean"], low90=eff["5.0%"], high90=eff["95.0%"],
                covers_zero=eff["5.0%"] <= 0 <= eff["95.0%"])


null = [x for tag in names for curve, short in (("rw", "rw"), ("piecewise", "piecewise"))
        for seed in range(101, 121) for variant in ("flat", "pretrend")
        if (x := read_null(tag, curve, short, seed, variant)) is not None]
df = pd.DataFrame(null, columns=["taxon", "curve", "seed", "variant", "attempt", "usable", "rhat",
                                  "divergences", "effect", "low90", "high90", "covers_zero"])
df.to_csv(val / "single_species_null_summary.csv", index=False)
lines = ["# Single-species known-zero pretrend check", "", f"{len(df)} of 240 full fits retrieved. "
         "The simulated protection effect is zero; protected sites have a continuing pretrend.", "",
         "| Response | Curve | Fit | Usable / 20 | 90% intervals covering zero | Mean fitted effect |",
         "|---|---|---|---:|---:|---:|"]
for tag in names:
    for curve in ("rw", "piecewise"):
        for variant in ("flat", "pretrend"):
            seen = df[(df.taxon == tag) & (df.curve == curve) & (df.variant == variant)]
            good = df[(df.taxon == tag) & (df.curve == curve) & (df.variant == variant) & df.usable]
            if len(seen) < 20 or len(good) < 16:
                lines.append(f"| {tag} | {curve} | {variant} | {len(good)}/20 "
                             f"({len(seen)} returned) | pending | pending |")
            else:
                lines.append(f"| {tag} | {curve} | {variant} | {len(good)}/20 | "
                             f"{int(good.covers_zero.sum())}/{len(good)} | {good.effect.mean():+.3f} |")
lines += ["", "## Same-seed flat and pretrend comparison", "",
          "| Response | Curve | Usable pairs / 20 | Flat zero coverage | Pretrend zero coverage | Mean effect, flat / pretrend |",
          "|---|---|---:|---:|---:|---|"]
for tag in names:
    for curve in ("rw", "piecewise"):
        a = df[(df.taxon == tag) & (df.curve == curve) & (df.variant == "flat")]
        b = df[(df.taxon == tag) & (df.curve == curve) & (df.variant == "pretrend")]
        paired = a.merge(b, on="seed", suffixes=("_flat", "_pre"))
        good = paired[paired.usable_flat & paired.usable_pre] if len(paired) else paired
        if len(paired) < 20 or len(good) < 16:
            lines.append(f"| {tag} | {curve} | {len(good)}/20 ({len(paired)} returned) | pending | pending | pending |")
        else:
            lines.append(f"| {tag} | {curve} | {len(good)}/20 | "
                         f"{int(good.covers_zero_flat.sum())}/{len(good)} | "
                         f"{int(good.covers_zero_pre.sum())}/{len(good)} | "
                         f"{good.effect_flat.mean():+.3f} / {good.effect_pre.mean():+.3f} |")
lines += ["", "Only complete cells with at least 16 numerically usable runs can be interpreted. "
          "These fits assume the current negative-binomial count likelihood; a source-data mismatch "
          "would require repeating the check. Numerical repairs retain the same simulated seed and truth "
          "and use longer warmup, more draws and tree depth 12; the attempt is marked in the CSV. "
          "No smoke fit enters this table.", ""]
(base / "REPORT_single_species_null.md").write_text("\n".join(lines))


dume_rows = []
for tag in ("lob", "shp"):
    for curve, short in (("rw", "rw"), ("piecewise", "pw")):
        for variant in ("all", "omit"):
            path = val / "single_species_dume_full" / f"ssdume_{tag}_{short}_{variant}.json"
            if not path.exists():
                continue
            d = json.loads(path.read_text())
            expected_units = {"lob": (11156, 10961), "shp": (14257, 14015)}[tag][variant == "omit"]
            expected_stations = {"lob": (105, 94), "shp": (141, 131)}[tag][variant == "omit"]
            assert d["taxa"] == {tag: names[tag]} and d["n_units"][tag] == expected_units, path
            assert d["stations"][tag] == expected_stations and d["curve"] == curve, path
            assert d["chains"] == 4 and d["pretrend"] and d["count_obs"] == "nb" and not d["paths"], path
            assert d["omit_mpa"] == (["Point Dume SMCA", "Point Dume SMR"] if variant == "omit" else []), path
            eff = d[f"{tag}:E10_total"]
            dume_rows.append(dict(taxon=tag, curve=curve, variant=variant, units=expected_units,
                                  rhat=d["worst_rhat"], divergences=d["divergences"],
                                  effect=eff["mean"], low90=eff["5.0%"], high90=eff["95.0%"]))
dume = pd.DataFrame(dume_rows, columns=["taxon", "curve", "variant", "units", "rhat", "divergences",
                                       "effect", "low90", "high90"])
dume.to_csv(val / "single_species_dume_summary.csv", index=False)
lines = ["# Point Dume influence in single-species density fits", "",
         f"{len(dume)} of 8 four-chain fits retrieved and roster-checked. "
         "Both paired models use the pretrend option and the original negative-binomial count likelihood.", "",
         "| Response | Curve | Full-cohort effect [90% interval] | Without both Dume reserves [90% interval] |",
         "|---|---|---|---|"]
for tag in ("lob", "shp"):
    for curve in ("rw", "piecewise"):
        a = dume[(dume.taxon == tag) & (dume.curve == curve) & (dume.variant == "all")]
        b = dume[(dume.taxon == tag) & (dume.curve == curve) & (dume.variant == "omit")]
        fmt = lambda x: f"{x.effect:+.3f} [{x.low90:+.3f}, {x.high90:+.3f}]" if x.rhat <= 1.05 and x.divergences == 0 else "numerical check failed"
        lines.append(f"| {tag} | {curve} | {fmt(a.iloc[0]) if len(a) else 'pending'} | "
                     f"{fmt(b.iloc[0]) if len(b) else 'pending'} |")
lines += ["", "This is a leave-two-reserves-out sensitivity, not a replacement reference assignment. "
          "It cannot establish whether either Point Dume reference is ecologically comparable. "
          "Interpret the contrast only if the count likelihood predicts the observed surveys adequately.", ""]
(base / "REPORT_single_species_dume.md").write_text("\n".join(lines))

kelp_units = []
for curve, short in (("rw", "rw"), ("piecewise", "pw")):
    path = val / "single_species_kelp_units_full" / f"sskelp_nolter_{short}.json"
    if not path.exists():
        continue
    d = json.loads(path.read_text())
    assert d["taxa"] == {"kelp": names["kelp"]} and d["n_units"]["kelp"] == 11660, path
    assert d["stations"]["kelp"] == 101 and d["curve"] == curve, path
    assert d["chains"] == 4 and not d["pretrend"] and d["count_obs"] == "nb", path
    assert d["omit_station"] == ["LTER|ABUR", "LTER|GOLB", "LTER|IVEE", "LTER|MOHK",
                                 "LTER|AQUE", "LTER|NAPL"], path
    eff = d["kelp:E10_total"]
    kelp_units.append(dict(curve=curve, rhat=d["worst_rhat"], divergences=d["divergences"],
                           effect=eff["mean"], low90=eff["5.0%"], high90=eff["95.0%"]))
lines = ["# Kelp count-unit sensitivity", "",
         f"{len(kelp_units)} of 2 KFM/PISCO-only four-chain fits retrieved and roster-checked.", "",
         "| Curve | All programs: plants plus LTER stipes | KFM/PISCO plants only |",
         "|---|---|---|"]
for curve in ("rw", "piecewise"):
    a = count_df[(count_df.taxon == "kelp") & (count_df.curve == curve)]
    b = [x for x in kelp_units if x["curve"] == curve]
    fmt = lambda x: f"{x['effect']:+.3f} [{x['low90']:+.3f}, {x['high90']:+.3f}]" if x["rhat"] <= 1.05 and x["divergences"] == 0 else "numerical check failed"
    lines.append(f"| {curve} | {fmt(a.iloc[0]) if len(a) else 'pending'} | "
                 f"{fmt(b[0]) if b else 'pending'} |")
lines += ["", "Both fits retain the same 13 MPAs, but the plant-only fit removes six LTER stations "
          "and 2,280 survey units. This sensitivity changes site/year support as well as count units; "
          "it does not estimate a stipes-to-plants conversion. The observed-count check and known-zero "
          "calibration govern interpretation.", ""]
(base / "REPORT_single_species_kelp_units.md").write_text("\n".join(lines))
print(f"Count fits: {len(count)}/6; null fits: {len(null)}/240; Dume fits: {len(dume)}/8; kelp-unit fits: {len(kelp_units)}/2")
