"""Compare the PISCO urchin size-floor trial with its paired Gamma fits."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
SOURCE = BASE / "validation/mass_floor_full"
CSV = BASE / "validation/mass_floor_trial.csv"
REPORT = BASE / "REPORT_mass_floor.md"
STOPPED_CANDIDATE = True  # seven remaining floor fits canceled after the first full fit failed
rows = []
for taxon in ("pur", "red"):
    for curve, tag in (("rw", "rw"), ("piecewise", "pw")):
        for seed in (101, 102):
            pair = {}
            for obs in ("gamma", "gamma_floor"):
                path = SOURCE / f"mass_floor_{taxon}_{tag}_h{seed}_{obs}.json"
                if not path.exists():
                    continue
                d = json.loads(path.read_text())
                assert d["taxa"] == {taxon: {"pur": "S. purpuratus", "red": "M. franciscanus"}[taxon]}
                assert d["curve"] == curve and d["mass_obs"] == obs
                assert d["count_obs"] == "nb" and d["mass_holdout_seed"] == seed
                assert d["mass_data"][taxon]["dropped"] == ["LTER"]
                assert d["n_units"][taxon] == 14429 and d["stations"][taxon] == 107
                assert (d["chains"], d["warmup"], d["samples"], d["depth"]) == (4, 3000, 6000, 11)
                assert set(d["mass_data"][taxon]["by_program"]) <= {"KFM", "PISCO"}
                pair[obs] = d
                checks = d["mass_ppc"][taxon]
                core = {k: v for k, v in checks.items()
                        if k.startswith(("sd_log|", "q05_log|", "q95_log|", "contrast_"))}
                core_misses = sum(not v["rep_q05"] <= v["observed"] <= v["rep_q95"]
                                  for v in core.values())
                contrast_misses = sum(not v["rep_q05"] <= v["observed"] <= v["rep_q95"]
                                      for k, v in core.items() if k.startswith("contrast_"))
                for label, x in checks.items():
                    if not ("|" in label and label.split("|")[-1] in ("KFM", "PISCO")):
                        continue
                    rows.append(dict(taxon=taxon, curve=curve, holdout_seed=seed, model=obs,
                                     check=label, observed=x["observed"], rep_q05=x["rep_q05"],
                                     rep_median=x["rep_median"], rep_q95=x["rep_q95"],
                                     miss=not x["rep_q05"] <= x["observed"] <= x["rep_q95"],
                                     core_checks=len(core), core_misses=core_misses,
                                     contrast_misses=contrast_misses,
                                     worst_rhat=d["worst_rhat"], min_neff=d["min_neff"],
                                     divergences=d["divergences"],
                                     tree_ceiling_max=max(d["per_chain"]["fraction_at_tree_depth_ceiling"]),
                                     heldout_coverage=d["mass_holdout"][taxon]["coverage90"],
                                     heldout_kfm=d["mass_holdout"][taxon]["by_program"].get("KFM", {}).get("coverage90"),
                                     heldout_pisco=d["mass_holdout"][taxon]["by_program"].get("PISCO", {}).get("coverage90"),
                                     **{f"{quantity}_{part}": d[f"{taxon}:E10_{key}"][field]
                                        for quantity, key in (("density", "total"), ("mass", "mass"), ("biomass", "biomass"))
                                        for part, field in (("mean", "mean"), ("low90", "5.0%"), ("high90", "95.0%"))}))
            if len(pair) == 2:
                a, b = (pair[m] for m in ("gamma", "gamma_floor"))
                assert a["mass_data"][taxon] == b["mass_data"][taxon], "mass roster changed within pair"
                assert a["mass_holdout"][taxon]["n_groups"] == b["mass_holdout"][taxon]["n_groups"]
                assert a["mass_ppc"][taxon].keys() == b["mass_ppc"][taxon].keys()
                for label in a["mass_ppc"][taxon]:
                    assert a["mass_ppc"][taxon][label]["observed"] == b["mass_ppc"][taxon][label]["observed"], label

detail = pd.DataFrame(rows)
detail.to_csv(CSV, index=False)
lines = ["# PISCO urchin size-floor trial", "",
         "These paired fits use identical count units, mass groups, held-out station-years, seeds, and recovery-curve priors. "
         "The only model change within each pair is a shifted Gamma likelihood for PISCO urchin group means. "
         "LTER size groups are omitted from both fits; its density counts remain.", "",
         f"Status: {int(detail[['taxon','curve','holdout_seed','model']].drop_duplicates().shape[0]) if len(detail) else 0}/16 full fits available. "
         "The first full shifted-Gamma fit failed convergence and size prediction, so the other seven "
         "candidate tasks were canceled. No candidate effects are interpretable.", "",
         "The M7 core uses the original program-level spread and tail checks plus two protected/reference contrasts; "
         "the added sample-size strata are shown separately. M7 requires no contrast miss and at most 10% "
         "of core checks outside their 90% ranges. This trial uses 50 predictive draws per chain rather "
         "than the original M7 plan's 200, so it is an M7-style screen, not a formal M7 pass. "
         "M8 requires 85–95% held-out coverage per taxon.", "",
         "| Taxon | Curve | Holdout | Model | Size-stratum misses | M7 core misses (contrast) | M8 held-out coverage (KFM / PISCO) | R-hat | Tree ceiling max |",
         "|---|---|---:|---|---:|---:|---|---:|---:|"]
for taxon in ("pur", "red"):
    for curve in ("rw", "piecewise"):
        for seed in (101, 102):
            for obs in ("gamma", "gamma_floor"):
                g = detail[(detail.taxon == taxon) & (detail.curve == curve) &
                           (detail.holdout_seed == seed) & (detail.model == obs)] if len(detail) else detail
                if not len(g):
                    state = "canceled" if obs == "gamma_floor" and STOPPED_CANDIDATE else "missing"
                    lines.append(f"| {taxon} | {curve} | {seed} | {obs} | {state} | {state} | {state} | {state} | {state} |")
                    continue
                x = g.iloc[0]
                lines.append(f"| {taxon} | {curve} | {seed} | {obs} | {int(g.miss.sum())}/{len(g)} | "
                             f"{int(x.core_misses)}/{int(x.core_checks)} ({int(x.contrast_misses)}) | "
                             f"{x.heldout_coverage:.2f} ({x.heldout_kfm:.2f} / {x.heldout_pisco:.2f}) | "
                             f"{x.worst_rhat:.3f} | {x.tree_ceiling_max:.1%} |")
lines += ["", "## Ten-year model quantities", "",
          "These are latent log-scale protection contrasts from each provisional fit. They are not validated "
          "biomass effects while count and size predictive checks remain open.", "",
          "| Taxon | Curve | Holdout | Model | Density (90% interval) | Mean mass (90% interval) | Biomass (90% interval) |",
          "|---|---|---:|---|---|---|---|"]
for taxon in ("pur", "red"):
    for curve in ("rw", "piecewise"):
        for seed in (101, 102):
            for obs in ("gamma", "gamma_floor"):
                g = detail[(detail.taxon == taxon) & (detail.curve == curve) &
                           (detail.holdout_seed == seed) & (detail.model == obs)] if len(detail) else detail
                if not len(g):
                    state = "canceled" if obs == "gamma_floor" and STOPPED_CANDIDATE else "missing"
                    lines.append(f"| {taxon} | {curve} | {seed} | {obs} | {state} | {state} | {state} |")
                    continue
                x = g.iloc[0]
                if x.worst_rhat > 1.05 or x.min_neff < 400 or x.tree_ceiling_max >= 0.9:
                    lines.append(f"| {taxon} | {curve} | {seed} | {obs} | invalid fit | invalid fit | invalid fit |")
                    continue
                def fmt(quantity):
                    return (f"{getattr(x, quantity + '_mean'):+.3f} "
                            f"[{getattr(x, quantity + '_low90'):+.3f}, "
                            f"{getattr(x, quantity + '_high90'):+.3f}]")
                lines.append(f"| {taxon} | {curve} | {seed} | {obs} | "
                             f"{fmt('density')} | {fmt('mass')} | {fmt('biomass')} |")
lines += ["", "The completed shifted-Gamma fit used the same red-urchin survey units, stations, mass groups "
          "and held-out seed as its original Gamma partner. It missed all 18 size-stratum checks and "
          "six of eight core checks; PISCO held-out coverage was zero. R-hat was 100.57, minimum "
          "effective sample size was 2, and nearly all transitions reached the depth-11 ceiling. "
          "Its apparent ten-year effect is suppressed above because the posterior is unusable. "
          "The original Gamma model also fails size prediction, while the negative-binomial urchin "
          "count model remains under review. Retain density evidence separately; do not promote "
          "urchin biomass from either fit.", "",
          f"Detail: `{CSV.relative_to(ROOT)}`. Rebuild with `python3 code/joint_model/report_mass_floor.py`.", ""]
REPORT.write_text("\n".join(lines))
print("fits", detail[["taxon", "curve", "holdout_seed", "model"]].drop_duplicates().shape[0] if len(detail) else 0)
