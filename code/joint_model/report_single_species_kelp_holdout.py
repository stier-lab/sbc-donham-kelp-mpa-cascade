"""Paired held-out kelp count scores on identical source units and survey cells.

With no arguments this rebuilds the pooled-roster report. --results/--tag/--units/--families/
--programs/--omit-station rebuild the same comparison on a station-restricted roster.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root / "outputs/joint_model_20261109"
ap = argparse.ArgumentParser()
ap.add_argument("--results", type=Path, default=base / "validation/single_species_kelp_holdout_full")
ap.add_argument("--tag", default="single_species_kelp_holdout", help="stem of the report and score files")
ap.add_argument("--prefix", default="sskelp_holdout", help="stem of the result file names")
ap.add_argument("--units", type=int, default=13940)
ap.add_argument("--families", default="nb,hurdle,hurdle_varyphi")
ap.add_argument("--programs", default="KFM,LTER,PISCO")
ap.add_argument("--omit-station", action="append", default=[])
args = ap.parse_args()
directory = args.results
families = tuple(args.families.split(","))
programs = tuple(args.programs.split(","))
default_roster = args.units == 13940 and not args.omit_station
# The pooled roster's split checksums are pinned; any other roster must instead give every
# family the identical split, which the paired comparison below asserts.
expected_checksums = {
    101: "de9eab11857e312ffe61cf701c715b7691f20c19a65fa4a463608140abca5ca1",
    102: "9b7af44564b4b340178ea781c0d55e6868b8524a0f13a5dc2b9b57e1268477d0",
} if default_roster else {}
planned = 4 * len(families)
fits = {}

for curve, short in (("rw", "rw"), ("piecewise", "pw")):
    for seed in (101, 102):
        for family in families:
            path = directory / f"{args.prefix}_{short}_{family}_h{seed}.json"
            if not path.exists():
                continue
            d = json.loads(path.read_text())
            assert d["taxa"] == {"kelp": "M. pyrifera"} and d["count_obs"] == family, path
            assert d["curve"] == curve and d["count_holdout_seed"] == seed and d["chains"] == 4, path
            design = d["count_holdout_design"]["kelp"]
            score = d["count_holdout"]["kelp"]
            assert design["training"] + design["heldout"] == args.units, path
            assert list(d["omit_station"]) == list(args.omit_station) and not d["omit_mpa"], path
            assert design["seed"] == seed, path
            assert not expected_checksums or design["checksum"] == expected_checksums[seed], path
            assert design["heldout"] == len(score["unit_log_score"]) == len(score["unit_cell"]), path
            assert d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"] / d.get("thin", 1), path
            assert np.isfinite(score["unit_log_score"]).all(), path
            fits[(curve, seed, family)] = d


def paired_delta(a, b, cell, mask, seed):
    z = pd.DataFrame({"cell": cell[mask], "delta": (a - b)[mask]}).groupby("cell").agg(
        total=("delta", "sum"), n=("delta", "size"))
    estimate = float(z.total.sum() / z.n.sum())
    if len(z) < 2:
        return estimate, float("nan"), float("nan")
    rng = np.random.default_rng(20261115 + seed)
    ix = rng.integers(0, len(z), size=(500, len(z)))
    boot = z.total.to_numpy()[ix].sum(1) / z.n.to_numpy()[ix].sum(1)
    return estimate, float(np.quantile(boot, .05)), float(np.quantile(boot, .95))


rows = []
for curve in ("rw", "piecewise"):
    for seed in (101, 102):
        group = {family: fits.get((curve, seed, family)) for family in families}
        for candidate, reference in (("hurdle", "nb"), ("hurdle_varyphi", "nb"),
                                     ("hurdle_varyphi", "hurdle")):
            if candidate not in families or reference not in families:
                continue
            if group[candidate] is None or group[reference] is None:
                continue
            assert group[candidate]["count_holdout_design"]["kelp"] == group[reference]["count_holdout_design"]["kelp"]
            a_score = group[candidate]["count_holdout"]["kelp"]
            b_score = group[reference]["count_holdout"]["kelp"]
            assert a_score["unit_program"] == b_score["unit_program"]
            assert a_score["unit_cell"] == b_score["unit_cell"]
            p = np.asarray(a_score["unit_program"], dtype=int)
            c = np.asarray(a_score["unit_cell"], dtype=int)
            for program in ("all",) + programs:
                mask = np.ones(len(p), dtype=bool) if program == "all" else p == programs.index(program)
                a = np.asarray(a_score["unit_log_score"])
                b = np.asarray(b_score["unit_log_score"])
                value, low, high = paired_delta(a, b, c, mask, seed)
                key = f"{program}|all" if program != "all" else None
                rows.append(dict(curve=curve, seed=seed, program=program,
                                 comparison=f"{candidate} minus {reference}", n_units=int(mask.sum()),
                                 score_gain=value, bootstrap_low=low, bootstrap_high=high,
                                 candidate_cover90=a_score[key]["cover90"] if key else float("nan"),
                                 reference_cover90=b_score[key]["cover90"] if key else float("nan")))

columns = ["curve", "seed", "program", "comparison", "n_units", "score_gain", "bootstrap_low",
           "bootstrap_high", "candidate_cover90", "reference_cover90"]
df = pd.DataFrame(rows, columns=columns)
df.to_csv(base / f"validation/{args.tag}_scores.csv", index=False)
complete = len(fits) == planned
complete_groups = sum(all(fits.get((curve, seed, family)) for family in families)
                      for curve in ("rw", "piecewise") for seed in (101, 102))
lines = ["# Held-out kelp count prediction", "",
         f"{len(fits)} of {planned} full fits retrieved; {complete_groups} of 4 matched curve/split groups complete.", "",
         f"The {dict(enumerate('zero one two three'.split())).get(len(families), len(families))} count families use identical withheld survey units within each curve and split"
         + (f" on the {args.units:,}-unit roster without {len(args.omit_station)} omitted stations. " if args.omit_station else ". ")
         + 
         "Positive score gain favors the first named family. The 90% score ranges resample whole survey cells. "
         "The withheld units share cells with training units, so this checks count measurement and not transfer "
         "to new sites or years.", ""]
if complete and len(families) == 3:
    lines.extend(["| Curve | Split | Hurdle minus NB | Varying-dispersion hurdle minus NB | "
                  "Varying-dispersion hurdle minus hurdle |",
                  "|---|---:|---:|---:|---:|"])
    for curve in ("rw", "piecewise"):
        for seed in (101, 102):
            group = df[(df.curve == curve) & df.seed.eq(seed) & df.program.eq("all")]
            values = []
            for comparison in ("hurdle minus nb", "hurdle_varyphi minus nb",
                               "hurdle_varyphi minus hurdle"):
                x = group[group.comparison.eq(comparison)].iloc[0]
                values.append(f"{x.score_gain:+.3f} [{x.bootstrap_low:+.3f}, {x.bootstrap_high:+.3f}]")
            lines.append(f"| {curve} | {seed} | " + " | ".join(values) + " |")
    lines.extend(["", "Program-specific scores and coverage are in the CSV. Better held-out prediction alone "
                  "does not clear the observed-count, causal-calibration or biological-effect gates.", ""])
else:
    if len(df):
        lines.extend(["| Curve | Split | Pair | Score gain per withheld unit [cell-bootstrap 90% range] |",
                      "|---|---:|---|---:|"])
        for _, x in df[df.program.eq("all")].iterrows():
            lines.append(f"| {x.curve} | {x.seed} | {x.comparison.replace('_', ' ')} | "
                         f"{x.score_gain:+.3f} [{x.bootstrap_low:+.3f}, {x.bootstrap_high:+.3f}] |")
        lines.extend(["", ("All matched groups are complete. " if complete else
                           "These are available paired comparisons. Do not choose a count family from "
                           "incomplete curve/split groups. ")
                      + "Program-specific scores and coverage are in the CSV. Better held-out prediction "
                      "alone does not clear the observed-count or known-zero gates.", ""])
    else:
        lines.extend(["Do not interpret partial matched groups as a model choice.", ""])
lines.append("Rebuild: `python3 code/joint_model/report_single_species_kelp_holdout.py`"
             + ("." if default_roster else " with this roster's `--results`, `--tag`, `--units`, `--families`, `--programs` and `--omit-station`."))
(base / f"REPORT_{args.tag}.md").write_text("\n".join(lines) + "\n")
print(f"Checked {len(fits)}/{planned} fits; {len(df)} paired score rows")
