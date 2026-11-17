"""Audit NUTS leapfrog-step saturation in the full review fits.

The saved JSON records rounded chain mean step counts, not per-transition
tree-depth hits. This audit is a screen; it cannot measure the exact hit rate.
"""
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "outputs/joint_model_20261109/validation"
OUT = V / "sampler_depth_audit.csv"
REPORT = ROOT / "outputs/joint_model_20261109/REPORT_sampler_depth.md"
paths = []
for folder in ("m_mass_fit", "nb_count", "hurdle_full", "level_full", "canopy_strata", "mass_strata", "varyphi_full"):
    paths.extend((V / folder).glob("*.json"))
rows = []
for path in sorted(paths):
    d = json.loads(path.read_text())
    means = d.get("per_chain", {}).get("mean_leapfrog_steps")
    if not means or d.get("samples", 0) < 1000:
        continue
    depth = int(d["depth"])
    ceiling = 2 ** depth - 1
    rows.append(dict(file=str(path.relative_to(ROOT)), model=d.get("count_obs", "nb"),
                     taxa=",".join(d["taxa"]), curve=d["curve"], depth=depth,
                     ceiling=ceiling, chains=len(means), rounded_chain_means=",".join(str(x) for x in means),
                     chains_at_rounded_ceiling=sum(float(x) >= ceiling for x in means),
                     divergences=int(d["divergences"]), worst_rhat=float(d["worst_rhat"]),
                     min_neff=float(d["min_neff"])))
df = pd.DataFrame(rows)
df.to_csv(OUT, index=False)
primary = df[df.file.str.contains(r"/m_mass_fit/mm_(?:lob|shp|pur|red|kelp)_(?:rw|pw)_s1\.json$", regex=True)]
assert len(primary) == 10, f"Expected 10 original density-plus-mass fits, got {len(primary)}"
all_four = int((primary.chains_at_rounded_ceiling == 4).sum())
any_chain = int((primary.chains_at_rounded_ceiling > 0).sum())
lines = ["# NUTS tree-depth screen", "",
         "The saved fit files record each chain's **rounded mean** leapfrog steps. The ceiling for depth 10 is 1,023. "
         "A mean rounded to that ceiling indicates near-saturation, but the saved summaries do not give an exact "
         "per-transition hit rate.", "",
         f"In the ten original density-plus-mass fits, {all_four} have all four chain means at the rounded "
         f"ceiling and {any_chain} have at least one chain there. R-hat and effective sample size do not by "
         "themselves rule out this geometry problem.", "",
         "| Taxon | Curve | Chain mean steps | Divergences | Worst R-hat | Minimum effective sample |",
         "|---|---|---|---:|---:|---:|"]
for r in primary.itertuples():
    tag = Path(r.file).stem.removeprefix("mm_")
    taxon, curve, _ = tag.split("_")
    lines.append(f"| {taxon} | {curve} | {r.rounded_chain_means} | {r.divergences} | "
                 f"{r.worst_rhat:.3f} | {r.min_neff:.0f} |")
lines += ["", "Before a replacement analysis is adopted, save transition-level depth diagnostics on an "
          "identical-data refit, then check whether a deeper tree or reparameterization changes inference. "
          "This screen alone does not show bias in the current estimates.", "",
          f"All full-fit rows: `{OUT.relative_to(ROOT)}`. "
          "Rebuild with `python3 code/joint_model/audit_sampler_depth.py`.", ""]
REPORT.write_text("\n".join(lines))
print("full fits", len(df), "primary", len(primary), "all-four at rounded ceiling", all_four)
