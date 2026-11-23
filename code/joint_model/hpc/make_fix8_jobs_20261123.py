"""Job lists for plan 23 Nov R6 (size model attempt 3, mass_obs skewnorm_ind) and R7 (KFM sizes left out). Run on GRIT:
    python3 make_fix8_jobs_20261123.py
Reads the attempt-2 lists already in use (mpa-fix5-20261120: fix_tr_{real,sim,smoke}.tsv for lobster, urchins and kelp;
mpa-fix7-20261121: fix_sw_{real,sim}.tsv for sheephead without the four Webster's Arch stations) and writes into
mpa-fix8-20261123/jobs:
  fix_sk_real.tsv, fix_sk_sim.tsv, fix_sk_smoke.tsv  attempt 3: --mass-obs lognormal_trc -> skewnorm_ind; nothing else changes
  fix_kd_real.tsv   R7: main fits (seed 1, both curves) of red, purple, kelp and sheephead with KFM mass groups left out
                    (--mass-drop KFM --mass-drop KFM-roving), once with the attempt-2 model and once with attempt 3."""
from pathlib import Path
B = Path("/home/hpc-scratch/astier"); DST = B / "mpa-fix8-20261123/jobs"; DST.mkdir(parents=True, exist_ok=True)

def lines(path):
    return [l.split("\t", 1) for l in path.read_text().splitlines() if l.strip()]

def to_sk(a):
    assert a.count("--mass-obs lognormal_trc") == 1, a
    return a.replace("--mass-obs lognormal_trc", "--mass-obs skewnorm_ind")

def taxon(a):
    return a.split("--taxa ")[1].split()[0]

out = {}
for kind in ("real", "sim"):
    tr = [(n, a) for n, a in lines(B / f"mpa-fix5-20261120/jobs/fix_tr_{kind}.tsv") if taxon(a) != "shp"]
    sw = lines(B / f"mpa-fix7-20261121/jobs/fix_sw_{kind}.tsv")
    assert all(taxon(a) == "shp" for _, a in sw) and all(n.startswith("tr_") for n, _ in tr) and all(n.startswith("sw_") for n, _ in sw)
    out[kind] = [("sk_" + n[3:], to_sk(a)) for n, a in tr + sw]
out["smoke"] = [("skm" + n[3:], to_sk(a)) for n, a in lines(B / "mpa-fix5-20261120/jobs/fix_tr_smoke.tsv")]
kd = []
mains = [(n, a) for n, a in lines(B / "mpa-fix5-20261120/jobs/fix_tr_real.tsv") if taxon(a) in ("pur", "red", "kelp") and n.endswith("_s1.json") and "_mm_" in n]
mains += [(n, a) for n, a in lines(B / "mpa-fix7-20261121/jobs/fix_sw_real.tsv") if n.endswith("_s1.json") and "_mx_" in n]
assert len(mains) == 8, [n for n, _ in mains]
for n, a in mains:
    assert "--mass-drop" not in a
    stem = n.split("_", 1)[1]
    a2 = a + " --mass-drop KFM --mass-drop KFM-roving"
    kd += [("kd_tr_" + stem, a2), ("kd_sk_" + stem, to_sk(a2))]
out["kd"] = kd
names = [n for v in out.values() for n, _ in v]
assert len(names) == len(set(names))
for k, fn in (("real", "fix_sk_real"), ("sim", "fix_sk_sim"), ("smoke", "fix_sk_smoke"), ("kd", "fix_kd_real")):
    (DST / f"{fn}.tsv").write_text("".join(f"{n}\t{a}\n" for n, a in out[k])); print(fn, len(out[k]))
