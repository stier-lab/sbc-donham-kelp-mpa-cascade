"""Report provisional known-zero station-slope and continuing-pretrend simulations."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
SOURCE = BASE / "validation/null_siting_full"
CSV = BASE / "validation/null_siting_trial.csv"
REPORT = BASE / "REPORT_null_siting.md"
KINDS = ("slope", "preflat", "pretrend")

rows = []
for taxon in ("pur", "red"):
    for curve, tag in (("rw", "rw"), ("piecewise", "pw")):
        for kind in KINDS:
            for seed in range(101, 121):
                path = SOURCE / f"sit_{taxon}_{tag}_{kind}_s{seed}.json"
                if not path.exists():
                    continue
                original = json.loads(path.read_text())
                repair = SOURCE / f"sit_repair_{taxon}_{tag}_{kind}_s{seed}.json"
                d = json.loads(repair.read_text()) if repair.exists() else original
                if repair.exists():
                    assert original["worst_rhat"] > 1.05 and original["divergences"] == 0
                    for key in ("truth", "taxa", "curve", "seed", "n_units", "stations", "scenario", "pretrend"):
                        assert d[key] == original[key], (repair, key)
                    assert (d["chains"], d["warmup"], d["samples"]) == (4, 3000, 6000)
                truth = d["truth"]
                effect = d[f"{taxon}:E10_total"]
                assert d["taxa"] == {taxon: {"pur": "S. purpuratus", "red": "M. franciscanus"}[taxon]}
                assert d["curve"] == curve and d["seed"] == seed
                assert truth["strict_null"] and truth[taxon]["E10_total"] == 0
                assert d["n_units"][taxon] == 14429 and d["stations"][taxon] == 107
                assert d["chains"] == 4
                assert d["scenario"] == "nopaths" and not d["paths"]
                assert d["pretrend"] == (kind == "pretrend")
                assert truth["station_trend_sd"] == (0.5 if kind == "slope" else 0)
                assert truth["pretrend"] == ([0.0, 0.0] if kind == "slope" else [0.5, 0.3])
                usable = d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * 4 * d["samples"]
                lo, hi = effect["5.0%"], effect["95.0%"]
                rows.append(dict(taxon=taxon, curve=curve, kind=kind, seed=seed,
                                 repaired=repair.exists(), usable=usable, worst_rhat=d["worst_rhat"],
                                 worst_rhat_site=d["worst_rhat_site"], divergences=d["divergences"],
                                 effect_mean=effect["mean"], low90=lo, high90=hi,
                                 covers_zero=lo <= 0 <= hi, interval_width=hi - lo))

df = pd.DataFrame(rows, columns=["taxon", "curve", "kind", "seed", "repaired", "usable", "worst_rhat",
                                "worst_rhat_site", "divergences", "effect_mean", "low90", "high90",
                                "covers_zero", "interval_width"])
df.sort_values(["taxon", "curve", "kind", "seed"]).to_csv(CSV, index=False)
lines = ["# Provisional known-zero siting simulations", "",
         "The source protection effect is zero in every run. Station-slope histories add a random slope "
         "at each station; continuing-pretrend histories give protected stations at before-and-after reserves "
         "an additional slope that persists after designation. The pretrend source is fitted both with "
         "a flat baseline and with a pretrend term, using the same seed and survey layout.", "",
         f"Status: **{len(df)} of 240 full results available**; "
         f"{int(df.repaired.sum())} same-seed longer-chain repairs incorporated. "
         "Usability requires R-hat ≤ 1.05 and divergences ≤ 1% of retained draws.", "",
         "| Taxon | Curve | Source / fit | Usable / 20 | 90% intervals covering zero | Mean signed error | Mean interval width |",
         "|---|---|---|---:|---:|---:|---:|"]
for taxon in ("pur", "red"):
    for curve in ("rw", "piecewise"):
        for kind in KINDS:
            good = df[(df.taxon == taxon) & (df.curve == curve) & (df.kind == kind) & df.usable]
            n = len(good)
            if n:
                lines.append(f"| {taxon} | {curve} | {kind} | {n}/20 | "
                             f"{int(good.covers_zero.sum())}/{n} | "
                             f"{good.effect_mean.mean():+.3f} | {good.interval_width.mean():.3f} |")
            else:
                lines.append(f"| {taxon} | {curve} | {kind} | 0/20 | pending | pending | pending |")
lines += ["", "## Same-seed pretrend comparison", "",
          "Each row uses only seeds where both fits are numerically usable. This compares the flat baseline "
          "with a model that carries the source pretrend forward.", "",
          "| Taxon | Curve | Paired usable seeds | Flat: zero covered | Pretrend fit: zero covered | Mean estimated effect, flat / pretrend |",
          "|---|---|---:|---:|---:|---|"]
for taxon in ("pur", "red"):
    for curve in ("rw", "piecewise"):
        a = df[(df.taxon == taxon) & (df.curve == curve) & (df.kind == "preflat") & df.usable]
        b = df[(df.taxon == taxon) & (df.curve == curve) & (df.kind == "pretrend") & df.usable]
        pair = a.merge(b, on="seed", suffixes=("_flat", "_trend"))
        if len(pair):
            lines.append(f"| {taxon} | {curve} | {len(pair)}/20 | "
                         f"{int(pair.covers_zero_flat.sum())}/{len(pair)} | "
                         f"{int(pair.covers_zero_trend.sum())}/{len(pair)} | "
                         f"{pair.effect_mean_flat.mean():+.3f} / {pair.effect_mean_trend.mean():+.3f} |")
        else:
            lines.append(f"| {taxon} | {curve} | 0/20 | pending | pending | pending |")
lines += ["", "The flat model under a continuing pretrend is deliberately misspecified. "
          "Compare it with the matched pretrend fit; do not count an apparent effect as a reserve response. "
          "These negative-binomial density-only checks cannot establish count or biomass model readiness. "
          "Original failed numerical files remain alongside the same-seed repairs; the CSV selects the "
          "repair only where one was planned. No seeds were replaced. "
          "The generator did not save a source-data checksum, so source identity beyond the recorded "
          "truth, seed and roster fields cannot be independently verified.", "",
          f"Per-seed results: `{CSV.relative_to(ROOT)}`. Rebuild with "
          "`python3 code/joint_model/report_null_siting.py`.", ""]
REPORT.write_text("\n".join(lines))
print("results", len(df), "usable", int(df.usable.sum()) if len(df) else 0)
