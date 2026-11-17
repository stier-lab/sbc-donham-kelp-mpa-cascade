"""Validate and summarize the 16 November single-species count follow-up.

The report is safe to run while GRIT fits are still arriving. It never treats a
missing file as a passed check and pairs holdouts by checksum and unit order.
"""

import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
VAL = BASE / "validation"
DIRS = {part: VAL / f"single_species_followup_{part}" for part in ("ppc", "holdout", "bridge")}
TAXA = {"lob": ("P. interruptus", 11156, 105), "shp": ("S. pulcher", 14257, 141),
        "kelp": ("M. pyrifera", 13940, 107)}
FIELDS = {"zero_share": "zero_share", "q99_count": "q99_count",
          "mixed_visit_share": "share_mixed"}
SOURCE = {(row["taxon"], row["source"]): row for row in
          csv.DictReader((VAL / "single_taxon_count_source.csv").open())}


def checked(path, taxon, family, curve):
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    name, full, stations = TAXA[taxon]
    assert d["taxa"] == {taxon: name} and d["stations"] == {taxon: stations}, path
    assert d["count_obs"] == family and d["curve"] == curve and d["chains"] == 4, path
    assert d["pretrend"] == (taxon != "kelp") and not d["paths"], path
    assert d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"] / d.get("thin", 1), path
    assert max(d.get("per_chain", {}).get("fraction_at_tree_depth_ceiling", [0])) < .01, path
    return d


ppc_rows, detail_rows, holdout_rows, bridge_rows = [], [], [], []
for taxon in ("lob", "shp"):
    name, full, _ = TAXA[taxon]
    for curve, short in (("rw", "rw"), ("piecewise", "pw")):
        for family in ("hurdle", "hurdle_varyphi"):
            path = DIRS["ppc"] / f"ssfollow_ppc_{taxon}_{short}_{family}.json"
            d = checked(path, taxon, family, curve)
            if d is None:
                continue
            assert d["n_units"] == {taxon: full} and len(d["count_ppc"][taxon]) == 9, path
            misses = []
            for label, v in d["count_ppc"][taxon].items():
                metric, program = label.split("|", 1)
                observed = float(SOURCE[name, program][FIELDS[metric]])
                assert abs(v["observed"] - observed) <= .000051, (path, label)
                # The fit rounds reported PPC values to four decimals. Compare
                # on that same scale after checking the unrounded source value.
                outside = max(v["rep_q05"] - v["observed"], v["observed"] - v["rep_q95"], 0.)
                if outside:
                    misses.append(label)
                detail_rows.append(dict(taxon=taxon, curve=curve, family=family, statistic=label,
                                        observed=observed, low=v["rep_q05"], high=v["rep_q95"],
                                        outside_by=outside))
            ppc_rows.append(dict(taxon=taxon, curve=curve, family=family, missed=len(misses),
                                 missed_labels=", ".join(misses), rhat=d["worst_rhat"],
                                 divergences=d["divergences"]))


def paired_score(a, b, taxon, program, seed):
    da, db = a["count_holdout_design"][taxon], b["count_holdout_design"][taxon]
    assert da == db
    sa, sb = a["count_holdout"][taxon], b["count_holdout"][taxon]
    assert sa["unit_cell"] == sb["unit_cell"] and sa["unit_program"] == sb["unit_program"]
    programs = ("KFM", "LTER", "PISCO")
    p = np.asarray(sa["unit_program"], dtype=int)
    mask = np.ones(len(p), bool) if program == "all" else p == programs.index(program)
    cell = np.asarray(sa["unit_cell"], dtype=int)[mask]
    delta = np.asarray(sa["unit_log_score"])[mask] - np.asarray(sb["unit_log_score"])[mask]
    assert len(delta) > 0 and np.isfinite(delta).all()
    z = pd.DataFrame({"cell": cell, "delta": delta}).groupby("cell").delta.agg(["sum", "size"])
    mean = float(z["sum"].sum() / z["size"].sum())
    rng = np.random.default_rng(20261116 + seed + (0 if program == "all" else programs.index(program) + 1))
    draw = rng.integers(0, len(z), (500, len(z)))
    boot = z["sum"].to_numpy()[draw].sum(1) / z["size"].to_numpy()[draw].sum(1)
    return len(delta), mean, *np.quantile(boot, [.05, .95])


for taxon in ("lob", "shp"):
    _, full, _ = TAXA[taxon]
    for curve, short in (("rw", "rw"), ("piecewise", "pw")):
        for seed in (101, 102, 103, 104):
            fits = {}
            for family in ("nb", "hurdle", "hurdle_varyphi"):
                path = DIRS["holdout"] / f"ssfollow_hold_{taxon}_{short}_{family}_h{seed}.json"
                d = checked(path, taxon, family, curve)
                if d is None:
                    continue
                design = d["count_holdout_design"][taxon]
                score = d["count_holdout"][taxon]
                assert d["count_holdout_seed"] == seed and design["seed"] == seed, path
                assert design["training"] == d["n_units"][taxon] and design["training"] + design["heldout"] == full, path
                assert design["heldout"] == len(score["unit_log_score"]), path
                fits[family] = d
            for candidate, reference in (("hurdle", "nb"), ("hurdle_varyphi", "nb"),
                                         ("hurdle_varyphi", "hurdle")):
                if candidate not in fits or reference not in fits:
                    continue
                for program in ("all", "KFM", "LTER", "PISCO"):
                    n, mean, low, high = paired_score(fits[candidate], fits[reference], taxon, program, seed)
                    holdout_rows.append(dict(taxon=taxon, curve=curve, seed=seed, program=program,
                                             candidate=candidate, reference=reference, n_units=n,
                                             gain=mean, low=low, high=high))


for curve, short in (("rw", "rw"), ("piecewise", "pw")):
    for family in ("nb", "hurdle", "hurdle_varyphi"):
        if curve == "piecewise" and family in ("nb", "hurdle"):
            continue  # Existing piecewise results are in the earlier bridge report.
        path = DIRS["bridge"] / f"ssfollow_bridge_kelp_{short}_{family}.json"
        d = checked(path, "kelp", family, curve)
        if d is None:
            continue
        assert d["n_units"] == {"kelp": TAXA["kelp"][1]} and d["level_bridge"]["kelp"]["histories"] == 19
        x = d["level_bridge"]["kelp"]["equal_history_mean"]
        bridge_rows.append(dict(curve=curve, family=family, histories=19, mean=x["mean"],
                                low=x["low"], high=x["high"]))


for name, rows, columns in (
    ("ppc", ppc_rows, ("taxon", "curve", "family", "missed", "missed_labels", "rhat", "divergences")),
    ("ppc_detail", detail_rows, ("taxon", "curve", "family", "statistic", "observed", "low", "high", "outside_by")),
    ("holdout", holdout_rows, ("taxon", "curve", "seed", "program", "candidate", "reference", "n_units", "gain", "low", "high")),
    ("bridge", bridge_rows, ("curve", "family", "histories", "mean", "low", "high"))):
    pd.DataFrame(rows, columns=columns).to_csv(VAL / f"single_species_followup_{name}.csv", index=False)

lines = ["# Single-species count follow-up", "",
         f"Validated {len(ppc_rows)}/8 full count-prediction fits and {len(detail_rows)} source statistics. "
         f"Found {len(list(DIRS['holdout'].glob('ssfollow*.json')))}/48 holdout files and "
         f"{len(bridge_rows)}/4 kelp bridge fits.", "",
         "Every reported full fit passed the stated convergence screen. Count prediction uses the same "
         "retained source units; holdout scores pair identical withheld unit IDs within each seed. "
         "A held-out unit shares a survey cell with training units, so this measures count prediction "
         "within sampled cells, not transfer to new places or years.", "",
         "| Response | Curve | Family | Missed observed summaries |", "|---|---|---|---:|"]
for row in ppc_rows:
    lines.append(f"| {row['taxon']} | {row['curve']} | {row['family']} | "
                 f"{row['missed']}/9: {row['missed_labels'].replace('|', ' / ') or 'none'} |")
lines += ["", "Paired held-out mean log-score gains per survey unit; positive favors the first family:", "",
          "| Response | Curve | Comparison | Splits | Mean gain (range across splits) |",
          "|---|---|---|---:|---:|"]
h = pd.DataFrame(holdout_rows)
if not h.empty:
    for key, group in h[h.program.eq("all")].groupby(["taxon", "curve", "candidate", "reference"], sort=True):
        values = group.gain.to_numpy()
        lines.append(f"| {key[0]} | {key[1]} | {key[2]} − {key[3]} | {len(values)}/4 | "
                     f"{values.mean():+.4f} ({values.min():+.4f} to {values.max():+.4f}) |")
lines += ["", "Kelp after-year expected-count protected/reference log levels on the same 19 histories "
          "(descriptive levels, not protection effects):", "",
          "| Curve | Family | Mean [90% interval] |", "|---|---|---:|"]
for row in bridge_rows:
    lines.append(f"| {row['curve']} | {row['family']} | {row['mean']:+.3f} "
                 f"[{row['low']:+.3f}, {row['high']:+.3f}] |")
lines += ["", "The piecewise negative-binomial and simple-hurdle levels are in "
          "`REPORT_single_species_kelp_bridge.md`. Count prediction and held-out score do not "
          "calibrate protection effects. Do not promote a likelihood or change the paper from this report alone.", "",
          "Rebuild: `python3 code/joint_model/report_single_species_followup.py`.", ""]
(BASE / "REPORT_single_species_followup.md").write_text("\n".join(lines))
print(f"Validated PPC {len(ppc_rows)}/8, holdout files "
      f"{len(list(DIRS['holdout'].glob('ssfollow*.json')))}/48, bridge {len(bridge_rows)}/4")
