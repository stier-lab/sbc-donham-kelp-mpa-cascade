"""Summarize full urchin mass PPC by program and number of measured animals."""
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "outputs/joint_model_20261109/validation"
REPORT = ROOT / "outputs/joint_model_20261109/REPORT_mass_strata.md"
OUT = V / "mass_strata_detail.csv"
TAXA = {"pur": "Purple urchin", "red": "Red urchin"}

rows = []
fits = {}
for tag, name in TAXA.items():
    p = V / "mass_strata" / f"mass_strata_{tag}_rw.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text()); fits[tag] = d
    for metric, x in d["mass_ppc"][tag].items():
        if "|" not in metric:
            continue
        stat_band, program = metric.split("|", 1)
        if "_n" not in stat_band:
            continue
        stat, band = stat_band.split("_n", 1)
        miss = not (x["rep_q05"] <= x["observed"] <= x["rep_q95"])
        rows.append(dict(taxon=name, program=program, group_size="n"+band, statistic=stat,
                         observed=x["observed"], rep_q05=x["rep_q05"],
                         rep_median=x["rep_median"], rep_q95=x["rep_q95"],
                         miss=miss, direction="below" if x["observed"] < x["rep_q05"] else
                         "above" if x["observed"] > x["rep_q95"] else "inside"))

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False)
lines = ["# Urchin mass predictions by sample size", "",
         "Each entry compares an observed summary of log group-mean mass with the 90% range of values replicated "
         "from the fitted model. A stratum appears only when it has at least 20 groups. Group sizes are one measured "
         "animal, two to nine, and ten or more. The fits use the same retained sites and the original Gamma mean-mass "
         "likelihood; the code added diagnostics, not a new estimate.", ""]
if len(fits) < 2:
    lines += [f"Status: **pending full fits ({len(fits)} of 2)**. The short smoke fit is a software check and is not "
              "used here. No model decision can be made yet.", ""]
else:
    lines += ["| Taxon | Program | Measured animals per group | Checks outside 90% range | Observed lower tail vs model |",
              "|---|---|---|---:|---|"]
    for (taxon, program, band), group in df.groupby(["taxon", "program", "group_size"], sort=False):
        low = group[group.statistic.eq("q05_log")].iloc[0]
        lines.append(f"| {taxon} | {program} | {band} | {int(group.miss.sum())} of {len(group)} | "
                     f"{low.observed:.2f} vs {low.rep_q05:.2f} to {low.rep_q95:.2f} ({low.direction}) |")
    lines += ["", "Convergence before interpretation: " + "; ".join(
        f"{TAXA[tag]} R-hat {d['worst_rhat']:.3f}, minimum effective sample {d['min_neff']:.0f}, "
        f"divergences {d['divergences']}" for tag, d in fits.items()) + ".", "",
        "If failures concentrate in single-animal groups, inspect the observation distribution and the recorded size "
        "threshold. If they persist among groups of ten or more, inspect latent station/year variation and what LTER "
        "group means represent. Do not choose a size model from the protection estimate.", ""]
lines += [f"Detail: `{OUT.relative_to(ROOT)}`. Rebuild with `python3 code/joint_model/report_mass_strata.py`.", ""]
REPORT.write_text("\n".join(lines))
print(len(fits), "full fits", len(df), "stratum statistics")
