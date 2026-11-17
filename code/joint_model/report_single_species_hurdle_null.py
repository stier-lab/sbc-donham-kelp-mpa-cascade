"""Source-check paired known-zero kelp hurdle simulations on fixed seeds."""
import json
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root / "outputs/joint_model_20261109"
val = base / "validation"
directory = val / "single_species_hurdle_null_full"
source_truth = {}
rows = []
for curve, short in (("rw", "rw"), ("piecewise", "pw")):
    for seed in range(101, 121):
        for variant in ("flat", "pretrend"):
            path = directory / f"ss_hurdle_null_{short}_s{seed}_{variant}.json"
            if not path.exists():
                continue
            d = json.loads(path.read_text())
            assert d["taxa"] == {"kelp": "M. pyrifera"} and d["n_units"] == {"kelp": 13940}, path
            assert d["stations"] == {"kelp": 107} and d["curve"] == curve, path
            assert d["seed"] == seed and d["chains"] == 4 and not d["paths"], path
            assert d["count_obs"] == d["sim_count_obs"] == "hurdle", path
            assert d["scenario"] == "nopaths" and d["truth"]["strict_null"], path
            assert d["truth"]["pretrend"] == [.5, .3] and d["pretrend"] == (variant == "pretrend"), path
            assert d["truth"]["kelp"]["sim_count_obs"] == "hurdle", path
            assert d["truth"]["kelp"]["E10_total"] == 0, path
            key = (curve, seed)
            if key in source_truth:
                assert d["truth"] == source_truth[key], (path, "paired fits changed the simulated source")
            else:
                source_truth[key] = d["truth"]
            eff = d["kelp:E10_total"]
            rows.append(dict(curve=curve, seed=seed, variant=variant,
                             usable=d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"] / d.get("thin", 1),
                             rhat=d["worst_rhat"], divergences=d["divergences"],
                             source_zero_fraction=d["truth"]["kelp"]["zero_fraction"],
                             effect=eff["mean"], low90=eff["5.0%"], high90=eff["95.0%"],
                             covers_zero=eff["5.0%"] <= 0 <= eff["95.0%"]))

df = pd.DataFrame(rows, columns=["curve", "seed", "variant", "usable", "rhat", "divergences",
                                 "source_zero_fraction", "effect", "low90", "high90", "covers_zero"])
df.to_csv(val / "single_species_hurdle_null_summary.csv", index=False)
lines = ["# Kelp hurdle known-zero check", "",
         f"{len(df)} of 80 four-chain fits retrieved. The simulated protection effect is zero. "
         "Both fitted baseline options use the same simulated counts within each curve and seed.", "",
         "| Curve | Fit | Usable / 20 | 90% intervals covering zero | Mean fitted latent effect |",
         "|---|---|---:|---:|---:|"]
for curve in ("rw", "piecewise"):
    for variant in ("flat", "pretrend"):
        seen = df[df.curve.eq(curve) & df.variant.eq(variant)]
        good = seen[seen.usable]
        if len(seen) < 20 or len(good) < 16:
            lines.append(f"| {curve} | {variant} | {len(good)}/20 ({len(seen)} returned) | pending | pending |")
        else:
            lines.append(f"| {curve} | {variant} | {len(good)}/20 | "
                         f"{int(good.covers_zero.sum())}/{len(good)} | {good.effect.mean():+.3f} |")
lines.extend(["", "The generator's fixed zero and dispersion parameters are posterior means from the "
              "source-checked piecewise kelp hurdle fit. The source and fitting families match by design, "
              "so this is a conditional calibration check, not independent evidence that hurdle describes "
              "the observed surveys. The generated zero fraction is retained per seed in the CSV. "
              "A hurdle latent E10 is not on the same expected-count scale as negative-binomial E10.", "",
              "Rebuild: `python3 code/joint_model/report_single_species_hurdle_null.py`.", ""])
if len(df):
    (base / "REPORT_single_species_hurdle_null.md").write_text("\n".join(lines))
print(f"Checked {len(df)}/80 hurdle known-zero fits")
