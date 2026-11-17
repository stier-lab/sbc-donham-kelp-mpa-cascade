"""Summarize the provisional ordinary-history, density-only strict-null batch."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
SOURCE = BASE / "validation/null_parallel_full"
ROWS = BASE / "validation/null_parallel_trial.csv"
REPORT = BASE / "REPORT_null_parallel.md"

rows = []
for taxon in ("pur", "red"):
    for curve, code in (("rw", "rw"), ("piecewise", "pw")):
        for seed in range(101, 121):
            path = SOURCE / f"null_{taxon}_{code}_s{seed}.json"
            if not path.exists():
                continue
            original = json.loads(path.read_text())
            repair = SOURCE / f"null_repair_{taxon}_{code}_s{seed}.json"
            result = json.loads(repair.read_text()) if repair.exists() else original
            if repair.exists():
                assert original["worst_rhat"] > 1.05
                assert result["truth"] == original["truth"]
                assert result["taxa"] == original["taxa"]
                assert result["curve"] == original["curve"] and result["seed"] == original["seed"]
                assert result["n_units"] == original["n_units"] and result["stations"] == original["stations"]
                assert result["chains"] == 4 and result["warmup"] == 3000 and result["samples"] == 6000
            effect = result[f"{taxon}:E10_total"]
            assert result["taxa"] == {taxon: {"pur": "S. purpuratus", "red": "M. franciscanus"}[taxon]}
            assert result["curve"] == curve and result["seed"] == seed
            assert result["scenario"] == "nopaths" and not result["paths"]
            assert result["truth"]["strict_null"] and result["truth"][taxon]["E10_total"] == 0
            assert result["n_units"][taxon] == 14429 and result["stations"][taxon] == 107
            assert result["chains"] == 4
            usable = result["worst_rhat"] <= 1.05 and result["divergences"] <= .01 * 4 * result["samples"]
            lo, hi = effect["5.0%"], effect["95.0%"]
            rows.append(dict(taxon=taxon, curve=curve, seed=seed, repaired=repair.exists(), usable=usable,
                             worst_rhat=result["worst_rhat"], worst_rhat_site=result["worst_rhat_site"],
                             divergences=result["divergences"], effect_mean=effect["mean"],
                             low90=lo, high90=hi, covers_zero=lo <= 0 <= hi,
                             interval_width=hi - lo))

df = pd.DataFrame(rows).sort_values(["taxon", "curve", "seed"])
df.to_csv(ROWS, index=False)
lines = ["# Provisional known-zero count simulations", "",
         "The source generator sets the protection effect to zero on the retained 14,429-unit layout. "
         "These are density-only negative-binomial fits under ordinary station histories. "
         "They do not test the mass model, alternative count likelihoods, station slopes or continuing pretrends.", "",
         f"The same 12 seeds that failed the original convergence screen were rerun with longer chains; "
         f"{int(df.repaired.sum())} repaired results replace their original estimates below, while both files remain saved.", "",
         f"Status: **{len(df)} of 80 results available**. A run is usable at R-hat ≤ 1.05 "
         "and divergences ≤ 1% of post-warmup draws. Unusable seeds remain in the CSV.", "",
         "| Taxon | Curve | Usable / 20 | 90% intervals covering zero | Mean signed error | Mean interval width | Status |",
         "|---|---|---:|---:|---:|---:|---|"]
for taxon in ("pur", "red"):
    for curve in ("rw", "piecewise"):
        group = df[(df.taxon == taxon) & (df.curve == curve)]
        good = group[group.usable]
        n, covers = len(good), int(good.covers_zero.sum())
        status = "incomplete: fewer than 16 usable" if n < 16 else (
            "passes this limited check" if covers >= 16 else "fails zero coverage")
        lines.append(f"| {taxon} | {curve} | {n}/20 | {covers}/{n} | "
                     f"{good.effect_mean.mean():+.3f} | {good.interval_width.mean():.3f} | {status} |")
lines += ["", "The original 12 numerical failures had R-hat above 1.05. The repaired runs keep their "
          "simulation seeds and recorded truth; the generator did not save a source-data checksum, so source "
          "identity beyond those fields cannot be independently verified. Coverage is reported among usable "
          "runs only and must not be treated as a full null gate.", "",
          f"Per-seed results: `{ROWS.relative_to(ROOT)}`. Rebuild with "
          "`python3 code/joint_model/report_null_parallel.py`.", ""]
REPORT.write_text("\n".join(lines))
print("results", len(df), "usable", int(df.usable.sum()))
