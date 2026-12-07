#!/usr/bin/env python3
"""R31 source check (declared 5 Dec 07:10, docs/FIXES_PLAN_20261117.md).

Per urchin taxon and program, over the 20 standard-scenario simulated data sets: the median simulated share of
empty station-years must be within 0.10 of the observed share, and the median simulated positive median within a
factor of 3 of the observed. A taxon is INCOMPLETE until all 20 standard sets are back; failure labels the
calibration "generator unlike the data" and does not stop it being reported.
Also reports, for the standard sets returned, how many meet R-hat <= 1.05 and the strict rule.
"""
import glob, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "outputs/joint_model_20261109/validation/fix_20261117/fix_fu_sim"
OUT = ROOT / "outputs/joint_model_20261109/REPORT_r31_source_check.md"
N_STD = 20


def main():
    lines = ["# R31: does the urchin simulator look like the data?", "",
             "Rule (fixed 5 Dec 07:10, before any fit): per program, over the 20 standard simulated data sets, median simulated empty share within 0.10 of observed, "
             "and median simulated positive median within a factor of 3 of observed. INCOMPLETE means sets are missing, never a pass.", "",
             "| Taxon | Program | Sets | Empty share: simulated (median) vs observed | Positive median: simulated (median) vs observed | Ratio | Result |",
             "|---|---|---|---|---|---|---|"]
    conv = []
    for tx, name in (("pur", "Purple urchin"), ("red", "Red urchin")):
        fs = sorted(glob.glob(str(D / f"fu_v_sim_std_{tx}_s*.json")))
        sc = []
        rh = 0; strict = 0
        for f in fs:
            d = json.load(open(f)); t = d["truth"]
            k = [x for x in t if isinstance(t[x], dict) and "source_check" in t[x]]
            if k:
                sc.append(t[k[0]]["source_check"])
            rh += d["worst_rhat"] <= 1.05
            strict += d["worst_rhat"] < 1.01 and d["min_neff"] > 400 and d["divergences"] == 0
        conv.append(f"- {name}: {len(fs)} of {N_STD} standard sets back; {rh} with R-hat <= 1.05; {strict} meet the strict rule.")
        if not sc:
            lines.append(f"| {name} | all | 0/{N_STD} | | | | INCOMPLETE |"); continue
        for prog in sorted(sc[0]):
            zs = np.median([s[prog]["simulated"]["zero_share"] for s in sc]); zo = sc[0][prog]["observed"]["zero_share"]
            ms = np.median([s[prog]["simulated"]["positive_median"] for s in sc]); mo = sc[0][prog]["observed"]["positive_median"]
            ratio = ms / mo if mo else np.nan
            ok = abs(zs - zo) <= 0.10 and (1 / 3) <= ratio <= 3
            res = ("PASS" if ok else "FAIL (generator unlike the data)") if len(sc) >= N_STD else "INCOMPLETE"
            lines.append(f"| {name} | {prog} | {len(sc)}/{N_STD} | {zs:.3f} vs {zo:.3f} | {ms:.1f} vs {mo:.1f} | {ratio:.2f} | {res} |")
    lines += ["", "## Convergence of the standard sets", ""] + conv
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
