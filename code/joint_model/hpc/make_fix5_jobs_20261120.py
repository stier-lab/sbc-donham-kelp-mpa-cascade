"""Job lists for the 20 Nov resolution plan R1 (size model attempt 2, mass_obs lognormal_trc). Run on GRIT:
    python3 make_fix5_jobs_20261120.py
Reads the 17 Nov size lists (mpa-fix-ln-20261117/jobs/fix_ln_{real,sim}.tsv) and writes fix_tr_{real,sim}.tsv into
mpa-fix5-20261120/jobs with: --mass-obs lognormal_trc; count families as now chosen (lobster and sheephead
hurdle_cell, kelp plants hurdle_occ, urchins hurdle_occ_heap); sheephead real fits with doubled chains (R1, M1).
Everything else in each line is unchanged."""
from pathlib import Path
SRC = Path("/home/hpc-scratch/astier/mpa-fix-ln-20261117/jobs"); DST = Path("/home/hpc-scratch/astier/mpa-fix5-20261120/jobs")
FAM = {"lob": "hurdle_cell", "shp": "hurdle_cell", "kelp": "hurdle_occ", "pur": "hurdle_occ_heap", "red": "hurdle_occ_heap"}
CH, CH2 = "--warmup 3000 --samples 6000 --thin 2", "--warmup 6000 --samples 12000 --thin 4"
for kind in ("real", "sim"):
    out = []
    for line in (SRC / f"fix_ln_{kind}.tsv").read_text().splitlines():
        name, a = line.split("\t", 1)
        assert a.count("--mass-obs lognormal_ind") == 1, line
        a = a.replace("--mass-obs lognormal_ind", "--mass-obs lognormal_trc")
        t = a.split("--taxa ")[1].split()[0]
        if "--count-obs " in a:
            old = a.split("--count-obs ")[1].split()[0]
            a = a.replace(f"--count-obs {old}", f"--count-obs {FAM[t]}")
        if kind == "real" and t == "shp":
            assert CH in a, line
            a = a.replace(CH, CH2)
        assert name.startswith("ln_")
        out.append("tr_" + name[3:] + "\t" + a)
    (DST / f"fix_tr_{kind}.tsv").write_text("\n".join(out) + "\n")
    print(kind, len(out))
