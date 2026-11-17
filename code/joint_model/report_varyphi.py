"""Compare the prespecified mean-dependent count-dispersion trial with matched fits.

Run after copying the four full candidate JSON files to validation/varyphi_full.
Missing candidates are reported as pending, never compared as a complete batch.
"""
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
SOURCE = pd.read_csv(V / "urchin_count_source_diagnostic.csv")
TAXON = {"pur": "S. purpuratus", "red": "M. franciscanus"}
COLUMN = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
FILES = {
    "nb": ("nb_count", "nb_count"),
    "hurdle": ("hurdle_full", "hurdle"),
    "hurdle_varyphi": ("varyphi_full", "varyphi"),
}


def read_fit(model, taxon, curve):
    folder, stem = FILES[model]
    path = V / folder / f"{stem}_{taxon}_{curve}_s1.json"
    return json.loads(path.read_text()) if path.exists() else None


rows = []
fits = {}
for g in TAXON:
    for curve in ("rw", "pw"):
        peer = None
        for obs in FILES:
            fit = read_fit(obs, g, curve)
            if fit is None:
                continue
            assert fit["count_obs"] == obs and fit["curve"] == ("rw" if curve == "rw" else "piecewise")
            assert fit["taxa"] == {g: TAXON[g]}
            assert fit["n_units"][g] > 0 and g in fit["count_ppc"]
            if peer is None:
                peer = fit
            else:
                assert fit["n_units"] == peer["n_units"] and fit["mpas"] == peer["mpas"]
            fits[(g, curve, obs)] = fit
            for metric, value in fit["count_ppc"][g].items():
                statistic, program = metric.split("|", 1)
                match = SOURCE[(SOURCE.taxon == TAXON[g]) & (SOURCE.source == program)]
                assert len(match) == 1, (g, metric)
                actual = float(match[COLUMN[statistic]].iloc[0])
                observed = float(value["observed"])
                assert abs(observed - actual) <= 0.000051, (g, curve, obs, metric, observed, actual)
                if peer is not fit:
                    assert observed == peer["count_ppc"][g][metric]["observed"]
                low, high = float(value["rep_q05"]), float(value["rep_q95"])
                rows.append(dict(taxon=g, curve=curve, model=obs, program=program,
                                 statistic=statistic, observed=observed, rep_q05=low,
                                 rep_median=float(value["rep_median"]), rep_q95=high,
                                 outside90=not low <= observed <= high,
                                 direction="below" if observed < low else "above" if observed > high else "inside"))

detail = pd.DataFrame(rows, columns=["taxon", "curve", "model", "program", "statistic", "observed",
                                     "rep_q05", "rep_median", "rep_q95", "outside90", "direction"])
detail.to_csv(V / "varyphi_trial_detail.csv", index=False)
complete = len(fits) == 12
lines = ["# Urchin count-dispersion trial", "",
         "The three count models use the same retained units, sites, years and recovery-curve settings. "
         "Every observed check is verified against the source-unit audit. The candidate lets positive-count "
         "dispersion vary with the fitted unit count; it retains the hurdle zero process.", "",
         f"Status: **{'all 12 matched fits available' if complete else f'{len(fits)} of 12 matched fits available; comparison pending'}**.", "",
         "| Taxon | Curve | Count model | Worst R-hat | Minimum effective sample | Divergences | "
         "Zero-share misses | Upper-tail misses | Mixed-visit misses |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
for g in TAXON:
    for curve in ("rw", "pw"):
        for obs in FILES:
            fit = fits.get((g, curve, obs))
            if fit is None:
                lines.append(f"| {g} | {curve} | {obs} | pending | | | | | |")
                continue
            d = detail[(detail.taxon == g) & (detail.curve == curve) & (detail.model == obs)]
            misses = [int(d[d.statistic.eq(s)].outside90.sum()) for s in COLUMN]
            lines.append(f"| {g} | {curve} | {obs} | {fit['worst_rhat']:.3f} | "
                         f"{fit['min_neff']:.0f} | {fit['divergences']} | "
                         f"{misses[0]}/3 | {misses[1]}/3 | {misses[2]}/3 |")
if complete:
    lines += ["", "| Model | Empty units outside 90% | Upper tails outside 90% | Mixed visits outside 90% |",
              "|---|---:|---:|---:|"]
    for obs in FILES:
        d = detail[detail.model.eq(obs)]
        misses = [int(d[d.statistic.eq(s)].outside90.sum()) for s in COLUMN]
        lines.append(f"| {obs} | {misses[0]}/12 | {misses[1]}/12 | {misses[2]}/12 |")
    lines += ["", "The upper-tail misses differ in size. Percent differences below compare the observed "
              "99th percentile with the candidate's replicated median; they do not change the stated gate.", "",
              "| Taxon | Curve | Program | Observed versus replicated median | Position relative to 90% range |",
              "|---|---|---|---:|---|"]
    for _, r in detail[(detail.model == "hurdle_varyphi") & (detail.statistic == "q99_count")].iterrows():
        relation = ("inside" if not r.outside90 else
                    f"{abs(100 * (r.observed / (r.rep_q05 if r.direction == 'below' else r.rep_q95) - 1)):.1f}% {r.direction}")
        lines.append(f"| {r.taxon} | {r.curve} | {r.program} | "
                     f"{100 * (r.observed / r.rep_median - 1):+.1f}% | {relation} |")
    lines += ["", "The candidate's ten-year E10 is a change in latent positive-count intensity. "
              "It is not directly comparable with the negative-binomial change in expected observed density. "
              "A lower predictive miss count alone is insufficient: inspect the direction of every miss, "
              "within-visit dispersion by count level, held-out counts and known-zero calibration before adopting a model.", ""]
else:
    lines += ["", "Do not interpret a partial batch as a model comparison.", ""]
lines += [f"Detail: `{(V / 'varyphi_trial_detail.csv').relative_to(ROOT)}`. "
          "Rebuild with `python3 code/joint_model/report_varyphi.py`.", ""]
(BASE / "REPORT_varyphi_trial.md").write_text("\n".join(lines))
print("full fits", len(fits), "of 12; source-checked statistics", len(detail))
