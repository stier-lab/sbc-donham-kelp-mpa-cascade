"""Audit same-seed sampler repairs against the original strict-null batch."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
ORIGINAL = BASE / "validation/null_parallel_full"
REPAIRED = BASE / "validation/null_parallel_repair"
OUT = BASE / "validation/null_parallel_repaired_trial.csv"
REPORT = BASE / "REPORT_null_repair.md"


def verify(d, taxon, curve, seed, repaired):
    assert d["taxa"] == {taxon: {"pur": "S. purpuratus", "red": "M. franciscanus"}[taxon]}
    assert d["curve"] == curve and d["seed"] == seed
    assert d["scenario"] == "nopaths" and not d["paths"]
    assert d["truth"]["strict_null"] and d["truth"][taxon]["E10_total"] == 0
    assert d["truth"]["station_trend_sd"] == 0 and d["truth"]["pretrend"] == [0.0, 0.0]
    assert d["n_units"][taxon] == 14429 and d["stations"][taxon] == 107
    assert d["chains"] == 4
    assert (d["warmup"], d["samples"]) == ((3000, 6000) if repaired else (1500, 1500))
    e = d[f"{taxon}:E10_total"]
    return dict(worst_rhat=d["worst_rhat"], divergences=d["divergences"],
                usable=d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * 4 * d["samples"],
                effect=e["mean"], low90=e["5.0%"], high90=e["95.0%"])


rows = []
for taxon in ("pur", "red"):
    for curve, tag in (("rw", "rw"), ("piecewise", "pw")):
        for seed in range(101, 121):
            old = json.loads((ORIGINAL / f"null_{taxon}_{tag}_s{seed}.json").read_text())
            before = verify(old, taxon, curve, seed, False)
            repair_path = REPAIRED / f"null_repair_{taxon}_{tag}_s{seed}.json"
            after = verify(json.loads(repair_path.read_text()), taxon, curve, seed, True) if repair_path.exists() else None
            assert before["usable"] or (taxon, tag, seed) in {
                ("pur", "pw", 106), ("pur", "pw", 108), ("pur", "rw", 103),
                ("pur", "rw", 108), ("pur", "rw", 115), ("pur", "rw", 116),
                ("pur", "rw", 117), ("red", "pw", 113), ("red", "rw", 106),
                ("red", "rw", 116), ("red", "rw", 117), ("red", "rw", 118)}
            if before["usable"]:
                assert after is None, "a usable seed was rerun"
            used = after if after is not None else before
            rows.append(dict(taxon=taxon, curve=curve, seed=seed,
                             initial_usable=before["usable"], repaired=after is not None,
                             usable=used["usable"], **{k: v for k, v in used.items() if k != "usable"},
                             covers_zero=used["low90"] <= 0 <= used["high90"]))

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False)
lines = ["# Same-seed strict-null sampler repair", "",
         "The 12 original seeds with R-hat above 1.05 are assigned to a repair with 3,000 warmup and 6,000 retained samples per chain. "
         "For repairs available here, the source layout, zero effect, prior, and seed match the original. Original usable results are retained.", "",
         f"Repairs returned: {int(df.repaired.sum())}/12. Usable results: {int(df.usable.sum())}/80.", "",
         "| Taxon | Curve | Usable | 90% intervals covering zero | Mean signed error | Status |",
         "|---|---|---:|---:|---:|---|"]
for taxon in ("pur", "red"):
    for curve in ("rw", "piecewise"):
        g = df[(df.taxon == taxon) & (df.curve == curve) & df.usable]
        status = ("pending: fewer than 16 usable" if len(g) < 16 else
                  "limited check passes" if int(g.covers_zero.sum()) >= 16 else "zero-coverage check fails")
        lines.append(f"| {taxon} | {curve} | {len(g)}/20 | {int(g.covers_zero.sum())}/{len(g)} | {g.effect.mean():+.3f} | {status} |")
lines += ["", "This is an ordinary-history, density-only negative-binomial check. "
          "It does not validate the count or biomass observation models, station slopes, continuing pretrends, or the linked fit.", "",
          f"Per-seed results: `{OUT.relative_to(ROOT)}`.", ""]
REPORT.write_text("\n".join(lines))
print("repaired", int(df.repaired.sum()), "usable", int(df.usable.sum()))
