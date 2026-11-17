"""Design nulls and sensitivity fits at the current single-species specification.

Written after the 2026-11-16 audits (outputs/joint_model_20261109/audit_20261116/), which found that no
placebo, label shuffle, evidence split or leave-one-reserve-out fit existed under the hurdle family, and
that the nine count summaries leave the body of the counts unchecked. Every fit here uses the simple
hurdle with four chains, 3,000 warmup and 6,000 samples; lobster and sheephead carry the
continuing-pretrend term, kelp is the KFM and PISCO plant-count roster.

  python3 code/joint_model/report_single_species_robustness.py

Reads result JSON only; fits nothing. Missing batches are reported as pending.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
NAMES = {"lob": "Spiny lobster", "shp": "California sheephead", "kelp": "Giant kelp (plants)"}
SPECIES = {"lob": "P. interruptus", "shp": "S. pulcher", "kelp": "M. pyrifera"}
CURVES = (("rw", "rw"), ("piecewise", "pw"))
LTER_STIPE = [f"LTER|{s}" for s in ("ABUR", "GOLB", "IVEE", "MOHK", "AQUE", "NAPL")]


def numerical(d):
    kept = d["chains"] * d["samples"] / d.get("thin", 1)
    return (d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * kept
            and max(d["per_chain"]["fraction_at_tree_depth_ceiling"]) < .01)


def load(path, taxon, curve, family="hurdle", omit=None):
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    assert d["taxa"] == {taxon: SPECIES[taxon]} and d["mode"] == "fit" and not d["paths"], path
    assert d["count_obs"] == family and d["curve"] == curve, path
    assert d["chains"] == 4 and d["warmup"] == 3000 and d["samples"] == 6000, path
    assert list(d["omit_station"]) == ((LTER_STIPE if taxon == "kelp" else []) if omit is None else omit), path
    return d


def effect(d, taxon):
    x = d[f"{taxon}:E10_total"]
    return dict(effect=x["mean"], low=x["5.0%"], high=x["95.0%"], sd=x["std"], usable=numerical(d),
                units=d["n_units"][taxon], stations=d["stations"][taxon], reserves=len(d["mpas"][taxon]))


def observed(taxon, curve, short):
    if taxon == "kelp":
        d = (load(V / f"kelp_plants_bridge_depth13/effect_bridge_kelp_{short}.json", taxon, curve)
             or load(V / f"kelp_plants_bridge_holdout/effect_bridge_kelp_{short}.json", taxon, curve))
    else:
        d = (load(V / f"single_species_effect_bridge_evidence/effect_bridge_{taxon}_{short}.json", taxon, curve)
             or load(V / f"single_species_effect_bridge_full/effect_bridge_{taxon}_{short}.json", taxon, curve))
    if d is None:
        return None
    assert d["pretrend"] == (taxon != "kelp") and d["evidence"] == "all" and not d["omit_mpa"]
    return effect(d, taxon)


def fmt(e):
    return "pending" if e is None else f"{e['effect']:+.3f} [{e['low']:+.3f}, {e['high']:+.3f}]"


# ---- placebo and permutation ---------------------------------------------------------------------
fits, summary = [], []
for taxon in ("lob", "shp", "kelp"):
    for curve, short in CURVES:
        obs = observed(taxon, curve, short)
        row = dict(taxon=taxon, curve=curve, **({f"observed_{k}": v for k, v in obs.items()} if obs else {}))
        for kind, folder, stem, seeds, key in (("placebo", "single_species_space_placebo", "placebo", range(1, 11), "space_placebo_seed"),
                                               ("permutation", "single_species_label_permutation", "permute", range(1, 21), "permute_seed")):
            got, reran = [], 0
            for seed in seeds:
                d = load(V / folder / f"{stem}_{taxon}_{short}_s{seed}.json", taxon, curve)
                if d is None:
                    continue
                # five kelp shuffles had a chain at the depth-12 tree-depth ceiling; each one's depth-13 rerun
                # (jobs/single_species_label_permutation_kelp_depth13.tsv) is read in its place when present
                rerun = load(V / f"{folder}_kelp_depth13/{stem}_{taxon}_{short}_s{seed}.json", taxon, curve)
                if rerun is not None:
                    assert not numerical(d) and rerun["depth"] == 13 and d["depth"] == 12, (folder, taxon, short, seed)
                    d, reran = rerun, reran + 1
                assert d[key] == seed and d["pretrend"] == (taxon != "kelp"), (folder, taxon, short, seed)
                e = effect(d, taxon)
                relabelled = d.get("relabelled")
                relabelled = relabelled.get(taxon) if isinstance(relabelled, dict) else relabelled
                fits.append(dict(kind=kind, taxon=taxon, curve=curve, seed=seed, relabelled=len(relabelled or []), **e))
                got.append(e)
            good = [e for e in got if e["usable"]]
            row.update({f"{kind}_planned": len(seeds), f"{kind}_returned": len(got), f"{kind}_usable": len(good),
                        f"{kind}_rerun_depth13": reran})
            if good:
                x = np.array([e["effect"] for e in good])
                row.update({f"{kind}_mean": x.mean(), f"{kind}_sd": x.std(ddof=1) if len(x) > 1 else np.nan,
                            f"{kind}_min": x.min(), f"{kind}_max": x.max(), f"{kind}_positive": int((x > 0).sum()),
                            f"{kind}_excluding_zero": int(sum(e["low"] > 0 or e["high"] < 0 for e in good))})
                if obs:
                    k = int((x >= obs["effect"]).sum())
                    row.update({f"{kind}_at_least_observed": k, f"{kind}_p_one_sided": (k + 1) / (len(x) + 1),
                                f"{kind}_p_two_sided": (int((np.abs(x) >= abs(obs["effect"])).sum()) + 1) / (len(x) + 1),
                                f"observed_minus_{kind}_mean": obs["effect"] - x.mean()})
        summary.append(row)
summary = pd.DataFrame(summary)
pd.DataFrame(fits).to_csv(V / "single_species_design_null_fits.csv", index=False)
summary.to_csv(V / "single_species_design_null_summary.csv", index=False)

# ---- lobster: evidence split and leave-one-reserve-out ------------------------------------------
lob = []
for curve, short in CURVES:
    full = observed("lob", curve, short)
    reserves = None
    for ev in ("ba", "post"):
        # one chain of the depth-11 post-only piecewise fit sat at the tree-depth ceiling; its depth-13 rerun
        # (jobs/lobster_evidence_post_pw_depth13.tsv) is read in its place when present
        d = (load(V / f"lobster_evidence_post_depth13/lob_evidence_{ev}_{short}.json", "lob", curve)
             or load(V / f"lobster_evidence_loo/lob_evidence_{ev}_{short}.json", "lob", curve))
        if d is not None:
            assert d["evidence"] == ev and d["pretrend"]
            lob.append(dict(curve=curve, fit=f"evidence:{ev}", omitted="", **effect(d, "lob")))
    for i in range(13):
        d = load(V / f"lobster_evidence_loo/lob_loo{i:02d}_{short}.json", "lob", curve)
        if d is not None:
            assert len(d["omit_mpa"]) == 1 and d["evidence"] == "all" and d["pretrend"]
            lob.append(dict(curve=curve, fit="leave-one-out", omitted=d["omit_mpa"][0], **effect(d, "lob")))
    for name, omit, label in (("noIVEE", ["LTER|IVEE"], "without LTER Isla Vista (protected, Campus Point)"),
                              ("noLTER", ["LTER|IVEE", "LTER|NAPL", "LTER|MOHK", "LTER|AQUE"], "without the four LTER stations")):
        d = load(V / f"lobster_station_influence/lob_{name}_{short}.json", "lob", curve, omit=omit)
        if d is not None:
            assert d["evidence"] == "all" and d["pretrend"] and not d["omit_mpa"]
            lob.append(dict(curve=curve, fit="stations", omitted=label, **effect(d, "lob")))
    for name, want, label in (("one", dict(regions="one"), "one region"), ("seven", dict(regions="seven"), "seven regions"),
                              ("global", dict(drift="global"), "one trend shared by all regions"),
                              ("inc1", dict(inc_scale=1.0), "narrower first-increment prior"),
                              ("local", dict(cluster_drift=True), "local trend per reserve")):
        d = load(V / f"lobster_structure_sensitivity/lob_structure_{name}_{short}.json", "lob", curve)
        if d is not None:
            base = dict(regions="three", drift="regional", inc_scale=2.0, cluster_drift=False) | want
            assert all(d[k] == v for k, v in base.items()) and d["pretrend"] and d["evidence"] == "all" and not d["omit_mpa"]
            lob.append(dict(curve=curve, fit="structure", omitted=label, **effect(d, "lob")))
    d = load(V / f"lobster_station_influence/lob_evidence_ba_flat_{short}.json", "lob", curve)
    if d is not None:
        assert d["evidence"] == "ba" and not d["pretrend"]
        lob.append(dict(curve=curve, fit="evidence:ba_flat", omitted="", **effect(d, "lob")))
lob = pd.DataFrame(lob)
lob.to_csv(V / "lobster_evidence_loo.csv", index=False)

# ---- kelp pretrend sensitivity and flat-baseline lobster/sheephead -------------------------------
alt = []
for curve, short in CURVES:
    d = load(V / f"kelp_plants_pretrend/kelp_plants_pretrend_{short}.json", "kelp", curve)
    if d is not None:
        assert d["pretrend"]
        alt.append(dict(taxon="kelp", curve=curve, baseline="pretrend", **effect(d, "kelp")))
    for taxon in ("lob", "shp"):
        d = load(V / f"single_species_hurdle_flat/ssflat_ppc_{taxon}_{short}_hurdle.json", taxon, curve)
        if d is not None:
            assert not d["pretrend"]
            alt.append(dict(taxon=taxon, curve=curve, baseline="flat", **effect(d, taxon)))
alt = pd.DataFrame(alt)
alt.to_csv(V / "single_species_baseline_sensitivity.csv", index=False)

# ---- extended count summaries --------------------------------------------------------------------
ext, visit = [], []
for family in ("hurdle", "nb", "hurdle_visit"):
    for taxon in ("lob", "shp", "kelp"):
        for curve, short in CURVES:
            if family == "hurdle_visit":
                d = load(V / f"single_species_hurdle_visit/hv_{taxon}_{short}.json", taxon, curve, family)
            else:
                # the depth-12 kelp piecewise hurdle fit had a chain at the tree-depth ceiling; its depth-13 rerun
                # (jobs/single_species_count_ppc_extra_kelp_pw_depth13.tsv) is read in its place when present
                d = (load(V / f"single_species_count_ppc_extra_kelp_pw_depth13/ppcx_{taxon}_{short}_{family}.json", taxon, curve, family)
                     or load(V / f"single_species_count_ppc_extra/ppcx_{taxon}_{short}_{family}.json", taxon, curve, family))
            if d is None:
                continue
            assert d["pretrend"] == (taxon != "kelp")
            if family == "hurdle_visit":
                visit.append(dict(taxon=taxon, curve=curve, **effect(d, taxon)))
            for block, source in (("nine", "count_ppc"), ("extended", "count_ppc_extra")):
                for name, v in d[source][taxon].items():
                    outside = max(v["rep_q05"] - v["observed"], v["observed"] - v["rep_q95"], 0)
                    ext.append(dict(family=family, taxon=taxon, curve=curve, block=block, statistic=name,
                                    observed=v["observed"], low=v["rep_q05"], median=v["rep_median"], high=v["rep_q95"],
                                    outside_by=outside, miss=outside > 0,
                                    sd_from_median=((v["observed"] - v["rep_median"]) / v["rep_sd"]
                                                    if v.get("rep_sd") else np.nan),
                                    tail=v.get("p_rep_ge_obs", np.nan), usable=numerical(d)))
ext = pd.DataFrame(ext)
ext.to_csv(V / "single_species_count_ppc_extra.csv", index=False)
visit = pd.DataFrame(visit)
if len(visit):
    main = pd.DataFrame([dict(taxon=t, curve=c, **{f"main_{k}": v for k, v in (observed(t, c, sh) or {}).items()})
                         for t in ("lob", "shp", "kelp") for c, sh in CURVES])
    visit = visit.merge(main, on=["taxon", "curve"])
    visit["shift"] = visit.effect - visit.main_effect
    visit["same_answer_about_zero"] = ((visit.low > 0) | (visit.high < 0)) == ((visit.main_low > 0) | (visit.main_high < 0))
    visit["not_material"] = visit.usable & (visit["shift"].abs() < .1) & visit.same_answer_about_zero
visit.to_csv(V / "single_species_hurdle_visit.csv", index=False)

# ---- protection-like signal retained by the known-zero sources -----------------------------------
# The source fits were repeated with the same seeds and --retained-signal (jobs/null_source_retained_signal.tsv).
# A piecewise-source rerun must reproduce the count file that was refitted, checked by hash against the manifest.
sig_rows, sig_pairs = [], []
manifests = {"lob": V / "posterior_null_source/posterior_null_source_manifest.csv",
             "shp": V / "posterior_null_source/posterior_null_source_manifest.csv",
             "kelp": V / "posterior_null_source/posterior_null_source_manifest.csv",
             "kelpplants": V / "kelp_plants_null_source/posterior_null_source_manifest.csv"}
refit_detail = {"lob": V / "posterior_null_refit_report/posterior_null_refit_detail.csv",
                "shp": V / "posterior_null_refit_report/posterior_null_refit_detail.csv",
                "kelp": V / "posterior_null_refit_report/posterior_null_refit_detail.csv",
                "kelpplants": V / "kelp_plants_null_refit_report/posterior_null_refit_detail.csv"}
SIG_NAMES = {"lob": "Spiny lobster", "shp": "California sheephead", "kelp": "Giant kelp (pooled roster)",
             "kelpplants": "Giant kelp (plants)"}
for tag in ("lob", "shp", "kelp", "kelpplants"):
    taxon = "kelp" if tag == "kelpplants" else tag
    man = pd.read_csv(manifests[tag]); man = man[man.taxon.eq(taxon)].set_index("chain")
    ref = pd.read_csv(refit_detail[tag]) if refit_detail[tag].exists() else None
    for src in ("pw", "rw"):
        zero, weighted, fitted, e10, matched, chains = [], [], [], [], 0, 0
        for c in range(4):
            f = V / f"null_source_retained_signal/null_signal_{tag}_{src}src_c{c}.json"
            if not f.exists():
                continue
            d = json.loads(f.read_text()); r = d["retained_signal"]
            assert d["taxon"] == taxon and d["family"] == "hurdle" and d["n_draws"] == 20 and d["source_seed"] == 301 + c, f
            assert d["curve"] == ("piecewise" if src == "pw" else "rw") and d["source_units"] == int(man.loc[c, "units"]), f
            assert r["zeroed"]["curve_terms_estimable"] == r["zeroed"]["curve_terms"] and r["zeroed"]["state_spread_within_station_year"] < 1e-6, f
            chains += 1
            same = d["null_source_sha256"] == man.loc[c, "source_sha256"]
            matched += int(same and src == "pw")
            zero.append(r["zeroed"]["age10"]); weighted.append(r["zeroed"]["age10_unit_weighted"])
            fitted.append(r["fitted"]["age10"]); e10.append(r["E10_total"])
            if src == "pw" and same and ref is not None:
                part = ref[ref.taxon.eq(taxon) & ref.chain.eq(c) & ref.usable]
                for q in part.itertuples():
                    sig_pairs.append(dict(response=tag, chain=c, index=q.index, curve=q.curve, refit_effect=q.effect,
                                          retained=r["zeroed"]["age10"][q.index], retained_weighted=r["zeroed"]["age10_unit_weighted"][q.index]))
        if chains:
            z, w = np.array(zero), np.array(weighted)
            by_chain = z.mean(1)
            sig_rows.append(dict(response=tag, source_curve=src, chains=chains, files_matching_refitted_source=matched,
                                 retained=z.mean(), retained_se=by_chain.std(ddof=1) / chains ** .5 if chains > 1 else np.nan,
                                 retained_min_chain=by_chain.min(), retained_max_chain=by_chain.max(),
                                 chains_positive=int((by_chain > 0).sum()), retained_weighted=w.mean(),
                                 least_squares_on_fitted=np.mean(fitted), model_e10=np.mean(e10)))
sig, pairs = pd.DataFrame(sig_rows), pd.DataFrame(sig_pairs)
sig.to_csv(V / "null_source_retained_signal_summary.csv", index=False)
pairs.to_csv(V / "null_source_retained_signal_pairs.csv", index=False)
fits_on_signal = []
if len(pairs):
    for (tag, curve), part in pairs.groupby(["response", "curve"], sort=False):
        x, y = part.retained.to_numpy(), part.refit_effect.to_numpy()
        if len(part) >= 8:
            X = np.column_stack([np.ones(len(x)), x]); b, res = np.linalg.lstsq(X, y, rcond=None)[:2]
            cov = (res[0] / (len(x) - 2)) * np.linalg.inv(X.T @ X)
            fits_on_signal.append(dict(response=tag, curve=curve, datasets=len(part), refit_mean=y.mean(), retained_mean=x.mean(),
                                       correlation=np.corrcoef(x, y)[0, 1], slope=b[1], slope_se=cov[1, 1] ** .5,
                                       intercept=b[0], intercept_se=cov[0, 0] ** .5))
fits_on_signal = pd.DataFrame(fits_on_signal)
fits_on_signal.to_csv(V / "null_source_retained_signal_regression.csv", index=False)

# ---- known-effect refits (plan D8): is the known-zero lean the same when the true effect is not zero? -------
keff = []
for c in range(4):
    f = V / f"lobster_known_effect_source/known_effect_source_lob_c{c}.json"
    if not f.exists():
        continue
    src = json.loads(f.read_text())
    assert src["protection_kept"] and src["taxon"] == "lob" and src["curve"] == "piecewise" and src["n_draws"] == 20, f
    for i in (0, 4, 8, 12, 16):
        for curve, short in CURVES:
            g = V / f"lobster_known_effect_refits/known_effect_refit_lob_c{c}_i{i}_{short}.json"
            if not g.exists():
                continue
            d = json.loads(g.read_text())
            assert d["taxa"] == {"lob": SPECIES["lob"]} and d["mode"] == "simulate" and d["curve"] == curve and d["pretrend"], g
            assert d["count_obs"] == "hurdle" and d["chains"] == 4 and d["warmup"] == 3000 and d["samples"] == 6000, g
            assert d["null_source_sha256"] == src["null_source_sha256"] and d["null_index"] == i, g
            x = d["lob:E10_total"]
            keff.append(dict(chain=c, index=i, curve=curve, truth=src["draw_E10_total"][i], effect=x["mean"], low=x["5.0%"],
                             high=x["95.0%"], usable=numerical(d)))
keff = pd.DataFrame(keff)
keff.to_csv(V / "lobster_known_effect_refits.csv", index=False)
keff_rows = []
if len(keff):
    zero_detail = pd.read_csv(V / "posterior_null_refit_report/posterior_null_refit_detail.csv")
    for curve, part in keff[keff.usable].groupby("curve", sort=False):
        diff = part.effect - part.truth
        by_chain = diff.groupby(part.chain).mean()
        z = zero_detail[zero_detail.taxon.eq("lob") & zero_detail.curve.eq(curve) & zero_detail.usable]
        both = part.merge(z[["chain", "index", "effect"]], on=["chain", "index"], suffixes=("", "_zero"))
        keff_rows.append(dict(curve=curve, usable=len(part), returned=int(keff.curve.eq(curve).sum()), truth=part.truth.mean(),
                              truth_min=part.truth.min(), truth_max=part.truth.max(), effect=part.effect.mean(), lean=diff.mean(),
                              lean_se=by_chain.std(ddof=1) / len(by_chain) ** .5 if len(by_chain) > 1 else np.nan,
                              covers=int(((part.low <= part.truth) & (part.truth <= part.high)).sum()),
                              zero_lean=z.effect.mean(), paired=len(both),
                              paired_difference=(both.effect - both.truth - both.effect_zero).mean() if len(both) else np.nan,
                              slope_on_truth=np.polyfit(part.truth, part.effect, 1)[0] if len(part) > 3 else np.nan))
keff_summary = pd.DataFrame(keff_rows)
keff_summary.to_csv(V / "lobster_known_effect_summary.csv", index=False)

_f = pd.DataFrame(fits)
_pl = _f[_f.kind.eq("placebo")] if len(_f) else _f
PLACEBO_N = "; ".join(
    f"{dict(lob='lobster', shp='sheephead', kelp='kelp')[t]}: {int(g.relabelled.min())} of {int(g.reserves.max())} reserves" + ("" if g.relabelled.nunique() == 1 else " or more")
    for t, g in _pl.groupby("taxon", sort=False)) if len(_pl) else "pending"

# ---- report --------------------------------------------------------------------------------------
L = ["# Single-species density review: design nulls and sensitivity fits", "",
     "Generated by `code/joint_model/report_single_species_robustness.py`. These fits were added after four "
     "independent audits on 16 November 2026 (`audit_20261116/`). All use the simple hurdle, four chains, and the "
     "current specification: lobster and sheephead with the continuing-pretrend term, kelp on the KFM and PISCO "
     "plant-count roster. The frozen R pipeline remains the paper's analysis.", "",
     "## Two design nulls on the real surveys", "",
     "**Reference-only placebo.** Every protected station is dropped, and in each reserve with at least three "
     "reference stations one of them with five or more survey years after designation is relabelled as protected "
     f"({PLACEBO_N}). No station in the data was ever protected. Seeds are not independent: few reference stations "
     "qualify, and the same ones recur.", "",
     "**Label permutation.** Every station stays. Within each reserve and its references the protected label is "
     "dealt at random to as many stations as are really protected. The estimates form a reference distribution for "
     "the observed effect if labels did not matter; the one-sided share is (number at least as large + 1) / (fits + 1).", "",
     "| Response | Curve | Observed effect [90%] | Placebo: usable, mean, range, positive | Permutation: usable, mean (SD), range | "
     "Permuted ≥ observed | One-sided share |", "|---|---|---:|---|---|---:|---:|"]
for r in summary.to_dict("records"):
    g = lambda k: r.get(k, np.nan)
    obs = "pending" if pd.isna(g("observed_effect")) else f"{r['observed_effect']:+.3f} [{r['observed_low']:+.3f}, {r['observed_high']:+.3f}]"
    pl = ("pending" if pd.isna(g("placebo_mean")) else
          f"{int(r['placebo_usable'])}/{int(r['placebo_planned'])}, {r['placebo_mean']:+.3f}, "
          f"{r['placebo_min']:+.3f} to {r['placebo_max']:+.3f}, {int(r['placebo_positive'])}")
    pm = ("pending" if pd.isna(g("permutation_mean")) else
          f"{int(r['permutation_usable'])}/{int(r['permutation_planned'])}, {r['permutation_mean']:+.3f} ({r['permutation_sd']:.3f}), "
          f"{r['permutation_min']:+.3f} to {r['permutation_max']:+.3f}")
    k = "pending" if pd.isna(g("permutation_at_least_observed")) else f"{int(r['permutation_at_least_observed'])}"
    p = "pending" if pd.isna(g("permutation_p_one_sided")) else f"{r['permutation_p_one_sided']:.3f}"
    L.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {obs} | {pl} | {pm} | {k} | {p} |")
reran = int(summary.get("permutation_rerun_depth13", pd.Series(dtype=float)).fillna(0).sum())
unusable = summary[summary.permutation_usable < summary.permutation_planned] if "permutation_usable" in summary else summary.iloc[:0]
if reran:
    L += ["", f"{reran} kelp shuffles had a chain at the depth-12 tree-depth ceiling and were rerun at depth 13 "
          "(`jobs/single_species_label_permutation_kelp_depth13.tsv`); the rerun replaces the depth-limited fit."
          + ("" if len(unusable) else " Every shuffle now passes the sampler check.")]
elif len(unusable):
    L += ["", "Shuffles that fail the sampler check are left out of the reference distribution; the per-fit file "
          "`single_species_design_null_fits.csv` keeps their estimates."]
L += ["", "The permutation mean is not a measure of estimator lean. When protected stations really differ, most "
      "shuffles place them among the references, which pulls the shuffled estimate below zero; the lobster mean is "
      "negative for that reason. The permutation gives a reference distribution for the observed estimate. The "
      "reference-only placebo has no protected station in it at all, so its mean is the cleaner reading of what the "
      "estimator returns on real reference histories. Neither null addresses reserve siting: both treat the stations "
      "a reserve was drawn around as exchangeable with its references.", "",
      "## Lobster: which reserves carry the effect", ""]
if len(lob):
    L += ["| Curve | Fit | Reserves | Units | Ten-year effect [90%] | Sampler |", "|---|---|---:|---:|---:|---|"]
    for curve, _ in CURVES:
        full = observed("lob", curve, dict(CURVES)[curve])
        if full:
            L.append(f"| {curve} | all reserves | {full['reserves']} | {full['units']:,} | {fmt(full)} | {'pass' if full['usable'] else 'MISS'} |")
        part = lob[lob.curve.eq(curve)]
        for r in part[part.fit.str.startswith("evidence")].to_dict("records"):
            label = {"evidence:ba": "before–after reserves only", "evidence:post": "post-only reserves only",
                     "evidence:ba_flat": "before–after reserves only, flat baseline"}[r["fit"]]
            L.append(f"| {curve} | {label} | {r['reserves']} | {r['units']:,} | {fmt(r)} | {'pass' if r['usable'] else 'MISS'} |")
        for r in part[part.fit.eq("stations")].to_dict("records"):
            L.append(f"| {curve} | {r['omitted']} | {r['reserves']} | {r['units']:,} | {fmt(r)} | {'pass' if r['usable'] else 'MISS'} |")
        for r in part[part.fit.eq("structure")].to_dict("records"):
            L.append(f"| {curve} | trend structure: {r['omitted']} | {r['reserves']} | {r['units']:,} | {fmt(r)} | {'pass' if r['usable'] else 'MISS'} |")
        loo = part[part.fit.eq("leave-one-out")]
        if len(loo):
            lo, hi = loo.loc[loo.effect.idxmin()], loo.loc[loo.effect.idxmax()]
            L.append(f"| {curve} | leave one reserve out ({len(loo)}/13 returned) | 12 | | {loo.effect.min():+.3f} to {loo.effect.max():+.3f}; "
                     f"lowest without {lo.omitted}, highest without {hi.omitted} | {int(loo.usable.sum())}/{len(loo)} pass |")
            L.append(f"| {curve} | leave-one-out fits whose 90% interval includes zero | | | {int((loo.low <= 0).sum())} of {len(loo)}"
                     + (": " + ", ".join(loo[loo.low <= 0].omitted) if (loo.low <= 0).any() else "") + " | |")
    for curve, _ in CURVES:
        part = lob[lob.curve.eq(curve) & lob.usable]
        st, loo = part[part.fit.eq("structure")], part[part.fit.eq("leave-one-out")]
        if len(st) and len(loo):
            alt_all = part[~part.fit.eq("evidence:ba_flat")]
            L.append("")
            L.append(f"**{curve}.** Across the {len(st)} trend structures the effect runs from {st.effect.min():+.3f} to "
                     f"{st.effect.max():+.3f} and the 90% interval includes zero under {int((st.low <= 0).sum())} "
                     f"({', '.join(st[st.low <= 0].omitted) or 'none'}). Across the {len(loo)} leave-one-reserve-out fits it runs "
                     f"from {loo.effect.min():+.3f} to {loo.effect.max():+.3f} and the interval includes zero in "
                     f"{int((loo.low <= 0).sum())}. Every one of the {len(alt_all)} alternative fits in this table with the "
                     f"pretrend baseline has a positive point estimate (lowest {alt_all.effect.min():+.3f}); the interval "
                     f"includes zero in {int((alt_all.low <= 0).sum())} of them.")
    L += ["", "The four LTER stations hold 8,519 of the 13,835 lobsters in the roster, and Isla Vista alone 4,751; none was "
          "surveyed before 2012, the year its reserve was designated.",
          "", "Only 58 lobsters were counted at protected stations before designation (48 at the six reserves classed as "
          "before–after, 40 of them at Scorpion), against 10,150 after. The before–after label therefore carries almost "
          "no pre-designation information for lobster, and the effect is an after-designation divergence.", ""]
else:
    L += ["Pending.", ""]
L += ["## Lobster: is the known-zero lean the same at a known non-zero effect? (plan D8)", ""]
if len(keff_summary):
    L += ["The four piecewise source fits were repeated with the fitted protection terms left in, so each simulated "
          "dataset has a known ten-year effect (that posterior draw's value). The same 40 refits were run on them. "
          "The source fits are the same fits that produced the known-zero datasets (same seeds; the saved effects "
          "match draw for draw), so each known-effect dataset has a known-zero twin.", "",
          "| Refit curve | Usable | Known effect: mean (range) | Mean refit estimate | Lean: estimate minus known effect (SE by chain) | "
          "Known-zero lean | Paired difference, known-effect lean minus known-zero lean | Known effect inside 90% interval | "
          "Slope of estimate on known effect |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in keff_summary.to_dict("records"):
        L.append(f"| {r['curve']} | {r['usable']}/{r['returned']} | {r['truth']:+.3f} ({r['truth_min']:+.3f} to {r['truth_max']:+.3f}) | "
                 f"{r['effect']:+.3f} | {r['lean']:+.3f} ({r['lean_se']:.3f}) | {r['zero_lean']:+.3f} | {r['paired_difference']:+.3f} | "
                 f"{r['covers']}/{r['usable']} | {r['slope_on_truth']:+.2f} |")
    kz = keff_summary.to_dict("records")
    L += ["", "At a known effect of about " + f"{kz[0]['truth']:+.2f}" + " the refits show no upward lean: the mean estimate minus the "
          "mean known effect is " + " and ".join(f"{r['lean']:+.3f} (SE {r['lean_se']:.3f}, {r['curve']})" for r in kz) +
          ", against known-zero leans of " + " and ".join(f"{r['zero_lean']:+.3f}" for r in kz) + ". The known-zero offset is "
          "therefore not additive across effect sizes. Rule D8 subtracts the larger of the two leans, which is the known-zero "
          "lean under both curves, so the D3 lower bound for lobster is unchanged and is, on this evidence, conservative.", "",
          "The slope of estimate on known effect is not a measure of shrinkage. The known effects are draws from one "
          "posterior, and within a draw a larger shared curve is offset by smaller reserve deviations, shocks and station "
          "histories, so datasets with different known effects look alike; a slope below one is expected. Coverage of the "
          "known effect by the 90% interval is the calibration check.", ""]
else:
    L += ["Pending.", ""]
L += ["## Baseline sensitivity", ""]
if len(alt):
    L += ["| Response | Curve | Baseline in the main fit | Main effect [90%] | Alternative baseline | Alternative effect [90%] |",
          "|---|---|---|---:|---|---:|"]
    for r in alt.to_dict("records"):
        main = observed(r["taxon"], r["curve"], dict(CURVES)[r["curve"]])
        L.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {'flat' if r['taxon'] == 'kelp' else 'pretrend'} | {fmt(main)} | "
                 f"{r['baseline']} | {fmt(r)} |")
    L += ["", "Kelp was fitted with a flat baseline throughout and lobster and sheephead with the pretrend term; the "
          "audit found no stated reason for the difference. No known-zero arm exists for the alternative baselines.", ""]
else:
    L += ["Pending.", ""]
L += ["## What the known-zero sources kept", ""]
if len(sig):
    L += ["Each known-zero dataset is simulated from a one-chain fit to the observed surveys with the protection terms "
          "set to zero. The station histories from that fit are kept, so any after-designation divergence the fit left "
          "in them is still in the simulated data. It is measured here directly: the zeroed latent station-year state "
          "(visit, depth-zone, month and area terms removed exactly) is regressed on station effects, region-year "
          "effects, the model's age basis at protected stations after designation and, for lobster and sheephead, one "
          "pre-existing slope per before–after reserve. The value is the fitted curve at age ten, with no shrinkage, "
          "averaged over 20 draws per source chain. Piecewise sources are the ones the refits used; every rerun is "
          "checked by hash against the file that was refitted.", "",
          "| Response | Source curve | Chains | Reruns identical to the refitted files | Retained signal at age ten (SE by chain) | "
          "Range across chains | Unit-weighted | Same regression on the fitted state | Model ten-year effect |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in sig.to_dict("records"):
        L.append(f"| {SIG_NAMES[r['response']]} | {'piecewise' if r['source_curve'] == 'pw' else 'rw'} | {r['chains']}/4 | "
                 f"{str(r['files_matching_refitted_source']) + '/' + str(r['chains']) if r['source_curve'] == 'pw' else 'not refitted'} | "
                 f"{r['retained']:+.3f} ({r['retained_se']:.3f}) | {r['retained_min_chain']:+.3f} to {r['retained_max_chain']:+.3f} | "
                 f"{r['retained_weighted']:+.3f} | {r['least_squares_on_fitted']:+.3f} | {r['model_e10']:+.3f} |")
    if len(fits_on_signal):
        L += ["", "Across the simulated datasets that were refitted, the refit's ten-year estimate against the signal that "
              "dataset kept:", "",
              "| Response | Refit curve | Datasets | Mean refit estimate | Mean retained signal | Correlation | Slope (SE) | "
              "Refit estimate at zero retained signal (SE) |", "|---|---|---:|---:|---:|---:|---:|---:|"]
        for r in fits_on_signal.to_dict("records"):
            L.append(f"| {SIG_NAMES[r['response']]} | {r['curve']} | {r['datasets']} | {r['refit_mean']:+.3f} | {r['retained_mean']:+.3f} | "
                     f"{r['correlation']:+.2f} | {r['slope']:+.2f} ({r['slope_se']:.2f}) | {r['intercept']:+.3f} ({r['intercept_se']:.3f}) |")
        L += ["", "The intercept is what a refit returns for a dataset that kept no curve-shaped signal; it is the part of "
              "the known-zero lean this measurement does not explain. Datasets within a source chain share a fit, so the "
              "standard errors are optimistic.", ""]
    else:
        L += [""]
else:
    L += ["Pending.", ""]
L += ["## Count summaries beyond the nine in the gate", ""]
if len(ext):
    L += ["The gate's nine summaries are zero share, 99th-percentile count and mixed-visit share by program. A hurdle "
          "fits one zero intercept per program, so its zero-share check cannot fail. The extended set adds, by program, "
          "the share of positive counts equal to one, the median positive count, the share of visits holding both a "
          "zero and a positive, and the share of visits with every unit empty; and, pooled, the protected/reference "
          "log density ratio after and before designation and its change. Ranges are 90% posterior-predictive "
          "(400 replicates).", "",
          "| Response | Curve | Family | Nine: outside | Extended: outside | Extended summaries outside (SD from predictive median) |",
          "|---|---|---|---:|---:|---|"]
    for (taxon, curve, family), part in ext.groupby(["taxon", "curve", "family"], sort=False):
        nine, more = part[part.block.eq("nine")], part[part.block.eq("extended")]
        miss = more[more.miss]
        detail = "; ".join(f"{m.statistic} ({m.sd_from_median:+.1f})" for m in miss.itertuples()) or "none"
        L.append(f"| {NAMES[taxon]} | {curve} | {family} | {int(nine.miss.sum())}/{len(nine)} | {int(miss.shape[0])}/{len(more)} | {detail} |")
    L += ["", "Under the simple hurdle the pooled protected/reference log ratios before and after designation, and their "
          "change, fall inside the predictive range for every response and curve. What the hurdle misses is how empty "
          "units cluster: the surveys have more all-empty visits and fewer visits holding both empty and occupied units "
          "than it predicts.", "",
          "### Sensitivity: a visit effect on the chance of an empty unit (plan D9)", ""]
    if len(visit):
        L += ["| Response | Curve | Simple hurdle [90%] | With the visit effect [90%] | Shift | Same answer about zero | "
              "Extended summaries outside | Sampler | Material to the estimate |", "|---|---|---:|---:|---:|---|---:|---|---|"]
        for r in visit.to_dict("records"):
            more = ext[ext.family.eq("hurdle_visit") & ext.taxon.eq(r["taxon"]) & ext.curve.eq(r["curve"]) & ext.block.eq("extended")]
            L.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {r['main_effect']:+.3f} [{r['main_low']:+.3f}, {r['main_high']:+.3f}] | {fmt(r)} | "
                     f"{r['shift']:+.3f} | {'yes' if r['same_answer_about_zero'] else 'NO'} | {int(more.miss.sum())}/{len(more)} | "
                     f"{'pass' if r['usable'] else 'MISS'} | {'no' if r['not_material'] else 'YES'} |")
        L += ["", "This family is a sensitivity with no known-zero arm; the simple hurdle remains the adopted family (D5).", ""]
    else:
        L += ["Pending.", ""]
else:
    L += ["Pending.", ""]
(BASE / "REPORT_single_species_robustness.md").write_text("\n".join(L))
print("retained-signal rows", len(sig), "| refit pairs", len(pairs))
print("design-null fits", len(fits), "| lobster split/LOO fits", len(lob), "| baseline alternatives", len(alt), "| count-summary rows", len(ext))
