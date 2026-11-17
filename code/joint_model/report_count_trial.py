"""Compare negative-binomial and hurdle urchin fits on identical retained units.

Run after copying full arrays into validation/nb_count and validation/hurdle_full.
An incomplete report says so; it does not silently compare a subset.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "outputs/joint_model_20261109/validation"
source = pd.read_csv(V / "urchin_count_source_diagnostic.csv")
source_taxon = {"pur": "S. purpuratus", "red": "M. franciscanus"}
source_column = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
records = []
fits = {}
details = []
for g in ("pur", "red"):
    for curve in ("rw", "pw"):
        pair = {}
        for obs, folder, stem in (("nb", "nb_count", "nb_count"), ("hurdle", "hurdle_full", "hurdle")):
            p = V / folder / f"{stem}_{g}_{curve}_s1.json"
            if p.exists():
                d = json.loads(p.read_text())
                assert d["count_obs"] == obs and d["curve"] == ("rw" if curve == "rw" else "piecewise")
                assert d["n_units"][g] > 0 and g in d.get("count_ppc", {})
                for metric, value in d["count_ppc"][g].items():
                    stat, program = metric.split("|", 1)
                    match = source[(source.taxon == source_taxon[g]) & (source.source == program)]
                    assert len(match) == 1, (g, metric)
                    expected = float(match[source_column[stat]].iloc[0])
                    assert abs(float(value["observed"]) - expected) <= 0.000051, (p, metric, expected)
                pair[obs] = d
            else:
                records.append(dict(taxon=g, curve=curve, model=obs, file=str(p.relative_to(ROOT)), status="missing"))
        if len(pair) == 2:
            a, b = pair["nb"], pair["hurdle"]
            assert a["n_units"] == b["n_units"] and a["mpas"] == b["mpas"]
            for metric in a["count_ppc"][g]:
                x, y = a["count_ppc"][g][metric], b["count_ppc"][g][metric]
                assert x["observed"] == y["observed"], (g, curve, metric)
        for obs, d in pair.items():
            bad = [name for name, v in d["count_ppc"][g].items() if not (v["rep_q05"] <= v["observed"] <= v["rep_q95"])]
            for metric, v in d["count_ppc"][g].items():
                details.append(dict(taxon=g, curve=curve, model=obs, metric=metric,
                                    observed=v["observed"], replicated_median=v["rep_median"],
                                    replicated_q05=v["rep_q05"], replicated_q95=v["rep_q95"],
                                    outside_90=metric in bad,
                                    median_gap=v["observed"] - v["rep_median"]))
            e = d[f"{g}:E10_total"]
            records.append(dict(taxon=g, curve=curve, model=obs, status="available", units=d["n_units"][g],
                                worst_rhat=d["worst_rhat"], min_neff=d["min_neff"], divergences=d["divergences"],
                                E10=e["mean"], E10_low=e["5.0%"], E10_high=e["95.0%"],
                                predictive_misses=len(bad), missed_metrics="; ".join(bad)))
            fits[(g, curve, obs)] = d

df = pd.DataFrame(records)
df.to_csv(V / "count_trial_summary.csv", index=False)
pd.DataFrame(details).to_csv(V / "count_trial_detail.csv", index=False)
complete = len(fits) == 8
lines = ["# Urchin count observation-model trial", "",
         "Both models use the same retained survey units, sites, years and curve priors. The observed diagnostic statistics are checked against the independent source-unit audit before interpreting this table. This is review work; no paper result is replaced.", "",
         "The negative-binomial E10 is a change in expected count density. In the hurdle model, E10 changes the latent positive-count intensity; its expected observed count also depends on the zero probability and truncation. The two E10 columns below are therefore not yet the same biological quantity. A model-based observed-count bridge is needed before comparing their effects.", "",
         "| Taxon | Curve | Model | Units | R-hat | Minimum effective sample | Divergences | Ten-year model-intensity change, log scale | Predictive misses of 9 |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
for r in df.itertuples():
    if r.status == "missing":
        lines.append(f"| {r.taxon} | {r.curve} | {r.model} | pending | | | | | |")
    else:
        lines.append(f"| {r.taxon} | {r.curve} | {r.model} | {r.units} | {r.worst_rhat:.3f} | {r.min_neff:.0f} | {r.divergences} | {r.E10:+.2f} [{r.E10_low:+.2f}, {r.E10_high:+.2f}] | {r.predictive_misses} |")
lines += ["", "Status: **" + ("all eight fits available" if complete else "incomplete; no model comparison yet") + "**.", "",
          "A lower miss count alone does not establish a usable model. Check each program's zero share, count tail and within-zone repeat-survey mixture, plus held-out prediction and known-zero calibration. Convergence and both curve priors must pass before any biological claim changes.", "",
          "Machine-readable summary and per-program diagnostic: `validation/count_trial_summary.csv` and "
          "`validation/count_trial_detail.csv`. Source-statistic gate: `code/joint_model/check_count_ppc_source.py`."]
if complete:
    detail = pd.DataFrame(details)
    z = detail[detail.metric.str.startswith("zero_share|")]
    q = detail[detail.metric.str.startswith("q99_count|")]
    hzero = z[z.model.eq("hurdle")]
    hq = q[q.model.eq("hurdle")]
    lines += ["", f"Across both taxa, three programs and two curve priors, the hurdle model misses "
              f"{int(hzero.outside_90.sum())} of {len(hzero)} empty-unit checks but "
              f"{int(hq.outside_90.sum())} of {len(hq)} upper-tail checks. "
              f"Observed upper tails are below the model's replicated 90% range in "
              f"{int((hq.observed < hq.replicated_q05).sum())} of {len(hq)} cases. "
              "Thus the hurdle repairs zero frequency but leaves a consistent count-spread mismatch. "
              "The within-visit conditional-variance audit identifies high-count overdispersion as a candidate source "
              "(`REPORT_urchin_dispersion.md`). No count likelihood is adopted from this comparison.", ""]
(ROOT / "outputs/joint_model_20261109/REPORT_count_trial.md").write_text("\n".join(lines) + "\n")
print("complete", complete, "fits", len(fits))
