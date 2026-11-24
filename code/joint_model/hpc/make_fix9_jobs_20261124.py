"""Job lists for the final round (plan 24 Nov R10-R13, model F5). Run on GRIT: python3 make_fix9_jobs_20261124.py
Copies the D, M and C lists already used, adding the F5 flags and nothing else:
  every fit/simulate line and null source      --cluster-drift
  urchin (pur, red) count lines                --count-obs/--family hurdle_occ_heap -> nb, plus --station-year
  mass lines (from fix8 sk, attempt 3)         --mass-cluster (skewnorm_ind already set)
Writes mpa-fix9-20261124/jobs/fix_fd_*.tsv (D), fix_fm_{real,sim}.tsv (M), fix_fk_real.tsv (R7), fix_fc_{real,sim,long}.tsv (C)."""
from pathlib import Path
B = Path("/home/hpc-scratch/astier"); N = B / "mpa-fix9-20261124"; DST = N / "jobs"; DST.mkdir(parents=True, exist_ok=True)
URCH = ("pur", "red")

def lines(path):
    return [l.split("\t", 1) for l in Path(path).read_text().splitlines() if l.strip()]

def taxon(a):
    for key in ("--taxa ", "--taxon "):
        if key in a:
            return a.split(key)[1].split()[0]
    raise ValueError(a)

def f5(a, mass=False):
    t = taxon(a)
    if t in URCH:
        for key in ("--count-obs hurdle_occ_heap", "--family hurdle_occ_heap"):
            a = a.replace(key, key.split()[0] + " nb")
        assert "hurdle_occ_heap" not in a, a
        a += " --station-year"
    a += " --cluster-drift"
    if mass:
        assert "--mass-obs skewnorm_ind" in a, a
        a += " --mass-cluster"
    return a

out = {}
# D sets: lobster from hc, kelp from ho, sheephead from hw, urchins from oh
SRC = {"lob": ("mpa-fix-20261117", "hc"), "kelp": ("mpa-fix2-20261117", "ho"), "shp": ("mpa-fix7-20261121", "hw"), "pur": ("mpa-fix4-20261118", "oh"), "red": ("mpa-fix4-20261118", "oh")}
for kind in ("ppc", "holdout", "permute", "placebo", "null_source", "null_refit"):
    rows = []
    for t, (snap, pfx) in SRC.items():
        f = B / snap / "jobs" / f"fix_{pfx}_{kind}.tsv"
        if not f.exists():
            continue
        for n, a in lines(f):
            if taxon(a) != t:
                continue
            assert n.startswith(pfx + "_"), n
            nn = "fd_" + n[len(pfx) + 1:]
            if kind == "null_refit":
                old = f"/home/hpc-scratch/astier/{snap}/out/fix_{pfx}_null_source/{pfx}_null_source_"
                assert a.count(old) == 1, a
                a = a.replace(old, f"{N}/out/fix_fd_null_source/fd_null_source_")
            rows.append((nn, f5(a)))
    out[f"fix_fd_{kind}"] = rows
# M sets from fix8 attempt 3
for kind in ("real", "sim"):
    out[f"fix_fm_{kind}"] = [("fm_" + n[3:], f5(a, mass=True)) for n, a in lines(B / f"mpa-fix8-20261123/jobs/fix_sk_{kind}.tsv")]
out["fix_fk_real"] = [("fk_" + n[6:], f5(a, mass=True)) for n, a in lines(B / "mpa-fix8-20261123/jobs/fix_kd_real.tsv") if n.startswith("kd_sk_")]
# C sets from fix2 tp2
for kind, pfx in (("real", "tp2_"), ("sim", "tp2_"), ("long", "tp2long_")):
    out[f"fix_fc_{kind}"] = [(("fclong_" if kind == "long" else "fc_") + n[len(pfx):], f5(a)) for n, a in lines(B / f"mpa-fix2-20261117/jobs/fix_tp2_{kind}.tsv")]
names = [n for v in out.values() for n, _ in v]
assert len(names) == len(set(names)), "duplicate names"
for k, v in out.items():
    (DST / f"{k}.tsv").write_text("".join(f"{n}\t{a}\n" for n, a in v)); print(k, len(v))
