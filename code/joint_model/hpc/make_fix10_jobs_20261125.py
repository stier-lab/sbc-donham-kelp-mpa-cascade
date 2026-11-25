"""Job lists for R14 (plan 25 Nov 12:45): urchin station-year totals with count family hurdle_varyphi.
Run on GRIT: python3 make_fix10_jobs_20261125.py
Copies the F5 urchin D lists (mpa-fix9-20261124/jobs/fix_fd_*.tsv, taxa pur and red only) and changes nothing
but the count family:  --count-obs nb -> --count-obs hurdle_varyphi;  --family nb -> --family hurdle_varyphi.
Station-year aggregation (--station-year) and the cluster trend (--cluster-drift) are kept as in F5.
Names fd_* -> fh_*; null refits read the fix10 known-zero sources.
Writes mpa-fix10-20261125/jobs/fix_fh_*.tsv."""
from pathlib import Path
B = Path("/home/hpc-scratch/astier"); SRC = B / "mpa-fix9-20261124"; N = B / "mpa-fix10-20261125"
DST = N / "jobs"; DST.mkdir(parents=True, exist_ok=True)
URCH = ("pur", "red")


def lines(path):
    return [l.split("\t", 1) for l in Path(path).read_text().splitlines() if l.strip()]


def taxon(a):
    for key in ("--taxa ", "--taxon "):
        if key in a:
            return a.split(key)[1].split()[0]
    raise ValueError(a)


def r14(a):
    assert "--station-year" in a and "--cluster-drift" in a, a
    n = a.count("--count-obs nb") + a.count("--family nb")
    assert n == 1, a
    a = a.replace("--count-obs nb", "--count-obs hurdle_varyphi").replace("--family nb", "--family hurdle_varyphi")
    assert "--count-obs nb" not in a and "--family nb" not in a, a
    return a


total = 0
names = []
for kind in ("ppc", "permute", "placebo", "null_source", "null_refit"):
    rows = []
    for n, a in lines(SRC / "jobs" / f"fix_fd_{kind}.tsv"):
        if taxon(a) not in URCH:
            continue
        assert n.startswith("fd_"), n
        nn = "fh_" + n[3:]
        if kind == "null_refit":
            old = f"{SRC}/out/fix_fd_null_source/fd_null_source_"
            assert a.count(old) == 1, a
            a = a.replace(old, f"{N}/out/fix_fh_null_source/fh_null_source_")
        rows.append((nn, r14(a)))
    (DST / f"fix_fh_{kind}.tsv").write_text("".join(f"{n}\t{a}\n" for n, a in rows))
    names += [n for n, _ in rows]
    total += len(rows)
    print(kind, len(rows))
assert len(names) == len(set(names)), "duplicate names"
print("total", total)
