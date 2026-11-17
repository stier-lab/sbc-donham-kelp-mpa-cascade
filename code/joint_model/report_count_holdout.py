"""Paired held-out count scores for the three urchin observation models."""
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
OUT = V / "count_holdout_trial.csv"
REPORT = BASE / "REPORT_count_holdout.md"
MODELS = ("nb", "hurdle", "hurdle_varyphi")
PROGRAMS = ("KFM", "LTER", "PISCO")
fits = {}
for g in ("pur", "red"):
    for curve in ("rw", "pw"):
        for seed in (101, 102):
            for obs in MODELS:
                path = V / "count_holdout" / f"count_holdout_{g}_{curve}_{obs}_h{seed}.json"
                if not path.exists():
                    continue
                d = json.loads(path.read_text())
                assert d["count_obs"] == obs and d["taxa"] == {g: {"pur": "S. purpuratus", "red": "M. franciscanus"}[g]}
                assert d["count_holdout_seed"] == seed
                assert d["count_holdout_design"][g]["training"] + d["count_holdout_design"][g]["heldout"] == 14429
                assert d["count_holdout_design"][g]["heldout"] == len(d["count_holdout"][g]["unit_log_score"])
                fits[(g, curve, seed, obs)] = d


def paired_delta(a, b, p, c, mask, bootstrap_seed=20261113):
    """Mean unit score difference; bootstrap whole source cells, not individual units."""
    z = pd.DataFrame(dict(cell=c[mask], diff=(a - b)[mask])).groupby("cell").agg(
        total=("diff", "sum"), n=("diff", "size"))
    delta = float(z.total.sum() / z.n.sum())
    if len(z) < 2:
        return delta, np.nan, np.nan
    rng = np.random.default_rng(bootstrap_seed)
    ix = rng.integers(0, len(z), size=(500, len(z)))
    totals, ns = z.total.to_numpy(), z.n.to_numpy()
    boot = totals[ix].sum(1) / ns[ix].sum(1)
    return delta, float(np.quantile(boot, .05)), float(np.quantile(boot, .95))


rows = []
for g in ("pur", "red"):
    for curve in ("rw", "pw"):
        for seed in (101, 102):
            group = {m: fits.get((g, curve, seed, m)) for m in MODELS}
            if not all(group.values()):
                continue
            base = group["nb"]
            design = base["count_holdout_design"][g]
            by = {m: group[m]["count_holdout"][g] for m in MODELS}
            p = np.asarray(by["nb"]["unit_program"], dtype=int)
            c = np.asarray(by["nb"]["unit_cell"], dtype=int)
            for m in MODELS:
                assert group[m]["count_holdout_design"][g] == design
                assert by[m]["unit_program"] == by["nb"]["unit_program"]
                assert by[m]["unit_cell"] == by["nb"]["unit_cell"]
            for program in ("all",) + PROGRAMS:
                mask = np.ones(len(p), dtype=bool) if program == "all" else p == PROGRAMS.index(program)
                for model in ("hurdle", "hurdle_varyphi"):
                    a = np.asarray(by[model]["unit_log_score"])
                    for reference in ("nb", "hurdle"):
                        if model == reference:
                            continue
                        b = np.asarray(by[reference]["unit_log_score"])
                        delta, lo, hi = paired_delta(a, b, p, c, mask)
                        rows.append(dict(taxon=g, curve=curve, seed=seed, program=program,
                                         comparison=f"{model} minus {reference}", n_units=int(mask.sum()),
                                         score_gain=delta, bootstrap_low=lo, bootstrap_high=hi,
                                         candidate_cover90=by[model][f"{program}|all"]["cover90"] if program != "all" else np.nan))
df = pd.DataFrame(rows, columns=["taxon", "curve", "seed", "program", "comparison", "n_units",
                                 "score_gain", "bootstrap_low", "bootstrap_high", "candidate_cover90"])
df.to_csv(OUT, index=False)
complete = len(fits) == 24
lines = ["# Held-out urchin count prediction", "",
         "The three observation models use identical held-out survey units for each taxon and split. "
         "Scores are paired unit by unit; the 90% comparison ranges resample whole source cells. "
         "A positive score gain means the first model assigned more probability to the observed counts. "
         "These units share a surveyed cell with training units, so this tests count measurement rather than "
         "transfer to a new site or year.", "",
         f"Status: **{'all 24 full fits available' if complete else f'{len(fits)} of 24 full fits available; comparison pending'}**.", ""]
if complete:
    lines += ["| Taxon | Curve | Split | Candidate minus hurdle, mean log score (90% cell-bootstrap range) | "
              "Candidate minus NB |",
              "|---|---|---:|---:|---:|"]
    for g in ("pur", "red"):
        for curve in ("rw", "pw"):
            for seed in (101, 102):
                d = df[(df.taxon == g) & df.curve.eq(curve) & df.seed.eq(seed) & df.program.eq("all")]
                h = d[d.comparison.eq("hurdle_varyphi minus hurdle")].iloc[0]
                n = d[d.comparison.eq("hurdle_varyphi minus nb")].iloc[0]
                lines.append(f"| {g} | {curve} | {seed} | {h.score_gain:+.3f} "
                             f"[{h.bootstrap_low:+.3f}, {h.bootstrap_high:+.3f}] | "
                             f"{n.score_gain:+.3f} [{n.bootstrap_low:+.3f}, {n.bootstrap_high:+.3f}] |")
    lines += ["", "Program-specific score gains and held-out coverage are in the CSV. "
              "Model selection also requires the complete observed-unit predictive checks and known-zero calibration; "
              "a higher score alone cannot establish a valid protection effect.", ""]
else:
    lines += ["Do not interpret a partial batch.", ""]
lines += [f"Detail: `{OUT.relative_to(ROOT)}`. Rebuild with "
          "`python3 code/joint_model/report_count_holdout.py`.", ""]
REPORT.write_text("\n".join(lines))
print("full fits", len(fits), "paired score rows", len(df))
