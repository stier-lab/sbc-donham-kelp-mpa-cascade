"""Decision table for the single-species density review (completion plan, Phase 5).

Applies the rules adopted on 2026-11-16 (docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md, D1-D5) to
results already on disk. It fits nothing and selects nothing: every input is a report CSV or a
result JSON written by an earlier batch, and each is checked for the settings it should have.

  python3 code/joint_model/report_single_species_decision.py

Rules (set after earlier fits had been seen; justified by nominal error rates, not by any effect):
  D1  count prediction passes when at most 2 of 9 (1 of 6) program summaries fall outside the
      fitted 90% range. Two additions follow the 2026-11-16 audit (audit_inference.md):
      a summary missed by every hurdle fit of a response is SYSTEMATIC, not a chance miss, and
      bounds the response whatever the count; and applying the same tolerance to the known-zero
      source summaries is an extension of D1, not part of the adopted rule.
  D2  known-zero coverage needs at least 16 numerically usable refits in an arm and zero inside
      at least 16 of their 90% intervals (the adopted wording, read literally).
  D3  a ten-year effect is called robust only if its 90% interval still excludes zero after the
      arm's mean signed known-zero effect is subtracted. The mean is an estimate, so the table
      also gives the lower bound with the bias uncertainty (clustered on source chain) added in
      quadrature, and the share of known-zero refits at least as large as the observed effect.
  D4  kelp counts are KFM and PISCO plants; the six LTER stipe stations are a separate response.
  D5  the count family is the simple hurdle.
  D7  fixed on 2026-11-16 22:13 before any design-null fit at this specification had returned:
      (a) label permutation: the observed effect is distinguishable from label noise when at most
      one usable shuffle is at least as large (one-sided share <= 2/21); (b) reference-only
      placebo: flagged when its mean has the sign of the observed effect and at least half its
      size; (c) lobster evidence split and leave-one-reserve-out are reported as ranges.
      Read from validation/single_species_design_null_summary.csv, written by
      report_single_species_robustness.py (run that first).
An effect is "supported" only when D3, D7a and D7b all hold under both curves. "Supported, fragile"
is NOT a pre-set rule: it was added after the reference-only placebo had been seen, in the
conservative direction only, and applies when the 90% lower bound falls to zero or below with the
placebo mean as the offset (audit_causal.md F4 stated that test before the fits ran). The placebo
offset is applied only where the placebo mean has the effect's sign.
  D8  lobster only, fixed before any known-effect refit existed: the offset D3 subtracts is the
      larger of the known-zero lean and the lean of refits on data simulated with a known non-zero
      effect (validation/lobster_known_effect_summary.csv); a negative known-effect lean is shrinkage
      and leaves the known-zero lean in place.
  D9  fixed before any visit-effect fit existed: a count summary missed under both curves of the
      simple hurdle, in the gate's nine or in the extended set, bounds the response on model checks.
      The visit-effect family is a sensitivity only.
The held-out comparison is a weak gate: the hurdle "holds" in a curve when no paired split has a
cell-bootstrap 90% range entirely below zero against the negative binomial. It cannot fail a family
that merely ties, and the comparator already fails count prediction for kelp.

What the known-zero refits can and cannot show. Replicates in an arm share the fitted site
histories and differ only in observation noise, while each posterior interval also carries
uncertainty about those histories. Intervals therefore over-cover by construction and D2 has
little power: it would pass an estimator with true coverage near 77% half the time. The mean
signed effect, not the coverage count, is the informative quantity from this design.
"""

import json
from math import comb
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation"
NAMES = {"lob": "Spiny lobster", "shp": "California sheephead", "kelp": "Giant kelp (plants)"}
SPECIES = {"lob": "P. interruptus", "shp": "S. pulcher", "kelp": "M. pyrifera"}
CURVES = (("rw", "rw"), ("piecewise", "pw"))
LTER_STIPE = [f"LTER|{s}" for s in ("ABUR", "GOLB", "IVEE", "MOHK", "AQUE", "NAPL")]


def binom_tail(n, k, p=0.1):
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def d1(missed, total):
    return missed <= {9: 2, 6: 1}[total]


def numerical(d):
    kept = d["chains"] * d["samples"] / d.get("thin", 1)
    return (d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * kept
            and max(d["per_chain"]["fraction_at_tree_depth_ceiling"]) < .01)


def load_fit(path, taxon, curve, pretrend, omit=()):
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    assert d["taxa"] == {taxon: SPECIES[taxon]} and d["mode"] == "fit" and not d["paths"], path
    assert d["count_obs"] == "hurdle" and d["curve"] == curve and d["pretrend"] == pretrend, path
    assert d["chains"] == 4 and d["warmup"] == 3000 and d["samples"] == 6000, path
    assert list(d["omit_station"]) == list(omit) and not d["omit_mpa"] and d["evidence"] == "all", path
    return d


def e10(d, taxon):
    x = d[f"{taxon}:E10_total"]
    return dict(mean=x["mean"], low=x["5.0%"], high=x["95.0%"])


def fmt(x):
    return "pending" if x is None else f"{x['mean']:+.3f} [{x['low']:+.3f}, {x['high']:+.3f}]"


# ---- count prediction on the observed data (D1) -------------------------------------------------
ppc = {}
follow = pd.read_csv(V / "single_species_followup_ppc.csv")
for r in follow[follow.family.eq("hurdle")].itertuples():
    ppc[r.taxon, r.curve] = (int(r.missed), 9)
plants = pd.read_csv(V / "kelp_plants_hurdle_report/kelp_plants_hurdle_ppc.csv")
for curve, part in plants[plants.family.eq("hurdle")].groupby("curve"):
    assert len(part) == 6 and part.numerical.all()
    ppc["kelp", curve] = (int((part.outside_by > 0).sum()), 6)

systematic = {}
fd = pd.read_csv(V / "single_species_followup_ppc_detail.csv")
fd = fd[fd.family.eq("hurdle")]
for taxon, part in fd.groupby("taxon"):
    n_fits = part.curve.nunique()
    hit = part[part.outside_by > 0].groupby("statistic").curve.nunique()
    systematic[taxon] = sorted(hit[hit == n_fits].index)
hit = plants[plants.family.eq("hurdle") & (plants.outside_by > 0)].groupby("statistic").curve.nunique()
systematic["kelp"] = sorted(hit[hit == plants.curve.nunique()].index)

extended = V / "single_species_count_ppc_extra.csv"
systematic_extended = {}
if extended.exists() and extended.stat().st_size > 5:
    x = pd.read_csv(extended)
    x = x[x.family.eq("hurdle") & x.block.eq("extended")]
    for taxon, part in x.groupby("taxon"):
        if part.curve.nunique() == 2:
            hit = part[part.miss].groupby("statistic").curve.nunique()
            systematic_extended[taxon] = sorted(hit[hit == 2].index)

# ---- known-zero source realism (D1 tolerance, an extension of the adopted rule) -----------------
source = {}
pooled = pd.read_csv(V / "posterior_null_source/posterior_null_source_summary.csv")
for taxon in ("lob", "shp"):
    part = pooled[pooled.taxon.eq(taxon)]
    assert len(part) == 9 and part.n_draws.eq(80).all()
    source[taxon] = (int((part.outside_by > 0).sum()), 9)
plants_source = V / "kelp_plants_null_source/posterior_null_source_summary.csv"
if plants_source.exists():
    part = pd.read_csv(plants_source)
    assert part.taxon.eq("kelp").all() and len(part) == 6 and part.n_draws.eq(80).all()
    source["kelp"] = (int((part.outside_by > 0).sum()), 6)

# ---- known-zero refits (D2, and the bias used by D3) --------------------------------------------
null = {}
detail = pd.read_csv(V / "posterior_null_refit_report/posterior_null_refit_detail.csv")
frames = [detail[detail.taxon.isin(["lob", "shp"])]]
plants_refit = V / "kelp_plants_null_refit_report/posterior_null_refit_detail.csv"
if plants_refit.exists():
    frames.append(pd.read_csv(plants_refit))
for (taxon, curve), part in pd.concat(frames).groupby(["taxon", "curve"]):
    good = part[part.usable]
    misses = int((~good.covers_zero).sum())
    by_chain = good.groupby("chain").effect.mean()
    null[taxon, curve] = dict(returned=len(part), usable=len(good), covers=len(good) - misses,
                              bias=float(good.effect.mean()), width=float(good.width.mean()),
                              # replicates share a source chain, so the chain is the independent unit
                              bias_se=float(by_chain.std(ddof=1) / len(by_chain) ** .5) if len(by_chain) > 1 else float("nan"),
                              chains_positive=int((by_chain > 0).sum()), chains=len(by_chain),
                              effects=good.effect.to_numpy(),
                              passed=len(good) >= 16 and len(good) - misses >= 16)

# ---- held-out prediction against the negative binomial (evidence) -------------------------------
hold = {}
h = pd.read_csv(V / "single_species_followup_holdout.csv")
h = h[h.program.eq("all") & h.candidate.eq("hurdle") & h.reference.eq("nb")]
for (taxon, curve), part in h.groupby(["taxon", "curve"]):
    hold[taxon, curve] = dict(splits=len(part), mean=float(part.gain.mean()), worse=int((part.high < 0).sum()),
                              better=int((part.low > 0).sum()))
plants_hold = V / "kelp_plants_holdout_scores.csv"
if plants_hold.exists():
    k = pd.read_csv(plants_hold)
    k = k[k.program.eq("all") & k.comparison.eq("hurdle minus nb")]
    for curve, part in k.groupby("curve"):
        hold["kelp", curve] = dict(splits=len(part), mean=float(part.score_gain.mean()),
                                   worse=int((part.bootstrap_high < 0).sum()),
                                   better=int((part.bootstrap_low > 0).sum()))

# ---- ten-year effects and the expected-count contrast -------------------------------------------
fits, flat, bridge = {}, {}, {}
for taxon in ("lob", "shp", "kelp"):
    for curve, short in CURVES:
        if taxon == "kelp":
            # the depth-12 piecewise fit had one chain at the tree-depth ceiling in 2.8% of draws; its depth-13 rerun
            # (jobs/kelp_plants_bridge_depth13.tsv) is read in its place when present
            d = (load_fit(V / f"kelp_plants_bridge_depth13/effect_bridge_kelp_{short}.json", taxon, curve, False, LTER_STIPE)
                 or load_fit(V / f"kelp_plants_bridge_holdout/effect_bridge_kelp_{short}.json", taxon, curve, False, LTER_STIPE))
        else:
            d = (load_fit(V / f"single_species_effect_bridge_evidence/effect_bridge_{taxon}_{short}.json", taxon, curve, True)
                 or load_fit(V / f"single_species_effect_bridge_full/effect_bridge_{taxon}_{short}.json", taxon, curve, True))
            f = load_fit(V / f"single_species_hurdle_flat/ssflat_ppc_{taxon}_{short}_hurdle.json", taxon, curve, False)
            if f is not None:
                flat[taxon, curve] = dict(e10(f, taxon), numerical=numerical(f),
                                          missed=sum(v["observed"] < v["rep_q05"] or v["observed"] > v["rep_q95"]
                                                     for v in f["count_ppc"][taxon].values()) if "count_ppc" in f else None)
        if d is None:
            continue
        x = d["effect_bridge"][taxon]
        fits[taxon, curve] = dict(e10(d, taxon), numerical=numerical(d), units=d["n_units"][taxon],
                                  stations=d["stations"][taxon], rhat=d["worst_rhat"])
        bridge[taxon, curve] = dict(histories=x["histories"], all=x["equal_history_mean"],
                                    **{k: v for k, v in x.get("by_evidence", {}).items()})

# ---- design nulls on the real surveys (D7) ------------------------------------------------------
design = {}
dn = V / "single_species_design_null_summary.csv"
if dn.exists() and dn.stat().st_size > 5:
    for r in pd.read_csv(dn).to_dict("records"):
        design[r["taxon"], r["curve"]] = r

known = {}
ke = V / "lobster_known_effect_summary.csv"
if ke.exists() and ke.stat().st_size > 5:
    for r in pd.read_csv(ke).to_dict("records"):
        if r["usable"] >= 16:
            known["lob", r["curve"]] = r

LOB = pd.read_csv(V / "lobster_evidence_loo.csv") if (V / "lobster_evidence_loo.csv").exists() else pd.DataFrame()
HV = pd.read_csv(V / "single_species_hurdle_visit.csv") if (V / "single_species_hurdle_visit.csv").exists() else pd.DataFrame()

# ---- assemble -----------------------------------------------------------------------------------
rows = []
for taxon in ("lob", "shp", "kelp"):
    for curve, _ in CURVES:
        key = (taxon, curve)
        fit, zero = fits.get(key), null.get(key)
        row = dict(taxon=taxon, curve=curve)
        if key in ppc:
            row.update(ppc_missed=ppc[key][0], ppc_checks=ppc[key][1], ppc_pass=d1(*ppc[key]),
                       ppc_systematic="; ".join(systematic.get(taxon, [])), ppc_not_systematic=not systematic.get(taxon))
            if taxon in systematic_extended:
                row.update(ppc_extended_systematic="; ".join(systematic_extended[taxon]),
                           ppc_extended_clean=not systematic_extended[taxon])
        if taxon in source:
            row.update(source_missed=source[taxon][0], source_checks=source[taxon][1], source_pass=d1(*source[taxon]))
        if zero:
            row.update(null_usable=zero["usable"], null_covers=zero["covers"], null_bias=zero["bias"],
                       null_bias_se=zero["bias_se"], null_chains_positive=zero["chains_positive"],
                       null_chains=zero["chains"], null_width=zero["width"], null_pass=zero["passed"])
        if key in hold:
            row.update(holdout_splits=hold[key]["splits"], holdout_gain=hold[key]["mean"],
                       holdout_splits_worse=hold[key]["worse"], holdout_holds=hold[key]["worse"] == 0)
        if fit:
            row.update(units=fit["units"], stations=fit["stations"], numerical=fit["numerical"],
                       e10=fit["mean"], e10_low=fit["low"], e10_high=fit["high"],
                       e10_excludes_zero=fit["low"] > 0 or fit["high"] < 0)
            if zero:
                zero = dict(zero)
                row.update(known_zero_lean=zero["bias"])
                if key in known:        # D8
                    row.update(known_effect_lean=known[key]["lean"], known_effect_lean_se=known[key]["lean_se"],
                               known_effect_truth=known[key]["truth"], known_effect_usable=int(known[key]["usable"]))
                    if known[key]["lean"] > zero["bias"]:
                        zero.update(bias=known[key]["lean"], bias_se=known[key]["lean_se"])
                row.update(null_bias=zero["bias"], null_bias_se=zero["bias_se"])
                low, high = fit["low"] - zero["bias"], fit["high"] - zero["bias"]
                sd = (fit["high"] - fit["low"]) / 3.29
                z = (fit["mean"] - zero["bias"]) / (sd ** 2 + zero["bias_se"] ** 2) ** .5
                at_least = int((zero["effects"] >= fit["mean"]).sum()) if fit["mean"] > 0 else int((zero["effects"] <= fit["mean"]).sum())
                row.update(e10_adjusted=fit["mean"] - zero["bias"], e10_adjusted_low=low, e10_adjusted_high=high,
                           robust=low > 0 or high < 0,
                           # the posterior is not symmetric, so widen its own lower half-width, not a normal one
                           e10_adjusted_low_with_bias_se=(fit["mean"] - zero["bias"]
                                                          - ((fit["mean"] - fit["low"]) ** 2 + (1.645 * zero["bias_se"]) ** 2) ** .5),
                           adjusted_z=z, bias_share_of_effect=zero["bias"] / fit["mean"],
                           null_at_least_as_large=at_least,
                           null_exceedance=(at_least + 1) / (zero["usable"] + 1))
        dz = design.get(key, {})
        if fit and not pd.isna(dz.get("permutation_usable", float("nan"))) and dz["permutation_usable"] >= 16:
            row.update(perm_usable=int(dz["permutation_usable"]), perm_mean=dz["permutation_mean"], perm_sd=dz["permutation_sd"],
                       perm_min=dz["permutation_min"], perm_max=dz["permutation_max"],
                       perm_at_least=int(dz["permutation_at_least_observed"]), perm_share=dz["permutation_p_one_sided"],
                       perm_pass=int(dz["permutation_at_least_observed"]) <= 1)
        if fit and not pd.isna(dz.get("placebo_usable", float("nan"))) and dz["placebo_usable"] >= 8:
            pm = dz["placebo_mean"]
            row.update(placebo_usable=int(dz["placebo_usable"]), placebo_mean=pm, placebo_min=dz["placebo_min"],
                       placebo_max=dz["placebo_max"], placebo_positive=int(dz["placebo_positive"]),
                       placebo_at_least=int(dz["placebo_at_least_observed"]),
                       placebo_share_of_effect=pm / fit["mean"],
                       # an offset is only subtracted when the placebo leans the way the effect does
                       low_minus_placebo_mean=fit["low"] - pm if pm * fit["mean"] > 0 else float("nan"),
                       placebo_pass=not (pm * fit["mean"] > 0 and abs(pm) >= .5 * abs(fit["mean"])))
        if key in flat:
            row.update(e10_flat=flat[key]["mean"], e10_flat_low=flat[key]["low"], e10_flat_high=flat[key]["high"],
                       flat_numerical=flat[key]["numerical"], flat_ppc_missed=flat[key]["missed"])
        if key in bridge:
            b = bridge[key]
            row.update(bridge_histories=b["histories"], bridge=b["all"]["mean"], bridge_low=b["all"]["low"],
                       bridge_high=b["all"]["high"])
            for label, short in (("before_after", "ba"), ("post_only", "post")):
                if label in b:
                    row.update({f"bridge_{short}_n": b[label]["histories"], f"bridge_{short}": b[label]["mean"],
                                f"bridge_{short}_low": b[label]["low"], f"bridge_{short}_high": b[label]["high"]})
        rows.append(row)
df = pd.DataFrame(rows)
df.to_csv(V / "single_species_decision.csv", index=False)

GATES = ("ppc_pass", "ppc_not_systematic", "ppc_extended_clean", "source_pass", "null_pass", "holdout_holds", "numerical")
GATE_NAMES = dict(ppc_pass="count prediction", ppc_not_systematic="a systematic count miss",
                  ppc_extended_clean="extended count summaries", source_pass="known-zero source",
                  null_pass="known-zero coverage", holdout_holds="held-out prediction", numerical="sampler")


def state(taxon):
    part = df[df.taxon.eq(taxon)]
    missing = [g for g in GATES if g not in part or part[g].isna().any()]
    if missing:
        return "incomplete", "awaiting " + ", ".join(GATE_NAMES[m] for m in missing)
    failed = [g for g in GATES if not all(bool(v) for v in part[g])]
    if failed:
        why = "; ".join(GATE_NAMES[f] for f in failed)
        if "ppc_not_systematic" in failed:
            why += f" ({part.ppc_systematic.iloc[0]}, missed by every hurdle fit)"
        if "ppc_extended_clean" in failed:
            why += f" (missed under both curves: {part.ppc_extended_systematic.iloc[0]})"
        return "bounded", why
    return "cleared", "all gates met under both curves"


def yes(v):
    return "pending" if pd.isna(v) else ("pass" if bool(v) else "MISS")


def cell(r, stem):
    if stem not in r or pd.isna(r[stem]):
        return "pending"
    return f"{r[stem]:+.3f} [{r[stem + '_low']:+.3f}, {r[stem + '_high']:+.3f}]"


def supported(taxon):
    """D3 as a worst-case bound, D7a and D7b, under both curves."""
    part = df[df.taxon.eq(taxon)]
    need = ("robust", "perm_pass", "placebo_pass")
    missing = [n for n in need if n not in part or part[n].isna().any()]
    if missing:
        return "pending", "awaiting " + ", ".join({"robust": "known-zero bound", "perm_pass": "label permutation",
                                                    "placebo_pass": "reference-only placebo"}[m] for m in missing)
    failed = [n for n in need if not all(bool(v) for v in part[n])]
    if not failed:
        # Not a pre-set rule. The causal audit (audit_causal.md, F4) wrote before these fits ran that a reference-only
        # lean of about +0.2 under the hurdle would take the lobster lower bound below zero. It is applied here, in
        # the conservative direction only, and labelled as added after the placebo result was seen.
        if (part.low_minus_placebo_mean * part.e10).le(0).any():
            more = ""
            if taxon == "lob" and len(LOB):
                alt = LOB[LOB.usable & ~LOB.fit.eq("evidence:ba_flat")]
                more = (f"; and the 90% interval includes zero in {int((alt.low <= 0).sum())} of {len(alt)} alternative fits "
                        "(reserve subsets, station omissions, trend structures, leave-one-reserve-out; D7c)")
            return ("supported, fragile", "meets the three pre-set rules under both curves, but the 90% lower bound falls to "
                    + " and ".join(f"{v:+.3f}" for v in part.low_minus_placebo_mean)
                    + " if the reference-only placebo mean is the offset instead of the known-zero mean" + more)
        return "supported", "survives the known-zero bound, the label permutation and the reference-only placebo under both curves"
    names = {"robust": "the known-zero bound (D3)", "perm_pass": "the label permutation (D7a)",
             "placebo_pass": "the reference-only placebo (D7b)"}
    return "not supported", "does not survive " + "; ".join(names[f] for f in failed)


def num(r, k, f="+.3f"):
    v = r.get(k, float("nan"))
    return "pending" if pd.isna(v) else format(v, f)


table2 = pd.read_csv(ROOT / "tables/table_02_meta_analysis.csv")
lines = ["# Single-species density review: decision table", "",
         "Generated by `code/joint_model/report_single_species_decision.py` from results on disk. The frozen R pipeline "
         "remains the paper's analysis; nothing here is promoted. Rules D1–D5 were adopted on 16 November 2026 after "
         "earlier fits had been seen; D7 was fixed the same evening before any design-null fit returned, D8 before any "
         "known-effect refit and D9 (17 November) before any visit-effect fit. The label *fragile* was added after the "
         "reference-only placebo was seen and only tightens the reading. All are restated in the script header. Four independent audits of this review are in `audit_20261116/`, and the "
         "design nulls and sensitivity fits they asked for are in `REPORT_single_species_robustness.md`.", "",
         "## Model checks", "",
         "| Response | Curve | Units | Count prediction (D1) | Missed by every hurdle fit | Known-zero source | "
         "Known-zero coverage (D2) | Held-out vs negative binomial | Sampler |", "|---|---|---:|---|---|---|---|---|---|"]
for r in df.to_dict("records"):
    g = lambda k: r.get(k, float("nan"))
    ppc_txt = "pending" if pd.isna(g("ppc_missed")) else f"{int(r['ppc_missed'])}/{int(r['ppc_checks'])} outside, {yes(r['ppc_pass'])}"
    sys_txt = "pending" if pd.isna(g("ppc_missed")) else (r.get("ppc_systematic") or "none")
    src_txt = "pending" if pd.isna(g("source_missed")) else f"{int(r['source_missed'])}/{int(r['source_checks'])} outside, {yes(r['source_pass'])}"
    null_txt = ("pending" if pd.isna(g("null_usable")) else
                f"{int(r['null_covers'])}/{int(r['null_usable'])} cover zero, {yes(r['null_pass'])}")
    hold_txt = ("pending" if pd.isna(g("holdout_gain")) else
                f"{r['holdout_gain']:+.4f} per unit over {int(r['holdout_splits'])} splits, "
                f"{'holds' if r['holdout_holds'] else str(int(r['holdout_splits_worse'])) + ' split(s) worse'}")
    lines.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {'pending' if pd.isna(g('units')) else format(int(r['units']), ',')} | "
                 f"{ppc_txt} | {sys_txt} | {src_txt} | {null_txt} | {hold_txt} | {yes(g('numerical'))} |")
lines += ["", "## End states", "", "| Response | Model checks | Basis | Ten-year effect | Basis |", "|---|---|---|---|---|"]
for taxon in ("lob", "shp", "kelp"):
    s, why = state(taxon)
    e, ewhy = supported(taxon)
    lines.append(f"| {NAMES[taxon]} | **{s}** | {why} | **{e}** | {ewhy} |")
lines += ["", "*Cleared* means no model check failed. It does not mean the checks were strong:", "",
          "- **Count prediction (D1)** separates the hurdle from the negative binomial only for kelp. The negative "
          "binomial also meets D1 for sheephead under both curves and for lobster under the random walk. A hurdle fits "
          "one zero share per program, so its three zero-share summaries cannot fail; D1 for a hurdle is in effect a "
          "test of six summaries (four for kelp).",
          "- **Known-zero source.** Applying the D1 tolerance to the simulated source datasets extends the adopted "
          "rule; the plan did not state it.",
          "- **Known-zero coverage (D2)** has little power. Replicates in an arm share the fitted site histories and "
          "differ only in observation noise, so intervals over-cover by construction (standardized known-zero "
          "estimates have mean +0.48 and SD 0.59 where a calibrated set would have 0 and 1).",
          "- **Held-out prediction** is evidence that the hurdle is not worse than the negative binomial, with no "
          "tolerance of its own. The lobster gain is carried by four LTER stations.", "",
          "## Ten-year effects on the latent count scale (log units), simple hurdle", "",
          "| Response | Curve | Ten-year effect [90%] | Mean known-zero effect (SE by source chain) | Share of effect | "
          "Worst-case lower bound: mean subtracted | …and its uncertainty added | Known-zero refits at least as large | "
          "D3 |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
for r in df.to_dict("records"):
    bias = r.get("null_bias", float("nan"))
    k = r.get("null_at_least_as_large", float("nan"))
    lines.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {cell(r, 'e10')} | "
                 f"{'pending' if pd.isna(bias) else format(bias, '+.3f') + ' (' + format(r['null_bias_se'], '.3f') + ')'} | "
                 f"{num(r, 'bias_share_of_effect', '.0%')} | {num(r, 'e10_adjusted_low')} | {num(r, 'e10_adjusted_low_with_bias_se')} | "
                 f"{'pending' if pd.isna(k) else str(int(k)) + ' of ' + str(int(r['null_usable']))} | "
                 f"{'pending' if pd.isna(r.get('robust', float('nan'))) else ('holds' if r['robust'] else 'does not hold')} |")
lines += ["", "The mean known-zero effect is positive in every arm. Subtracting it is a worst-case bound, not a "
          "correction: the simulated datasets keep site histories fitted to the observed surveys, so some of the lean "
          "may sit in the generator and not in the estimator. Bounded values are not corrected effects and should not "
          "be quoted as estimates. The two curves refit the same simulated datasets, so they are not independent "
          "confirmations. Lobster and sheephead fits and their known-zero refits include the continuing-pretrend term; "
          "kelp has none.", ""]
ke_rows = df[df.get("known_effect_lean", pd.Series(dtype=float)).notna()] if "known_effect_lean" in df else df.iloc[0:0]
if len(ke_rows):
    lines += ["**Known-effect check (D8, lobster).** Refits of data simulated with the fitted lobster effect left in: "
              + "; ".join(f"{r['curve']}: known effect {r['known_effect_truth']:+.3f}, lean {r['known_effect_lean']:+.3f} "
                          f"(SE {r['known_effect_lean_se']:.3f}, {int(r['known_effect_usable'])} usable) against a known-zero lean of "
                          f"{r['known_zero_lean']:+.3f}" for r in ke_rows.to_dict("records"))
              + ". The refits show no upward lean at the known effect, so the known-zero offset is not additive across "
              "effect sizes. D8 subtracts the larger of the two leans, which is the known-zero lean under both curves; the "
              "lobster bound above is unchanged and, on this evidence, conservative.", ""]
lines += ["## Design nulls on the real surveys (D7)", "",
          "| Response | Curve | Observed effect | Label permutation: usable, mean (SD), range | Shuffles at least as large | "
          "One-sided share | D7a | Reference-only placebo: usable, mean, range, positive, at least as large as observed | Placebo mean as share of effect | D7b | "
          "90% lower bound with the placebo mean as the offset |",
          "|---|---|---:|---|---:|---:|---|---|---:|---|---:|"]
for r in df.to_dict("records"):
    g = lambda k: r.get(k, float("nan"))
    perm = ("pending" if pd.isna(g("perm_mean")) else
            f"{int(r['perm_usable'])}/20, {r['perm_mean']:+.3f} ({r['perm_sd']:.3f}), {r['perm_min']:+.3f} to {r['perm_max']:+.3f}")
    plc = ("pending" if pd.isna(g("placebo_mean")) else
           f"{int(r['placebo_usable'])}/10, {r['placebo_mean']:+.3f}, {r['placebo_min']:+.3f} to {r['placebo_max']:+.3f}, {int(r['placebo_positive'])}, {int(r['placebo_at_least'])}")
    lines.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {num(r, 'e10')} | {perm} | "
                 f"{'pending' if pd.isna(g('perm_at_least')) else int(r['perm_at_least'])} | {num(r, 'perm_share', '.3f')} | "
                 f"{'pending' if pd.isna(g('perm_pass')) else ('holds' if r['perm_pass'] else 'does not hold')} | {plc} | "
                 f"{num(r, 'placebo_share_of_effect', '.0%')} | "
                 f"{'pending' if pd.isna(g('placebo_pass')) else ('holds' if r['placebo_pass'] else 'FLAGGED')} | "
                 f"{'pending' if pd.isna(g('placebo_mean')) else ('not applied: placebo mean has the opposite sign' if pd.isna(g('low_minus_placebo_mean')) else format(r['low_minus_placebo_mean'], '+.3f'))} |")
lines += ["", "The label permutation keeps every station and deals the protected label at random within each reserve and "
          "its references. Its mean is not a measure of estimator lean: when protected stations really differ, most "
          "shuffles place them among the references, which pulls the shuffled estimate below zero. What it gives is a "
          "reference distribution for the observed estimate. The reference-only placebo drops every protected "
          "station and relabels one reference in each reserve that has at least three (nine or ten reserves per "
          "response), so nothing in it was ever protected; its seeds reuse the same few reference stations and are "
          "not independent. Neither null addresses reserve siting. The last column "
          "is not a pre-set rule: it shows what the worst-case bound would be if the reference-only mean, not the "
          "known-zero mean, were taken as the offset, a test the causal audit stated before these fits ran. It is "
          "applied only where the placebo mean has the effect's sign.", ""]
if "placebo_mean" in df and df.placebo_mean.notna().all():
    pos = lambda t: int(df[df.taxon.eq(t)].placebo_positive.sum())
    n = lambda t: int(df[df.taxon.eq(t)].placebo_usable.sum())
    krw = df[df.taxon.eq("kelp") & df.curve.eq("rw")].iloc[0]
    excl = int(sum(design[k]["placebo_excluding_zero"] for k in design))
    lines += [f"{'No' if excl == 0 else excl} reference-only placebo interval{'' if excl <= 1 else 's'} exclude{'s' if excl <= 1 else ''} zero. "
              f"The placebo is still not centred on zero: the estimate is positive in {pos('lob')} of {n('lob')} lobster fits and "
              f"{pos('shp')} of {n('shp')} sheephead fits, and negative in {int(krw.placebo_usable - krw.placebo_positive)} of "
              f"{int(krw.placebo_usable)} kelp fits under the random walk. Relabelled reference stations diverge from the other "
              f"references by up to {df.placebo_mean.abs().max():.2f} log units on average, the size of the sheephead effect, "
              "for reasons that cannot be protection.", ""]
if len(LOB):
    lines += ["## Lobster: ranges across subsets and structures (D7c, no pass or fail)", "",
              "| Curve | All reserves | Before–after reserves only | Post-only reserves only | Without the four LTER stations | "
              "Five trend structures: range; intervals including zero | Thirteen leave-one-reserve-out fits: range; intervals including zero |",
              "|---|---:|---:|---:|---:|---|---|"]
    for curve, _ in CURVES:
        part = LOB[LOB.curve.eq(curve) & LOB.usable]
        one = lambda q: (lambda x: "pending" if not len(x) else f"{x.effect.iloc[0]:+.3f} [{x.low.iloc[0]:+.3f}, {x.high.iloc[0]:+.3f}]")(part[q])
        rng = lambda x: "pending" if not len(x) else f"{x.effect.min():+.3f} to {x.effect.max():+.3f}; {int((x.low <= 0).sum())} of {len(x)}"
        main = df[df.taxon.eq("lob") & df.curve.eq(curve)].iloc[0]
        lines.append(f"| {curve} | {cell(main, 'e10')} | {one(part.fit.eq('evidence:ba'))} | {one(part.fit.eq('evidence:post'))} | "
                     f"{one(part.fit.eq('stations') & part.omitted.str.contains('four LTER', na=False))} | "
                     f"{rng(part[part.fit.eq('structure')])} | {rng(part[part.fit.eq('leave-one-out')])} |")
    alt = LOB[LOB.usable & ~LOB.fit.eq("evidence:ba_flat")]
    # the sentence below names which fits include zero; fail loudly if the results on disk no longer match it
    inc = alt[alt.low <= 0]
    assert (alt.effect > 0).all() and len(alt) == 44 and len(inc) == 13, (len(alt), len(inc))
    assert set(zip(inc.curve, inc.fit, inc.omitted.fillna(""))) - {(c, "leave-one-out", o) for c, o in zip(inc.curve, inc.omitted.fillna(""))} == {
        ("rw", "evidence:ba", ""), ("rw", "evidence:post", ""), ("rw", "structure", "one region"),
        ("piecewise", "evidence:ba", ""), ("piecewise", "evidence:post", ""), ("piecewise", "structure", "one region"),
        ("piecewise", "structure", "one trend shared by all regions")}
    assert (inc[inc.fit.eq("leave-one-out")].curve == "piecewise").all() and inc.fit.eq("leave-one-out").sum() == 6
    lines += ["", f"All {len(alt)} alternative fits return a positive point estimate, from {alt.effect.min():+.3f} to "
              f"{alt.effect.max():+.3f}. The sign is stable; whether the 90% interval excludes zero is not. It includes zero "
              "under both curves for each half of the evidence split and for the single-region trend structure, and under "
              "the piecewise curve for the shared-trend structure and for six of thirteen leave-one-reserve-out fits. "
              "The rows are in `REPORT_single_species_robustness.md`.", ""]
if len(HV):
    lines += ["## Visit effect on the chance of an empty unit (D9, sensitivity only)", "",
              "| Response | Curve | Simple hurdle [90%] | With the visit effect [90%] | Shift | Same answer about zero | Material |",
              "|---|---|---:|---:|---:|---|---|"]
    for r in HV.to_dict("records"):
        lines.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {r['main_effect']:+.3f} [{r['main_low']:+.3f}, {r['main_high']:+.3f}] | "
                     f"{r['effect']:+.3f} [{r['low']:+.3f}, {r['high']:+.3f}]{'' if r['usable'] else ' (sampler MISS)'} | {r['shift']:+.3f} | "
                     f"{'yes' if r['same_answer_about_zero'] else 'no'} | {'no' if r['not_material'] else 'yes'} |")
    lines += ["", "The extended count summaries that bound each response are about how empty units cluster within a visit. "
              "Letting the chance of an empty unit vary by visit moves no ten-year effect by more than "
              f"{HV['shift'].abs().max():.2f} and changes no answer about zero, so under D9 the misfit is not material to these "
              "estimates. It does not remove the misfit: all but one of the same summaries stay outside the predictive range, "
              "most of them by less. "
              "The responses stay *bounded*; this family has no known-zero arm and is not adopted.", ""]
lines += ["## Baseline assumption", "",
          "| Response | Curve | Main fit [90%] | Flat-baseline fit [90%] |", "|---|---|---:|---:|"]
for r in df.to_dict("records"):
    if r["taxon"] != "kelp":
        lines.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {cell(r, 'e10')} (pretrend) | {cell(r, 'e10_flat')} |")
lines += ["", "Lobster and sheephead carry a continuing-pretrend term and kelp does not; kelp with the term is in the "
          "robustness report. For lobster the term is estimated from almost no data: 58 lobsters were counted at "
          "protected stations before designation (48 at the six reserves classed as before–after, 40 of them at "
          "Scorpion) against 10,150 after. The lobster effect is an after-designation divergence, not a before–after "
          "change, and the flat-baseline column has no matching known-zero arm.", "",
          "## Expected-count contrast: fitted protection term against the same fit with that term set to zero", "",
          "| Response | Curve | All histories | Before–after histories | Post-only histories |", "|---|---|---:|---:|---:|"]
for r in df.to_dict("records"):
    part = lambda s: ("pending" if pd.isna(r.get(s, float("nan"))) else
                      f"{cell(r, s)}, n = {int(r[s + '_n'] if s != 'bridge' else r['bridge_histories'])}")
    lines.append(f"| {NAMES[r['taxon']]} | {r['curve']} | {part('bridge')} | {part('bridge_ba')} | {part('bridge_post')} |")
lines += ["", "Descriptive only. The contrast is model-implied and conditional on the fitted site histories; it zeroes "
          "the protection curve, level step, slope and shared shock but keeps the pretrend, the station deviations and "
          "the visit effects; and it has no known-zero calibration of its own. Post-only histories have no matched "
          "pre-protection survey, so their contrast cannot separate protection from a pre-existing difference.", "",
          "## The paper's Table 2 for the same taxa (frozen pipeline, log ratio [95% CI])", "",
          "| Taxon | Response | k | Estimate | BH-adjusted p |", "|---|---|---:|---:|---:|"]
for r in table2[table2.Taxa.isin(SPECIES.values())].itertuples():
    lines.append(f"| {r.Taxa} | {r.Response} | {r.k} | {r.Estimate:+.3f} [{r.CI_lower:+.3f}, {r.CI_upper:+.3f}] | {r.pval_fdr:.3f} |")
lines += ["", "Table 2 pools after-only levels, before–after changes and after-period trends across histories; the "
          "Bayesian check estimates a protected–reference change at ten years. The two are not the same quantity, so "
          "agreement in sign and rough size is the most that should be read across them. Kelp in Table 2 is biomass "
          "from diver and Landsat histories; the check above is plant counts.", ""]
# ---- Phase 5: claim audit and the decision, placed first --------------------------------------
def both(taxon, stem):
    part = df[df.taxon.eq(taxon)].to_dict("records")
    return "; ".join(cell(r, stem) for r in part)


def split_lob(fit):
    part = LOB[LOB.fit.eq(fit) & LOB.usable] if len(LOB) else LOB
    return "; ".join(f"{r['effect']:+.3f} [{r['low']:+.3f}, {r['high']:+.3f}]" for c, _ in CURVES
                     for r in part[part.curve.eq(c)].to_dict("records")) or "pending"


memo = ["## Claim audit (plan Phase 5)", "",
        "One row per claim in the paper's Table 2 for these three taxa. Frozen estimates are log ratios with 95% "
        "confidence intervals; the Bayesian check is the ten-year effect on log density with 90% credible intervals, "
        "random walk then piecewise. The check is a density check: it does not test a biomass claim.", "",
        "| Paper claim (Table 2) | Frozen estimate [95%], k, BH p | Bayesian density check [90%] | Before–after evidence | "
        "Post-only evidence | Model checks | Survives D3 | Ten-year effect |", "|---|---|---|---|---|---|---|---|"]
t2 = table2[table2.Taxa.isin(SPECIES.values())]
key_of = {v: k for k, v in SPECIES.items()}
for r in t2.itertuples():
    taxon = key_of[r.Taxa]
    frozen = f"{r.Estimate:+.3f} [{r.CI_lower:+.3f}, {r.CI_upper:+.3f}], k = {r.k}, p {'< 0.001' if r.pval_fdr < .0005 else '= ' + format(r.pval_fdr, '.3f')}"
    part = df[df.taxon.eq(taxon)]
    d3 = "pending" if "robust" not in part or part.robust.isna().any() else ("yes" if part.robust.all() else "no")
    if r.Response == "Density":
        ba = split_lob("evidence:ba") + " (fits to those reserves alone)" if taxon == "lob" else both(taxon, "bridge_ba") + " (expected-count contrast)"
        po = split_lob("evidence:post") + " (fits to those reserves alone)" if taxon == "lob" else both(taxon, "bridge_post") + " (expected-count contrast)"
        memo.append(f"| {r.Taxa} density | {frozen} | {both(taxon, 'e10')} | {ba} | {po} | {state(taxon)[0]} | {d3} | {supported(taxon)[0]} |")
    elif taxon == "kelp":
        memo.append(f"| {r.Taxa} biomass | {frozen} | plant density, a different quantity: {both(taxon, 'e10')} | "
                    f"{both(taxon, 'bridge_ba')} (expected-count contrast) | {both(taxon, 'bridge_post')} (expected-count contrast) | "
                    f"{state(taxon)[0]} | {d3} | {supported(taxon)[0]} (plant density) |")
    else:
        memo.append(f"| {r.Taxa} biomass | {frozen} | not checked: the size layer was not validated | | | | | not assessed |")
memo += ["", "Expected-count contrasts are descriptive and have no known-zero calibration (see the section below). "
         "Rules D1–D5 were set after earlier fits had been seen; D7–D9 were written before the fits they govern returned.", "",
         "**What each density check says about the paper.**", "",
         "- *Lobster density.* Same sign as the frozen estimate and about two-thirds its size. It meets the three pre-set "
         "rules, and the point estimate is positive in every alternative fit. It is fragile: the reference-only placebo "
         "leans the same way, and the interval includes zero when either half of the evidence is fitted alone. It is an "
         "after-designation divergence, not a before–after change.",
         "- *Sheephead density.* Both analyses include zero. The Bayesian estimate is about what the same model returns "
         "for relabelled reference stations.",
         "- *Kelp.* The paper's claim is biomass from diver and Landsat histories. Plant density has the same sign and an "
         "interval that includes zero, so the check neither supports nor contradicts the biomass claim.",
         "- *Lobster and sheephead biomass.* Not assessed. The size layer was not validated and will not be under this plan.", "",
         "**The decision.** The frozen R pipeline is the paper's analysis under every option.", "",
         "- **(a) Paper unchanged.** The review stays in the repository as an internal check. Supported by the evidence.",
         "- **(b) Paper unchanged, with a supplement note.** Supported only in a narrow form: lobster density as an "
         "after-designation divergence with the limits above stated, and sheephead and kelp plant density as not "
         "distinguishable from zero under this model. All three with the count-model caveat (*bounded*).",
         "- **(c) Promote the Bayesian analysis.** Not reachable: it needs the urchin and biomass layers, the "
         "reference-site decision, the pathway and resilience modules and concordance gate 24.", ""]
# the reading above is written for these end states; fail loudly if the results on disk no longer give them
assert [supported(t)[0] for t in ("lob", "shp", "kelp")] == ["supported, fragile", "not supported", "not supported"]
assert [state(t)[0] for t in ("lob", "shp", "kelp")] == ["bounded"] * 3
at = lines.index("## Model checks")
lines[at:at] = memo
(BASE / "REPORT_single_species_decision.md").write_text("\n".join(lines))
show = ("taxon", "curve", "ppc_pass", "ppc_not_systematic", "source_pass", "null_pass", "holdout_holds", "numerical", "robust", "perm_pass", "placebo_pass")
print(df[[c for c in show if c in df]].to_string(index=False))
print({t: (state(t), supported(t)) for t in ("lob", "shp", "kelp")})
