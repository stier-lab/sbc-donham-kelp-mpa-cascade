"""Job lists for R15-R20 (plan 26 Nov 08:55). Run on GRIT: python3 make_fix11_jobs_20261126.py
Every list is copied from a list already used, with only the declared change.
  fv  R15  purple fh lists (hurdle_varyphi, station-year); run with MPA_PHI_SLOPE_BOUND=2 in the job environment
  fg  R16  fd_ppc_kelp_pw at --depth 13
  fp  R17  fm_mm_lob_{rw,pw}_s1 with --permute-seed 1..20 (no --save-draws)
  fs  R18  fm_mm_lob_* and fm_v_ppc_lob with --mass-scale 2
  fl  R19  fm_v_time_pur_{rw,pw} with --omit-mpa for each placebo MPA
  fz  R20  fm kelp simulations on the plants-only roster, 4 chains x 3000/3000
Writes mpa-fix11-20261126/jobs/fix_*.tsv."""
import re
from pathlib import Path
B = Path("/home/hpc-scratch/astier"); F9 = B / "mpa-fix9-20261124/jobs"; F10 = B / "mpa-fix10-20261125"
N = B / "mpa-fix11-20261126"; DST = N / "jobs"; DST.mkdir(parents=True, exist_ok=True)
LTER = " ".join(f"--omit-station 'LTER|{s}'" for s in ("ABUR", "GOLB", "IVEE", "MOHK", "AQUE", "NAPL"))


def lines(path):
    return [l.split("\t", 1) for l in Path(path).read_text().splitlines() if l.strip()]


out = {}
# R15
for kind in ("ppc", "permute", "placebo", "null_source", "null_refit"):
    rows = []
    for n, a in lines(F10 / "jobs" / f"fix_fh_{kind}.tsv"):
        if "--taxa pur" not in a and "--taxon pur" not in a:
            continue
        if kind == "null_refit":
            old = f"{F10}/out/fix_fh_null_source/fh_null_source_"
            assert a.count(old) == 1, a
            a = a.replace(old, f"{N}/out/fix_fv_null_source/fv_null_source_")
        rows.append(("fv_" + n[3:], a))
    out[f"fix_fv_{kind}"] = rows
# R16
r = [(n, a) for n, a in lines(F9 / "fix_fd_ppc.tsv") if n == "fd_ppc_kelp_pw.json"]
assert len(r) == 1 and r[0][1].count("--depth 12") == 1
out["fix_fg_ppc"] = [("fg_ppc_kelp_pw.json", r[0][1].replace("--depth 12", "--depth 13"))]
# R17, R18, R19
real = dict(lines(F9 / "fix_fm_real.tsv"))
perm = []
for c in ("rw", "pw"):
    a = real[f"fm_mm_lob_{c}_s1.json"]
    assert a.count(" --save-draws") == 1
    a = a.replace(" --save-draws", "")
    perm += [(f"fp_perm_lob_{c}_p{k}.json", a + f" --permute-seed {k}") for k in range(1, 21)]
out["fix_fp_perm"] = perm
out["fix_fs_real"] = [("fs_" + n[3:], real[n] + " --mass-scale 2")
                      for n in ("fm_mm_lob_rw_s1.json", "fm_mm_lob_rw_s2.json", "fm_mm_lob_pw_s1.json", "fm_v_ppc_lob.json")]
out["fix_fl_real"] = [(f"fl_time_pur_{c}_omit{i}.json", real[f"fm_v_time_pur_{c}.json"] + f" --omit-mpa '{m}'")
                      for c in ("rw", "pw") for i, m in enumerate(("Harris Point SMR", "Santa Barbara Island SMR", "Scorpion SMR"))]
# R20
sim = []
for n, a in lines(F9 / "fix_fm_sim.tsv"):
    if "--taxa kelp" not in a:
        continue
    old = "--cpus 2 --chains 2 --warmup 1500 --samples 1500"
    assert a.count(old) == 1, a
    sim.append(("fz_" + n[3:], a.replace(old, "--cpus 4 --chains 4 --warmup 3000 --samples 3000") + " " + LTER))
out["fix_fz_sim"] = sim
names = [n for v in out.values() for n, _ in v]
assert len(names) == len(set(names)), "duplicate names"
for k, v in out.items():
    assert v, k
    (DST / f"{k}.tsv").write_text("".join(f"{n}\t{a}\n" for n, a in v)); print(k, len(v))
