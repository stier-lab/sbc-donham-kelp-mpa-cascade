"""Report paired urchin mass refits with LTER sizes left out of the likelihood."""
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
OUT = V / "mass_no_lter_detail.csv"
REPORT = BASE / "REPORT_mass_no_lter.md"
rows, results = [], {}
for g in ("pur", "red"):
    for curve in ("rw", "pw"):
        for seed in (101, 102):
            path = V / "mass_no_lter" / f"mass_no_lter_{g}_{curve}_h{seed}.json"
            if not path.exists():
                continue
            r = json.loads(path.read_text())
            assert r["taxa"] == {g: {"pur": "S. purpuratus", "red": "M. franciscanus"}[g]}
            assert r["count_obs"] == "nb" and r["mass_data"][g]["dropped"] == ["LTER"]
            assert r["mass_holdout_seed"] == seed
            assert set(r["mass_data"][g]["by_program"]) <= {"KFM", "PISCO"}
            assert r["n_units"][g] == 14429
            results[(g, curve, seed)] = r
            for metric, value in r["mass_ppc"][g].items():
                if "|" not in metric:
                    continue
                statistic, program = metric.split("|", 1)
                if program not in ("KFM", "PISCO") or "_n" not in statistic:
                    continue
                low, high, obs = (float(value[x]) for x in ("rep_q05", "rep_q95", "observed"))
                rows.append(dict(taxon=g, curve=curve, holdout_seed=seed, program=program,
                                 statistic=statistic, observed=obs, rep_q05=low, rep_q95=high,
                                 direction="below" if obs < low else "above" if obs > high else "inside"))
detail = pd.DataFrame(rows, columns=["taxon", "curve", "holdout_seed", "program", "statistic", "observed",
                                     "rep_q05", "rep_q95", "direction"])
detail.to_csv(OUT, index=False)
complete = len(results) == 8
lines = ["# Urchin mass support without LTER size groups", "",
         "All retained counts, including LTER, stay in the density likelihood. This trial removes only LTER's "
         "converted group-average lengths from the mass likelihood. KFM and PISCO size data remain. Both "
         "recovery-curve priors and two fixed 20% station-year size holdouts are checked.", "",
         f"Status: **{'all eight full fits available' if complete else f'{len(results)} of 8 full fits available; comparison pending'}**.", "",
         "| Taxon | Curve | Holdout seed | R-hat | Minimum effective sample | Divergences | Tree ceiling, chain range | "
         "KFM/PISCO size checks outside 90% | Held-out groups | Held-out 90% coverage | KFM / PISCO coverage |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
for g in ("pur", "red"):
    for curve in ("rw", "pw"):
        for seed in (101, 102):
            r = results.get((g, curve, seed))
            if r is None:
                lines.append(f"| {g} | {curve} | {seed} | pending | | | | | | | |")
                continue
            x = detail[(detail.taxon == g) & (detail.curve == curve) & detail.holdout_seed.eq(seed)]
            h = r["mass_holdout"][g]
            by = h["by_program"]
            assert set(by) <= {"KFM", "PISCO"}
            cov = " / ".join(f"{by[p]['coverage90']:.2f}" if p in by else "—" for p in ("KFM", "PISCO"))
            depth = r["per_chain"]["fraction_at_tree_depth_ceiling"]
            lines.append(f"| {g} | {curve} | {seed} | {r['worst_rhat']:.3f} | {r['min_neff']:.0f} | "
                         f"{r['divergences']} | {min(depth):.1%}–{max(depth):.1%} | "
                         f"{int((x.direction != 'inside').sum())}/{len(x)} | "
                         f"{h['n_groups']} | {h['coverage90']:.2f} | {cov} |")
if complete:
    assert all(sum(x >= .9 for x in r["per_chain"]["fraction_at_tree_depth_ceiling"]) >= 3
               for r in results.values())
    lines += ["", "At least three chains in each fit reach the tree-depth ceiling on more than 90% of transitions, "
              "so R-hat and effective sample size alone do not establish numerical stability. "
              "Report the lower-tail and spread checks by group size from the detail CSV. "
              "Held-out coverage and in-sample replication answer different questions; neither alone "
              "establishes biomass validity. This trial keeps the original negative-binomial count model, "
              "whose urchin count prediction is still under review. It does not license an LTER biomass claim.", ""]
else:
    lines += ["", "Do not choose a mass model from a partial batch.", ""]
lines += [f"Detail: `{OUT.relative_to(ROOT)}`. Rebuild with "
          "`python3 code/joint_model/report_mass_support.py`.", ""]
REPORT.write_text("\n".join(lines))
print("full fits", len(results), "of 8; grouped checks", len(detail))
