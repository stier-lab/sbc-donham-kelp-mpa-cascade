"""Scorecard for the 17 Nov fixes (docs/FIXES_PLAN_20261117.md). Fits nothing and selects nothing.

Reads result JSON pulled into outputs/joint_model_20261109/validation/fix_20261117/<batch>/ and applies the
pre-set rules (D1-D3, D7-D9 of docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md; M1-M9 of MASS_VALIDATION_PLAN.md;
C2-C7 of CANOPY_PLAN.md) exactly as written there. A check with missing runs is INCOMPLETE, never PASS.

  python3 code/joint_model/report_fixes_20261117.py
Writes validation/fix_20261117/scorecard.csv and outputs/joint_model_20261109/REPORT_fixes_20261117.md.
"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

import gates

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"
V = BASE / "validation/fix_20261117"
CURVES = (("rw", "rw"), ("piecewise", "pw"))
NAME = {"lob": "Spiny lobster", "shp": "California sheephead", "kelp": "Giant kelp (plants)",
        "pur": "Purple urchin", "red": "Red urchin", "can": "Kelp canopy, amount when present",
        "canp": "Kelp canopy, presence"}


def load(batch):
    out = {}
    if "+" in batch:     # "a+b": later batches override earlier ones (purple attempt-1 72 h backups, 18 Nov)
        for b in batch.split("+"):
            out.update(load(b))
        return out
    for p in sorted(glob.glob(str(V / batch / "*.json"))):
        try:
            out[Path(p).stem] = json.loads(Path(p).read_text())
        except Exception:
            pass
    return out


def numerical(d):
    kept = d["chains"] * d["samples"] / d.get("thin", 1)
    ceil = d.get("per_chain", {}).get("fraction_at_tree_depth_ceiling", [0])
    return d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * kept and max(ceil) < .01


def strict(d):          # M1 / C2 thresholds; R36 (9 Dec): the paper rule in gates.py (divergences <= 0.1% of draws)
    return gates.paper(d)


def e10(d, g):
    x = d["can:canp:E10_total"] if g == "canp" else d[f"{g}:E10_total"]   # the presence field is scoped inside "can"
    return x["mean"], x["5.0%"], x["95.0%"]


def outside(v):
    return v["observed"] < v["rep_q05"] or v["observed"] > v["rep_q95"]


def d1_ok(missed, total):
    return missed <= (1 if total <= 6 else 2)


rows, notes = [], []


def add(family, g, curve, check, result, detail):
    rows.append(dict(family=family, taxon=g, curve=curve, check=check, result=result, detail=detail))


def density(family, prefix, taxa, batches, kl=None):
    P = load(batches["ppc"]); H = load(batches["hold"]); PM = load(batches["perm"]); PL = load(batches["plac"])
    NR = load(batches["nref"]); KR = load(batches.get("kref", "none"))
    for g in taxa:
        misses_by_curve = {}
        for curve, c in CURVES:
            d = P.get(f"{prefix}_ppc_{g}_{c}")
            if d is None:
                add(family, g, curve, "D1 count prediction", "INCOMPLETE", "fit not returned"); continue
            core = d["count_ppc"][g]; ext = d.get("count_ppc_extra", {}).get(g, {})
            m_core = [k for k, v in core.items() if outside(v)]
            m_ext = [k for k, v in ext.items() if outside(v)]
            misses_by_curve[curve] = set(m_core) | set(m_ext)
            ok = d1_ok(len(m_core), len(core))
            add(family, g, curve, "numerical", "PASS" if numerical(d) else "FAIL",
                f"R-hat {d['worst_rhat']:.3f}, ESS {d['min_neff']:.0f}, divergences {d['divergences']}")
            add(family, g, curve, "paper convergence (R36, R-hat per R39)", "PASS" if gates.paper(d) else "FAIL", gates.detail(d))
            add(family, g, curve, "D1 count prediction", "PASS" if ok else "FAIL",
                f"{len(m_core)} of {len(core)} outside: {', '.join(m_core) or 'none'}; extended outside: {', '.join(m_ext) or 'none'}")
            m, lo, hi = e10(d, g)
            add(family, g, curve, "E10 (ppc fit)", "REPORTED", f"{m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
            # D7a label permutation
            perm = [x for k, x in PM.items() if k.startswith(f"{prefix}_permute_{g}_{c}_") and numerical(x)]
            if len(perm) >= 16:
                pe = np.array([e10(x, g)[0] for x in perm])
                at = int((pe >= m).sum()) if m > 0 else int((pe <= m).sum())
                add(family, g, curve, "D7a label permutation", "PASS" if at <= 1 else "FAIL",
                    f"{len(perm)} usable, mean {pe.mean():+.3f} (SD {pe.std(ddof=1):.3f}), {at} at least as large as {m:+.3f}")
            else:
                add(family, g, curve, "D7a label permutation", "INCOMPLETE", f"{len(perm)} usable shuffles")
            pl = [x for k, x in PL.items() if k.startswith(f"{prefix}_placebo_{g}_{c}_") and numerical(x)]
            if len(pl) >= 8:
                pe = np.array([e10(x, g)[0] for x in pl]); pm = pe.mean()
                flag = pm * m > 0 and abs(pm) >= .5 * abs(m)
                add(family, g, curve, "D7b reference-only placebo", "FLAGGED" if flag else "PASS",
                    f"{len(pl)} usable, mean {pm:+.3f} against observed {m:+.3f}")
            else:
                add(family, g, curve, "D7b reference-only placebo", "INCOMPLETE", f"{len(pl)} usable placebos")
            # D2/D3 known-zero refits
            nr = [(k, x) for k, x in NR.items() if k.startswith(f"{prefix}_null_refit_{g}_") and k.endswith(f"_{c}")]
            good = [(k, x) for k, x in nr if numerical(x)]
            if len(nr) < 20:
                add(family, g, curve, "D2 known-zero coverage", "INCOMPLETE", f"{len(nr)} of 20 refits returned")
            else:
                cov = sum(e10(x, g)[1] <= 0 <= e10(x, g)[2] for _, x in good)
                add(family, g, curve, "D2 known-zero coverage", "PASS" if len(good) >= 16 and cov >= 16 else "FAIL",
                    f"{len(good)} usable, zero inside {cov}")
                eff = pd.DataFrame([dict(chain=k.split("_c")[1].split("_")[0], e=e10(x, g)[0]) for k, x in good])
                bias = eff.e.mean(); ch = eff.groupby("chain").e.mean()
                se = ch.std(ddof=1) / len(ch) ** .5 if len(ch) > 1 else np.nan
                lean = bias
                if g == "lob" and KR:
                    kr = [(k, x) for k, x in KR.items() if k.endswith(f"_{c}") and numerical(x)]
                    if len(kr) >= 16:
                        # the known effect of a refit is its source draw's E10_total (the refit JSON's own "truth" is the strict-null zero)
                        KS = load(batches["kref"].replace("refit", "source"))
                        def known(k, x):
                            c_ = k.split("_c")[1].split("_")[0]
                            return KS[f"{prefix}_known_effect_source_{g}_c{c_}"]["draw_E10_total"][x["null_index"]]
                        kl_ = pd.DataFrame([dict(chain=k.split("_c")[1].split("_")[0], d=e10(x, g)[0] - known(k, x), t=known(k, x)) for k, x in kr])
                        add(family, g, curve, "D8 known-effect lean", "REPORTED",
                            f"{len(kr)} usable, mean known effect {kl_.t.mean():+.3f}, lean {kl_.d.mean():+.3f} (chain SE {kl_.groupby('chain').d.mean().std(ddof=1) / 2:.3f})")
                        lean = max(bias, kl_.d.mean())
                lo_a, hi_a = lo - lean, hi - lean
                add(family, g, curve, "D3 known-zero bias", "ROBUST" if (lo_a > 0 or hi_a < 0) else "NOT ROBUST",
                    f"lean {bias:+.3f} (chain SE {se:.3f}); offset used {lean:+.3f}; adjusted interval [{lo_a:+.3f}, {hi_a:+.3f}]")
            hs = [x for k, x in H.items() if k.startswith(f"{prefix}_hold_{g}_{c}_")]
            if hs:
                sc = {p_: np.mean([x["count_holdout"][g][f"{p_}|all"]["mean_log_score"] for x in hs if f"{p_}|all" in x["count_holdout"][g]])
                      for p_ in sorted({k.split("|")[0] for x in hs for k in x["count_holdout"][g] if k.endswith("|all")})}
                add(family, g, curve, "held-out log score (report)", "REPORTED",
                    f"{len(hs)} splits; mean log score per unit " + ", ".join(f"{p_} {v:.3f}" for p_, v in sc.items()))
        if len(misses_by_curve) == 2:
            both = sorted(misses_by_curve["rw"] & misses_by_curve["piecewise"])
            add(family, g, "both", "D9 summaries missed under both curves", "BOUNDED" if both else "CLEAR",
                ", ".join(both) or "none")
    if kl:
        for g in taxa:
            for curve, c in CURVES:
                d = kl.get(f"{prefix}_kl_ppc_{g}_{c}")
                if d is None:
                    add(family, g, curve, "KFM+LTER-only response", "INCOMPLETE", "fit not returned"); continue
                core = d["count_ppc"][g]; m_core = [k for k, v in core.items() if outside(v)]
                m, lo, hi = e10(d, g)
                add(family, g, curve, "KFM+LTER-only response", "REPORTED",
                    f"E10 {m:+.3f} [{lo:+.3f}, {hi:+.3f}]; {len(m_core)} of {len(core)} summaries outside; "
                    f"numerical {'ok' if numerical(d) else 'NOT ok'}")


density("F1 hurdle_cell", "hc", ("lob", "shp", "kelp"),
        dict(ppc="fix_hc_ppc", hold="fix_hc_holdout", perm="fix_hc_permute", plac="fix_hc_placebo",
             nref="fix_hc_null_refit", kref="fix_hc_known_refit"))
density("F1 attempt 2: hurdle_occ (kelp)", "ho", ("kelp",),
        dict(ppc="fix_ho_ppc", hold="none", perm="fix_ho_permute", plac="fix_ho_placebo", nref="fix_ho_null_refit"))
density("F1 attempt 2: hurdle_cell_varyphi (lobster)", "hv", ("lob",),
        dict(ppc="fix_hv_ppc", hold="none", perm="fix_hv_permute", plac="fix_hv_placebo", nref="fix_hv_null_refit", kref="fix_hv_known_refit"))
hh_main = load("fix_hh_main+fix_hh_main_backup")
density("F2 hurdle_cell_heap", "hh", ("pur", "red"),
        dict(ppc="fix_hh_main+fix_hh_main_backup", hold="fix_hh_main", perm="fix_hh_permute", plac="fix_hh_placebo",
             nref="fix_hh_null_refit"), kl=hh_main)
density("F1 hurdle_cell, sheephead without Webster's Arch (21 Nov, researcher advice)", "hw", ("shp",),
        dict(ppc="fix_hw_ppc", hold="fix_hw_holdout", perm="fix_hw_permute", plac="fix_hw_placebo", nref="fix_hw_null_refit"))
density("F5 FINAL ROUND (24 Nov R10-R13): density, cluster trend; urchins as station-year totals", "fd", ("lob", "shp", "kelp", "pur", "red"),
        dict(ppc="fix_fd_ppc", hold="fix_fd_holdout", perm="fix_fd_permute+fix_r24_kelp", plac="fix_fd_placebo", nref="fix_fd_null_refit"))   # R24: reruns override
density("R14 (25 Nov): urchin station-year totals, hurdle_varyphi, cluster trend", "fh", ("pur", "red"),
        dict(ppc="fix_fh_ppc", hold="fix_fh_holdout", perm="fix_fh_permute", plac="fix_fh_placebo", nref="fix_fh_null_refit"))
density("R14b (26 Nov): urchin station-year totals, plain hurdle, cluster trend", "fb", ("pur", "red"),
        dict(ppc="fix_fb_ppc", hold="fix_fb_holdout", perm="fix_fb_permute", plac="fix_fb_placebo+fix_r24_red", nref="fix_fb_null_refit"))   # R24
density("R15 (26 Nov): purple urchin, R14 with bounded dispersion slope", "fv", ("pur",),
        dict(ppc="fix_fv_ppc", hold="fix_fv_holdout", perm="fix_fv_permute", plac="fix_fv_placebo", nref="fix_fv_null_refit"))
density("R21 (26 Nov): purple urchin, R15 with fixed starting values", "fw", ("pur",),
        dict(ppc="fix_fw_ppc", hold="fix_fw_holdout", perm="fix_fw_permute", plac="fix_fw_placebo", nref="fix_fw_null_refit"))
density("R22 (27 Nov): purple urchin, partially pooled dispersion slopes", "fy", ("pur",),
        dict(ppc="fix_fy_ppc", hold="fix_fy_holdout", perm="fix_fy_permute+fix_r27_pur", plac="fix_fy_placebo+fix_r27_pur", nref="fix_fy_null_refit+fix_r25_pur"))
density("R22 random walk at tree depth 13 (28 Nov; sampler setting only, as R16)", "fy", ("pur",),
        dict(ppc="fix_fy_ppc_d13", hold="none", perm="fix_fy_permute+fix_r27_pur", plac="fix_fy_placebo+fix_r27_pur", nref="fix_fy_null_refit+fix_r25_pur"))
density("R16 (26 Nov): kelp plants, F5 piecewise fit at tree depth 13", "fg", ("kelp",),
        dict(ppc="fix_fg_ppc", hold="none", perm="none", plac="none", nref="none"))
oh_ppc = load("fix_oh_ppc")
density("F2 attempt 2: hurdle_occ_heap", "oh", ("pur", "red"),
        dict(ppc="fix_oh_ppc", hold="none", perm="fix_oh_permute", plac="fix_oh_placebo",
             nref="fix_oh_null_refit"), kl=oh_ppc)

# ---- F3 mass: M1-M9 with the 12 Nov rules -----------------------------------------------------------------------
def merged(tr_batch, sw_batch):
    """Attempt 2 as run: lobster, urchins and kelp from the tr batch, sheephead (without the four Webster's Arch
    stations) from the sw batch, keys renamed to the tr prefix (plan 23 Nov: the 100-simulation rule pools all five)."""
    a = {k: v for k, v in load(tr_batch).items() if "_shp_" not in k}
    a.update({"tr_" + k[3:]: v for k, v in load(sw_batch).items()})
    return a


def kfm_dropped(F, P3, FAM3, kd):
    """Plan 23 Nov R7 (reported only): main-fit effects with KFM mass groups left out, beside the full-data fit."""
    for g in ("pur", "red", "kelp", "shp"):
        for c in ("rw", "pw"):
            full = F.get(f"{P3}_{'mx' if g == 'shp' else 'mm'}_{g}_{c}_s1"); r = kd.get(f"kd_{P3}_{'mx' if g == 'shp' else 'mm'}_{g}_{c}_s1")
            if r is None:
                add(FAM3, g, c, "R7 KFM sizes left out", "INCOMPLETE", "fit not returned"); continue
            fmt = lambda x, q: f"{x[f'{g}:{q}']['mean']:+.2f} [{x[f'{g}:{q}']['5.0%']:+.2f}, {x[f'{g}:{q}']['95.0%']:+.2f}]"
            add(FAM3, g, c, "R7 KFM sizes left out", "REPORTED",
                "; ".join(f"{q.split('_')[1]} {fmt(r, q)}" + (f" (all data {fmt(full, q)})" if full else "") for q in ("E10_total", "E10_mass", "E10_biomass"))
                + f"; numerical {'ok' if numerical(r) else 'NOT ok'}")


KD = load("fix_kd_real")
KD.update({"kd_fm_" + k[3:]: v for k, v in load("fix_fk_real").items()})   # F5 R7 runs, keyed like the fix8 ones
for FAM3, P3, B3R, B3S in (("F3 lognormal_ind", "ln", "fix_ln_real", "fix_ln_sim"),
                           ("F3 attempt 2: lognormal_trc", "tr", "fix_tr_real", "fix_tr_sim"),
                           ("F3 attempt 2, sheephead without Webster's Arch", "sw", "fix_sw_real", "fix_sw_sim"),
                           ("F3 attempt 2 as run (lobster, urchins, kelp + sheephead without Webster's Arch)", "tr", ("fix_tr_real", "fix_sw_real"), ("fix_tr_sim", "fix_sw_sim")),
                           ("F3 attempt 3: skewnorm_ind (23 Nov R6, approved exception)", "sk", "fix_sk_real", "fix_sk_sim"),
                           ("F5 FINAL ROUND: mass, skewnorm_ind + cluster trends (24 Nov R10-R13)", "fm", "fix_fm_real+fix_r28_shp", "fix_fm_sim"),
                           ("R23 (28 Nov): purple urchin mass gates on the R22 count model with pre-trend", "fq", "fix_fq_real+fix_r26_pur", "none"),
                           ("R23 (28 Nov): red urchin mass gates on the R14b count model with pre-trend", "fr", "fix_fr_real+fix_r28_red", "none"),
                           ("R29 (4 Dec): lobster mass gates with pre-trend, matching the cleared count model", "fx", "fix_fx_real", "none"),
                           ("R33 (6 Dec): sheephead mass gates with pre-trend, matching the cleared count model", "fh", "fix_fh_real", "none")):
    F = merged(*B3R) if isinstance(B3R, tuple) else load(B3R); S = merged(*B3S) if isinstance(B3S, tuple) else load(B3S)
    if P3 in ("sk", "fm") or isinstance(B3R, tuple):
        add(FAM3, "all", "", "R9 sizes used", "REPORTED", "only animals measured at the station itself; no borrowed or calibrated sizes (data_mass.py)")
    MT = ("lob", "shp", "pur", "red", "kelp")
    main = lambda g, c, s: F.get(f"{P3}_{'mx' if g == 'shp' else 'mm'}_{g}_{c}_s{s}")
    rs = [(g, c, s, main(g, c, s)) for g in MT for c, s in (("rw", 1), ("rw", 2), ("pw", 1))]
    done = all(r is not None for *_, r in rs)
    add(FAM3, "all", "", "M1 convergence", "INCOMPLETE" if not done else ("PASS" if all(strict(r) for *_, r in rs) else "FAIL"),
        "; ".join(f"{g} {c} s{s}: " + ("not returned" if r is None else f"{r['worst_rhat']:.3f}/{r['min_neff']:.0f}/{r['divergences']}") for g, c, s, r in rs))
    d2 = {g: max(abs(main(g, "rw", 1)[f"{g}:{q}"]["mean"] - main(g, "rw", 2)[f"{g}:{q}"]["mean"]) for q in ("E10_total", "E10_mass", "E10_biomass"))
          for g in MT if main(g, "rw", 1) and main(g, "rw", 2)}
    add(FAM3, "all", "", "M2 seeds agree", "INCOMPLETE" if len(d2) < 5 else ("PASS" if max(d2.values()) < .05 else "FAIL"),
        "; ".join(f"{g} {v:.3f}" for g, v in d2.items()))
    for g in MT:
        for c in ("rw", "pw"):
            r = main(g, c, 1)
            if r:
                add(FAM3, g, c, "effects (main fit)", "REPORTED",
                    "; ".join(f"{q.split('_')[1]} {r[f'{g}:{q}']['mean']:+.2f} [{r[f'{g}:{q}']['5.0%']:+.2f}, {r[f'{g}:{q}']['95.0%']:+.2f}]"
                              for q in ("E10_total", "E10_mass", "E10_biomass")))


    def sim_rule(scs, label):
        for sc in scs:
            cov = {q: [] for q in ("E10_mass", "E10_biomass")}; ex = []
            for g in MT:
                for k, r in S.items():
                    if not k.startswith(f"{P3}_v_sim_{sc}_{g}_"):
                        continue
                    for q in cov:
                        t = r["truth"][g][q]; lo, hi = r[f"{g}:{q}"]["5.0%"], r[f"{g}:{q}"]["95.0%"]
                        cov[q].append(lo <= t <= hi)
                    lo, hi = r[f"{g}:E10_mass"]["5.0%"], r[f"{g}:E10_mass"]["95.0%"]; ex.append(lo > 0 or hi < 0)
            for q, c_ in cov.items():
                n = len(c_); thr = .9 - 2 * np.sqrt(.09 / max(n, 1))
                res = "INCOMPLETE" if n < 100 else ("PASS" if np.mean(c_) >= thr - 1e-9 else "FAIL")  # 84 of 100 meets ">= 0.84"; guard against float rounding
                add(FAM3, "all", "", f"{label} {sc} {q.split('_')[1]} coverage", res, f"{np.mean(c_) if n else float('nan'):.2f} of {n} (rule >= {thr:.2f})")
            if sc in ("null", "trend") and ex:
                add(FAM3, "all", "", f"{label} {sc} mass intervals excluding zero", "INCOMPLETE" if len(ex) < 100 else ("PASS" if np.mean(ex) <= .16 else "FAIL"), f"{np.mean(ex):.2f} of {len(ex)} (rule <= 0.16)")


    M7 = []
    sim_rule(("std", "null", "trend"), "M3")
    sim_rule(("bimodal", "visitnoise", "coupled"), "M4")
    for g in MT:
        for c in ("rw", "pw"):
            r = F.get(f"{P3}_v_time_{g}_{c}")
            if r:
                ok = all(r[f"{g}:{q}"]["5.0%"] <= 0 <= r[f"{g}:{q}"]["95.0%"] for q in ("E10_mass", "E10_biomass"))
                add(FAM3, g, c, "M5 time placebo", "PASS" if ok else "FAIL",
                    "; ".join(f"{q.split('_')[1]} {r[f'{g}:{q}']['mean']:+.2f} [{r[f'{g}:{q}']['5.0%']:+.2f}, {r[f'{g}:{q}']['95.0%']:+.2f}]" for q in ("E10_total", "E10_mass", "E10_biomass")))
        sp = [r for k, r in F.items() if k.startswith(f"{P3}_v_space_{g}_")]
        if sp:
            msg, ok = [], True
            for q in ("E10_mass", "E10_biomass"):
                v = np.array([r[f"{g}:{q}"]["mean"] for r in sp]); x = np.array([r[f"{g}:{q}"]["5.0%"] > 0 or r[f"{g}:{q}"]["95.0%"] < 0 for r in sp])
                bad = x.mean() > .25 or ((np.all(v > 0) or np.all(v < 0)) and abs(v.mean()) > .22)
                ok &= not bad; msg.append(f"{q.split('_')[1]} mean {v.mean():+.2f}, {x.sum()}/{len(sp)} exclude zero")
            add(FAM3, g, "rw", "M6 space placebo", ("PASS" if ok else "FAIL") if len(sp) >= 10 else "INCOMPLETE", "; ".join(msg))
            m0_ = main(g, "rw", 1)
            if m0_ and len(sp) >= 10 and (P3 in ("sk", "fm") or isinstance(B3R, tuple)):
                # plan 23 Nov R8 (reported only): the main-fit effect beside the reference-only placebo effects
                msg8 = []
                for q in ("E10_mass", "E10_biomass"):
                    v = np.array([r[f"{g}:{q}"]["mean"] for r in sp]); o = m0_[f"{g}:{q}"]["mean"]
                    k8 = int((v >= o).sum()) if o > 0 else int((v <= o).sum())
                    msg8.append(f"{q.split('_')[1]} observed {o:+.2f}, placebos mean {v.mean():+.2f} SD {v.std(ddof=1):.2f}, "
                                f"{k8} of {len(v)} at least as large, observed minus placebo mean {o - v.mean():+.2f}")
                add(FAM3, g, "rw", "R8 effect against placebos", "REPORTED", "; ".join(msg8))
        pp = F.get(f"{P3}_v_ppc_{g}")
        if pp and "mass_ppc" in pp:
            allst = pp["mass_ppc"][g]
            # the 12 Nov rule counts the per-program and contrast statistics; the later size-stratum statistics are reported
            st = {k: v for k, v in allst.items() if not any(x in k for x in ("_n1|", "_n2to9|", "_n10plus|"))}
            outs = [k for k, v in st.items() if outside(v)]
            contrast_out = [k for k in outs if k.startswith("contrast")]
            M7.append((len(outs), len(st), len(contrast_out)))
            ok = not contrast_out
            strat = [k for k, v in allst.items() if k not in st and outside(v)]
            add(FAM3, g, "rw", "M7 mass predictive check (contrasts)", "PASS" if ok else "FAIL",
                f"{len(outs)} of {len(st)} outside: {', '.join(outs) or 'none'}; size strata outside (reported): {', '.join(strat) or 'none'}")
        hs = [r for k, r in F.items() if k.startswith(f"{P3}_v_hold_{g}_")]
        if hs:
            cv = [r["mass_holdout"][g]["coverage90"] for r in hs if g in r.get("mass_holdout", {})]
            add(FAM3, g, "rw", "M8 held-out size groups", ("PASS" if all(.85 <= x <= .95 for x in cv) else "FAIL") if len(cv) == 2 else "INCOMPLETE",
                ", ".join(f"{x:.2f}" for x in cv))
        lo_ = [r for k, r in F.items() if k.startswith(f"{P3}_v_loo_{g}_")]
        m0 = main(g, "rw", 1)
        if lo_ and m0:
            msg, rev = [], []
            for q in ("E10_total", "E10_mass", "E10_biomass"):
                base = m0[f"{g}:{q}"]; clear = base["5.0%"] > 0 or base["95.0%"] < 0
                sh = [r[f"{g}:{q}"]["mean"] - base["mean"] for r in lo_]
                if clear:
                    rev += [q for r in lo_ if np.sign(r[f"{g}:{q}"]["mean"]) != np.sign(base["mean"])]
                msg.append(f"{q.split('_')[1]} largest shift {max(sh, key=abs):+.2f}")
            n_loo = {"lob": 13, "shp": 17, "pur": 13, "red": 13, "kelp": 13}[g]   # one run per MPA with mass data (job lists)
            add(FAM3, g, "rw", "M9 leave one MPA out", ("PASS" if not rev else "FAIL") if len(lo_) >= n_loo else "INCOMPLETE",
                "; ".join(msg) + f"; {len(lo_)} of {n_loo} runs")

    if P3 in ("tr", "sk", "fm") and (P3 in ("sk", "fm") or isinstance(B3R, tuple)):
        kfm_dropped(F, P3, FAM3, KD)
    if M7:
        o, n, c = (sum(x[i] for x in M7) for i in range(3))
        add(FAM3, "all", "rw", "M7 mass predictive check (pooled)",
            "INCOMPLETE" if len(M7) < 5 else ("PASS" if o <= .1 * n and c == 0 else "FAIL"),
            f"{o} of {n} statistics outside (rule <= 10%), {c} contrast statistics outside (rule 0)")

# ---- F4 canopy two-part: C2-C7 for each part -------------------------------------------------------------------
for FAMC, PX, br, bs in (("F4 two-part canopy", "tp", "fix_tp_real", "fix_tp_sim"),
                         ("F4 attempt 2: identified two-part canopy", "tp2", "fix_tp2_real", "fix_tp2_sim"),
                         ("F4 attempt 2, longer chains (C2 and C6 only; other checks are in the block above)", "tp2long", "fix_tp2_long", "none"),
                         ("F5 FINAL ROUND: canopy with cluster trend", "fc", "fix_fc_real+fix_r24_can", "fix_fc_sim"),
                         ("F5 FINAL ROUND: canopy, longer chains (C2 and C6 only)", "fclong", "fix_fc_long", "none")):
    T = load(br); TS = load(bs)
    for g in ("can", "canp"):
        for curve, c in CURVES:
            r = T.get(f"{PX}_can_spring_{c}")
            if r is None:
                add(FAMC, g, curve, "C2 convergence", "INCOMPLETE", "not returned"); continue
            m, lo, hi = e10(r, g)
            add(FAMC, g, curve, "C2 convergence", "PASS" if strict(r) else "FAIL", f"{r['worst_rhat']:.3f}/{r['min_neff']:.0f}/{r['divergences']}")
            add(FAMC, g, curve, "E10", "REPORTED", f"{m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
            pe = [e10(x, g) for k, x in T.items() if k.startswith(f"{PX}_can_perm_{c}_") and numerical(x)]
            if len(pe) >= 30:
                mm_ = np.array([p_[0] for p_ in pe]); sd = mm_.std(ddof=1); cz = np.mean([p_[1] <= 0 <= p_[2] for p_ in pe])
                at = int((mm_ >= m).sum()) if m > 0 else int((mm_ <= m).sum())
                add(FAMC, g, curve, "C4 shuffles R1a bias", "PASS" if abs(mm_.mean()) <= 2 * sd / len(mm_) ** .5 else "FAIL", f"mean {mm_.mean():+.3f}, SD {sd:.3f}, n {len(mm_)}")
                add(FAMC, g, curve, "C4 shuffles R1b calibration", "PASS" if .80 <= cz <= .97 else "FAIL", f"{cz:.0%} of intervals cover zero; randomization p {(at + 1) / (len(mm_) + 1):.3f}")
            else:
                add(FAMC, g, curve, "C4 shuffles", "INCOMPLETE", f"{len(pe)} usable")
            tp = [T.get(f"{PX}_can_time_{c}_y{y}") for y in (1990, 1993, 1996, 1999)]
            if all(tp):
                n0 = sum(e10(x, g)[1] <= 0 <= e10(x, g)[2] for x in tp)
                add(FAMC, g, curve, "C5 time placebo", "PASS" if n0 >= 3 else "FAIL", f"{n0} of 4 cover zero")
        s2, s1 = T.get(f"{PX}_can_spring_rw_s2"), T.get(f"{PX}_can_spring_rw")
        if s1 and s2:
            dd = abs(e10(s1, g)[0] - e10(s2, g)[0]); add(FAMC, g, "rw", "C6 seeds", "PASS" if dd < .05 else "FAIL", f"{dd:.3f}")
        for sc in ("std", "null"):
            rr = [x for k, x in TS.items() if k.startswith(f"{PX}_can_sim_{sc}_")]
            if len(rr) >= 20:
                tr = [x["truth"][g]["E10_total"] for x in rr]
                cov = sum(e10(x, g)[1] <= t <= e10(x, g)[2] for x, t in zip(rr, tr)); exz = sum(e10(x, g)[1] > 0 or e10(x, g)[2] < 0 for x in rr)
                ok = cov >= 16 if sc == "std" else exz <= 4
                add(FAMC, g, "rw", f"C3 calibration {sc}", "PASS" if ok else "FAIL", f"cover truth {cov}/20; exclude zero {exz}/20")
            else:
                add(FAMC, g, "rw", f"C3 calibration {sc}", "INCOMPLETE", f"{len(rr)} of 20")
        loo = [x for k, x in T.items() if k.startswith(f"{PX}_can_loo_")]
        if loo and s1:
            m, lo, hi = e10(s1, g); clear = lo > 0 or hi < 0
            sh = [e10(x, g)[0] - m for x in loo]; rev = clear and any(np.sign(e10(x, g)[0]) != np.sign(m) for x in loo)
            add(FAMC, g, "rw", "C7 leave one MPA out", "FAIL" if rev else "PASS", f"{len(loo)} runs, largest shift {max(sh, key=abs):+.2f}")
        r = T.get(f"{PX}_can_spring_rw")
        if r and "canopy_ppc" in r and g == "can":
            st = r["canopy_ppc"]["can"]; outs = [k for k, v in st.items() if outside(v)]
            add(FAMC, "can", "rw", "C9 predictive (absence and positive)", "REPORTED", f"{len(outs)} of {len(st)} outside: {', '.join(outs[:12]) or 'none'}")


# Plan 26 Nov R17-R20 (reported beside the gates they bear on; no gate is replaced)
FAMX = "R17-R20 (26 Nov): lobster shuffles and prior sensitivity, purple placebo leave-one-out, kelp simulation arm"
_FM = load("fix_fm_real"); _fmt = lambda x, g, q: f"{x[f'{g}:{q}']['mean']:+.2f} [{x[f'{g}:{q}']['5.0%']:+.2f}, {x[f'{g}:{q}']['95.0%']:+.2f}]"
_PP = load("fix_fp_perm")
for c in ("rw", "pw"):
    obs = _FM.get(f"fm_mm_lob_{c}_s1")
    # usable = R-hat <= 1.05 and divergences <= 1%, as array.slurm's own validity test. numerical() also asks for
    # < 1% of transitions at the tree-depth ceiling, a density-gate rule the mass fits (default depth 10) never met
    # and M1/M6 do not apply; using it here returned 0 usable shuffles (corrected 27 Nov, before reading any result).
    sh = [x for k, x in _PP.items() if k.startswith(f"fp_perm_lob_{c}_p")
          and x["worst_rhat"] <= 1.05 and x["divergences"] <= .01 * x["chains"] * x["samples"] / x.get("thin", 1)]
    for q in ("E10_mass", "E10_biomass"):
        if obs is None or len(sh) < 16:
            add(FAMX, "lob", c, f"R17 label permutation, {q.split('_')[1]}", "INCOMPLETE", f"{len(sh)} usable shuffles"); continue
        v = np.array([x[f"lob:{q}"]["mean"] for x in sh]); o = obs[f"lob:{q}"]["mean"]
        at = int((v >= o).sum()) if o > 0 else int((v <= o).sum())
        add(FAMX, "lob", c, f"R17 label permutation, {q.split('_')[1]}", "PASS" if at <= 1 else "FAIL",
            f"{len(sh)} usable, mean {v.mean():+.3f} (SD {v.std(ddof=1):.3f}), {at} at least as large as {o:+.3f}")
# R29 (4 Dec): the same shuffles with the pre-trend term, against the R29 main fits
_FX = load("fix_fx_real"); _PX = load("fix_fxp_perm")
for c in ("rw", "pw"):
    obs = _FX.get(f"fx_mm_lob_{c}_s1")
    sh = [x for k, x in _PX.items() if k.startswith(f"fxp_perm_lob_{c}_p")
          and x["worst_rhat"] <= 1.05 and x["divergences"] <= .01 * x["chains"] * x["samples"] / x.get("thin", 1)]
    for q in ("E10_mass", "E10_biomass"):
        if obs is None or len(sh) < 16:
            add(FAMX, "lob", c, f"R29 label permutation with pre-trend, {q.split('_')[1]}", "INCOMPLETE", f"{len(sh)} usable shuffles"); continue
        v = np.array([x[f"lob:{q}"]["mean"] for x in sh]); o = obs[f"lob:{q}"]["mean"]
        at = int((v >= o).sum()) if o > 0 else int((v <= o).sum())
        add(FAMX, "lob", c, f"R29 label permutation with pre-trend, {q.split('_')[1]}", "PASS" if at <= 1 else "FAIL",
            f"{len(sh)} usable, mean {v.mean():+.3f} (SD {v.std(ddof=1):.3f}), {at} at least as large as {o:+.3f}")
_FS = load("fix_fs_real")
for c in ("rw", "pw"):
    r = _FS.get(f"fs_mm_lob_{c}_s1"); b0 = _FM.get(f"fm_mm_lob_{c}_s1")
    if r:
        add(FAMX, "lob", c, "R18 effects, mass prior scale 2", "REPORTED",
            "; ".join(f"{q.split('_')[1]} {_fmt(r, 'lob', q)}" + (f" (scale 1: {_fmt(b0, 'lob', q)})" if b0 else "") for q in ("E10_total", "E10_mass", "E10_biomass"))
            + f"; R-hat {r['worst_rhat']:.3f}, ESS {r['min_neff']:.0f}")
pp = _FS.get("fs_v_ppc_lob")
if pp and "mass_ppc" in pp:
    st = {k: v for k, v in pp["mass_ppc"]["lob"].items() if not any(x in k for x in ("_n1|", "_n2to9|", "_n10plus|"))}
    outs = [k for k, v in st.items() if outside(v)]
    add(FAMX, "lob", "rw", "R18 M7 mass predictive check, mass prior scale 2", "FAIL" if any(k.startswith("contrast") for k in outs) else "PASS",
        f"{len(outs)} of {len(st)} outside: {', '.join(outs) or 'none'}")
else:
    add(FAMX, "lob", "rw", "R18 M7 mass predictive check, mass prior scale 2", "INCOMPLETE", "fit not returned")
_FL = load("fix_fl_real")
for c in ("rw", "pw"):
    for i, m_ in enumerate(("Harris Point", "Santa Barbara Island", "Scorpion")):
        r = _FL.get(f"fl_time_pur_{c}_omit{i}")
        if r:
            add(FAMX, "pur", c, f"R19 M5 time placebo without {m_}", "REPORTED",
                "; ".join(f"{q.split('_')[1]} {_fmt(r, 'pur', q)}" for q in ("E10_total", "E10_mass", "E10_biomass")) + f"; numerical {'ok' if numerical(r) else 'NOT ok'}")
_FZ = load("fix_fz_sim")
for sc in ("std", "null", "trend", "bimodal", "visitnoise", "coupled"):
    rs_ = [r for k, r in _FZ.items() if k.startswith(f"fz_v_sim_{sc}_kelp_") and "truth" in r]
    if rs_:
        cv = {q: np.mean([r[f"kelp:{q}"]["5.0%"] <= r["truth"]["kelp"][q] <= r[f"kelp:{q}"]["95.0%"] for r in rs_]) for q in ("E10_total", "E10_mass", "E10_biomass")}
        add(FAMX, "kelp", "rw", f"R20 kelp simulation coverage, {sc}", "REPORTED",
            "; ".join(f"{q.split('_')[1]} {v:.2f}" for q, v in cv.items()) + f"; {len(rs_)} runs, {sum(r['worst_rhat'] <= 1.05 for r in rs_)} with R-hat <= 1.05")

df = pd.DataFrame(rows)
V.mkdir(parents=True, exist_ok=True)
df.to_csv(V / "scorecard.csv", index=False)
L = ["# Fixes of 17 November: gate scorecard", "",
     "Rules: `docs/FIXES_PLAN_20261117.md` and the plans it points to, unchanged. Review only; nothing is adopted. "
     "INCOMPLETE means runs are missing, never a pass.", ""]
for fam, part in df.groupby("family", sort=False):
    L += [f"## {fam}", "", "| Response | Curve | Check | Result | Detail |", "|---|---|---|---|---|"]
    L += [f"| {NAME.get(r.taxon, r.taxon)} | {r.curve} | {r.check} | {r.result} | {r.detail} |" for r in part.itertuples()]
    L += [""]
(BASE / "REPORT_fixes_20261117.md").write_text("\n".join(L) + "\n")
print(df.groupby(["family", "result"]).size().to_string())
