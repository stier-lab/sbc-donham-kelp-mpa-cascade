"""R34 check 2 (per-MPA refits reproduce the cleared pooled E10 within 0.02) and R35 Harris Point table (report only).
Reads validation/fix_20261117/fix_pm, fix_hp and the cleared fits; writes REPORT_r34_r35.md and r34_r35.csv."""
import json
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[2] / "outputs" / "joint_model_20261109"
V = BASE / "validation" / "fix_20261117"
CLEARED = {"fd_ppc_kelp_rw": "fix_fd_ppc", "ppc_kelp_rw": ("fix_fd_ppc", "fd_ppc_kelp_rw"), "ppc_kelp_pw": ("fix_fg_ppc", "fg_ppc_kelp_pw"),
           "fy_ppc_pur_rw": ("fix_fy_ppc_d13", "fy_ppc_pur_rw"), "fclong_can_spring_rw": ("fix_fc_long", "fclong_can_spring_rw"),
           "fclong_can_spring_pw": ("fix_fc_long", "fclong_can_spring_pw"), "fh_mx_shp_rw_s1": ("fix_fh_real", "fh_mx_shp_rw_s1"),
           "fh_mx_shp_pw_s1": ("fix_fh_real", "fh_mx_shp_pw_s1"), "fr_mm_red_rw_s1": ("fix_r28_red", "fr_mm_red_rw_s1"),
           "fr_mm_red_pw_s1": ("fix_r28_red", "fr_mm_red_pw_s1"), "fq_mm_pur_rw_s1": ("fix_fq_real", "fq_mm_pur_rw_s1"),
           "fq_mm_pur_pw_s1": ("fix_fq_real", "fq_mm_pur_pw_s1")}
DIRS = {"fd": "fix_fd_ppc", "fb": "fix_fb_ppc", "fy": "fix_fy_ppc", "fx": "fix_fx_real", "fm": "fix_fm_real"}


def cleared(stem):
    if stem in CLEARED:
        d, s = CLEARED[stem]
    else:
        d, s = DIRS.get(stem.split("_")[0]), stem
    p = V / str(d) / f"{s}.json"
    return json.load(open(p)) if p.exists() else None


def pooled_keys(r):
    return sorted(k for k, v in r.items() if isinstance(v, dict) and "mean" in v and k.split(":")[-1] in
                  ("E10_direct", "E10_mass", "E10_biomass", "E10_total") and not isinstance(v["mean"], list))


def ci95(r, k):
    i = r.get("intervals95", {}).get(k)
    return (i["q025"][0], i["q975"][0]) if i else (float("nan"), float("nan"))


rows = []
for kind, folder, pre in (("R34 per-MPA refit", "fix_pm", "pm_"), ("R35 without Harris Point", "fix_hp", "hp_")):
    for f in sorted((V / folder).glob(f"{pre}*.json")):
        stem = f.stem[len(pre):]; r = json.load(open(f)); c = cleared(stem)
        for k in pooled_keys(r):
            lo, hi = ci95(r, k)
            row = dict(kind=kind, fit=stem, quantity=k, est=r[k]["mean"], lo95=lo, hi95=hi, worst_rhat=r.get("worst_rhat"),
                       mpa_worst_rhat=r.get("mpa_worst_rhat"))
            if c and k in c:
                clo, chi = ci95(c, k)
                row.update(cleared_est=c[k]["mean"], cleared_lo95=clo, cleared_hi95=chi, diff=r[k]["mean"] - c[k]["mean"])
                if kind.startswith("R34"):
                    row["check2"] = "PASS" if abs(row["diff"]) <= 0.02 else "FAIL"
                else:
                    z_old = "excludes 0" if (clo > 0 or chi < 0) else "spans 0"; z_new = "excludes 0" if (lo > 0 or hi < 0) else "spans 0"
                    row["answer_about_zero"] = z_new if z_new == z_old else f"CHANGES: {z_old} -> {z_new}"
            rows.append(row)
d = pd.DataFrame(rows)
d.round(4).to_csv(BASE / "r34_r35.csv", index=False)
f2 = lambda x: f"{x:+.2f}"
L = ["# R34 check 2 and R35 Harris Point omission (generated)", "",
     "R34: each per-MPA refit must reproduce its cleared fit's pooled E10 within 0.02. R35: pooled E10 without Harris Point SMR beside the cleared fit (report only; the 95% answer about zero is flagged when it changes). 95% intervals.", ""]
for kind in ("R34 per-MPA refit", "R35 without Harris Point"):
    s = d[d.kind == kind]
    L += [f"## {kind} ({s.fit.nunique()} fits back)", "", "| Fit | Quantity | Refit [95%] | Cleared [95%] | Difference | Result | worst R-hat | per-MPA worst R-hat |", "|---|---|---|---|---|---|---|---|"]
    for _, r in s.iterrows():
        res = r.get("check2") if kind.startswith("R34") else r.get("answer_about_zero")
        cl = "not found" if pd.isna(r.get("cleared_est")) else f"{f2(r.cleared_est)} [{f2(r.cleared_lo95)}, {f2(r.cleared_hi95)}]"
        df = "" if pd.isna(r.get("diff")) else f2(r["diff"])
        L.append(f"| {r.fit} | {r.quantity} | {f2(r.est)} [{f2(r.lo95)}, {f2(r.hi95)}] | {cl} | {df} | {res if isinstance(res, str) else ''} | {r.worst_rhat} | {r.mpa_worst_rhat} |")
    L.append("")
(BASE / "REPORT_r34_r35.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
