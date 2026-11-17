"""Compare a proposed kelp null generator with observed program count patterns."""
import ast
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root / "outputs/joint_model_20261109"
val = base / "validation"
source = pd.read_csv(val / "single_taxon_count_source.csv")
source = source[source.taxon.eq("M. pyrifera")].set_index("source")
rows = []
for line in (val / "hurdle_null_source_check.txt").read_text().splitlines():
    seed, overall, dictionary = line.split(" ", 2)
    for program, stats in ast.literal_eval(dictionary).items():
        rows.append(dict(seed=int(seed), program=program, simulated_zero_share=stats["zero_share"],
                         simulated_q99=stats["q99_count"], observed_zero_share=source.loc[program, "zero_share"],
                         observed_q99=source.loc[program, "q99_count"]))
df = pd.DataFrame(rows)
assert len(df) == 12 and set(df.seed) == {101, 102, 110, 120}
df.to_csv(val / "hurdle_null_source_comparison.csv", index=False)
lines = ["# Proposed hurdle null generator: source realism check", "",
         "Four fixed-seed source histories used the retained 13,940 kelp count units. The generator used "
         "hurdle zero and dispersion parameters from the observed piecewise fit, but the old urchin-like "
         "latent abundance simulator. The protection effect was fixed at zero.", "",
         "| Program | Observed zero share | Simulated range | Observed 99th percentile | Simulated range |",
         "|---|---:|---:|---:|---:|"]
for program in ("KFM", "LTER", "PISCO"):
    x = df[df.program.eq(program)]
    lines.append(f"| {program} | {x.observed_zero_share.iloc[0]:.3f} | "
                 f"{x.simulated_zero_share.min():.3f}–{x.simulated_zero_share.max():.3f} | "
                 f"{x.observed_q99.iloc[0]:.1f} | {x.simulated_q99.min():.1f}–{x.simulated_q99.max():.1f} |")
lines.extend(["", "The all-program zero share in seed 101 happens to be close to the observed share, "
              "but program-level zeros and upper tails differ greatly. No full null-calibration batch was "
              "submitted from this generator. A future calibration source needs realistic program-level "
              "count distributions before fitted-effect coverage can be interpreted.", "",
              "Inputs: `validation/hurdle_null_source_check.txt` and `validation/single_taxon_count_source.csv`. "
              "Rebuild: `python3 code/joint_model/report_hurdle_null_source.py`.", ""])
(base / "REPORT_hurdle_null_source.md").write_text("\n".join(lines))
print(len(df), "source-program comparisons")
