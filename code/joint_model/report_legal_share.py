"""R30 scorecard: lobster legal-size share (docs/FIXES_PLAN_20261117.md, 4 Dec 2026). Rules as declared there, unchanged.
Reads outputs/joint_model_20261109/validation/fix_20261117/fix_ls_real and fix_ls_sim; writes REPORT_legal_share.md."""
import json, glob, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/joint_model_20261109"; V = BASE / "validation/fix_20261117"
load = lambda b: {Path(p).stem: json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(V / b / "*.json")))}
TX = sys.argv[1] if len(sys.argv) > 1 else "lob"      # lob (R30) or shp (R32)
PF = {"lob": "ls", "shp": "lsh"}[TX]; NLOO = {"lob": 13, "shp": 17}[TX]
F, S = load(f"fix_{PF}_real"), load(f"fix_{PF}_sim")
usable = lambda d: d["worst_rhat"] <= 1.05 and d["divergences"] <= .01 * d["chains"] * d["samples"]
import gates  # noqa: E402  R36 (9 Dec): paper rule, divergences <= 0.1% of retained draws
strict = gates.paper
fmt = lambda e: f"{e['mean']:+.2f}; 90% [{e['5.0%']:+.2f}, {e['95.0%']:+.2f}]; 95% [{e['q025']:+.2f}, {e['q975']:+.2f}]"
L = [{"lob": "# R30: share of measured lobsters at or above legal size (82.55 mm carapace length)", "shp": "# R32: share of measured sheephead at or above legal size (30.48 cm total length)"}[TX], "",
     "Rules: `docs/FIXES_PLAN_20261117.md`, 4 Dec 11:20, unchanged. Review only. INCOMPLETE means runs are missing, never a pass.",
     "E10 is the log odds ratio of being legal, protected relative to reference, 10 years after protection.", "",
     "| Check | Curve | Result | Detail |", "|---|---|---|---|"]
add = lambda chk, c, res, det: L.append(f"| {chk} | {c} | {res} | {det} |")
mains = [("rw", 1), ("rw", 2), ("pw", 1)]; M = {k: F.get(f"{PF}_mm_{k[0]}_s{k[1]}") for k in mains}
done = all(v is not None for v in M.values())
add("L1 convergence", "", "INCOMPLETE" if not done else ("PASS" if all(strict(v) for v in M.values()) else "FAIL"),
    "; ".join(f"{c} s{s}: " + ("not returned" if v is None else f"{v['worst_rhat']:.3f}/{v['min_neff']:.0f}/{v['divergences']}") for (c, s), v in M.items()))
if M[("rw", 1)] and M[("rw", 2)]:
    d = abs(M[("rw", 1)]["E10"]["mean"] - M[("rw", 2)]["E10"]["mean"]); add("L2 seeds agree", "rw", "PASS" if d < .1 else "FAIL", f"{d:.3f}")
else:
    add("L2 seeds agree", "rw", "INCOMPLETE", "")
for c in ("rw", "pw"):
    m = M[(c, 1)]
    if m is None:
        add("E10 (main fit)", c, "INCOMPLETE", "not returned"); continue
    add("E10 (main fit)", c, "REPORTED", fmt(m["E10"]) + f"; P(>0) {m['E10']['prob_positive']:.3f}; odds ratio {np.exp(m['E10']['mean']):.2f}; "
        f"share at the reference baseline {m['share_ref']['mean']:.2f}, protected at 10 years {m['share_prot10']['mean']:.2f}; "
        f"{m['n_animals']} animals, {m['n_groups']} groups, {m['stations']} stations")
    o = m["E10"]["mean"]
    sh = [x for k, x in F.items() if k.startswith(f"{PF}_perm_{c}_p") and usable(x)]
    if len(sh) >= 16:
        v = np.array([x["E10"]["mean"] for x in sh]); at = int((v >= o).sum()) if o > 0 else int((v <= o).sum())
        add("L5 label permutation", c, "PASS" if at <= 1 else "FAIL", f"{len(sh)} usable, mean {v.mean():+.3f} (SD {v.std(ddof=1):.3f}), {at} at least as large as {o:+.3f}")
    else:
        add("L5 label permutation", c, "INCOMPLETE", f"{len(sh)} usable shuffles")
    if "ppc" in m:
        pc = m["ppc"]; con = pc["contrast_after_protected_minus_reference"]; oth = [k for k, x in pc.items() if x["outside"] and not k.startswith("contrast")]
        add("L7 predictive check", c, "PASS" if (not con["outside"] and len(oth) <= 2) else "FAIL",
            f"contrast observed {con['observed']:+.3f}, replicates [{con['lo']:+.3f}, {con['hi']:+.3f}]; {len(oth)} of {len(pc) - 1} shares outside: {', '.join(oth) or 'none'}")
m = M[("rw", 1)]
pl = [x for k, x in F.items() if k.startswith(f"{PF}_space_s") and usable(x)]
if m and len(pl) >= 8:
    v = np.array([x["E10"]["mean"] for x in pl]); o = m["E10"]["mean"]; ex = sum(x["E10"]["5.0%"] > 0 or x["E10"]["95.0%"] < 0 for x in pl)
    flag = v.mean() * o > 0 and abs(v.mean()) >= .5 * abs(o)
    add("L6 reference-only placebo", "rw", "FLAGGED" if flag else "PASS", f"{len(pl)} usable, mean {v.mean():+.3f} (SD {v.std(ddof=1):.3f}) against observed {o:+.3f}; {ex} intervals exclude zero")
else:
    add("L6 reference-only placebo", "rw", "INCOMPLETE", f"{len(pl)} usable placebos")
lo = [(x["omit_mpa"][0], x["E10"]["mean"]) for k, x in F.items() if k.startswith(f"{PF}_loo_") and usable(x)]
if m and lo:
    w = max(lo, key=lambda t: abs(t[1] - m["E10"]["mean"]))
    add("L9 leave one MPA out", "rw", "REPORTED" if len(lo) == NLOO else "INCOMPLETE",
        f"{len(lo)} of {NLOO} runs; largest shift {w[1] - m['E10']['mean']:+.2f} (without {w[0]}); range {min(v for _, v in lo):+.2f} to {max(v for _, v in lo):+.2f}")
else:
    add("L9 leave one MPA out", "rw", "INCOMPLETE", "0 runs")
for e in ("fitted", "null"):
    rs = [x for k, x in S.items() if k.startswith(f"{PF}_sim_{e}_s")]
    if len(rs) < 20:
        add(f"L3 calibration, {e} effect", "rw", "INCOMPLETE", f"{len(rs)} of 20"); continue
    cov = sum(x["covered90"] for x in rs); exz = sum(x["excludes_zero90"] for x in rs); nu = sum(usable(x) for x in rs)
    err = np.mean([x["E10"]["mean"] - x["truth"]["E10"] for x in rs])
    ok = cov >= 16 and (e == "fitted" or exz <= 4)
    add(f"L3 calibration, {e} effect", "rw", "PASS" if ok else "FAIL", f"cover truth {cov}/20; exclude zero {exz}/20; mean error {err:+.3f}; {nu} with R-hat <= 1.05")
(BASE / ("REPORT_legal_share.md" if TX == "lob" else f"REPORT_legal_share_{TX}.md")).write_text("\n".join(L) + "\n")
print("\n".join(L[5:]))
