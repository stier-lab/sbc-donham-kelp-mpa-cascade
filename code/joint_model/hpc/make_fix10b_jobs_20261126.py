"""Job lists for R14b (plan 26 Nov 05:55): urchin station-year totals with the plain hurdle (no varying dispersion).
Run on GRIT after make_fix10_jobs_20261125.py: python3 make_fix10b_jobs_20261126.py
Copies mpa-fix10-20261125/jobs/fix_fh_*.tsv and changes only the count family:
  --count-obs hurdle_varyphi -> --count-obs hurdle;  --family hurdle_varyphi -> --family hurdle.
Names fh_* -> fb_*; null refits read the fb known-zero sources. Writes jobs/fix_fb_*.tsv in the same snapshot."""
from pathlib import Path
N = Path("/home/hpc-scratch/astier/mpa-fix10-20261125"); J = N / "jobs"
total, names = 0, []
for kind in ("ppc", "permute", "placebo", "null_source", "null_refit"):
    rows = []
    for l in (J / f"fix_fh_{kind}.tsv").read_text().splitlines():
        if not l.strip():
            continue
        n, a = l.split("\t", 1)
        assert n.startswith("fh_") and a.count("hurdle_varyphi") == 1, l
        a = a.replace("--count-obs hurdle_varyphi", "--count-obs hurdle").replace("--family hurdle_varyphi", "--family hurdle")
        assert "varyphi" not in a, a
        if kind == "null_refit":
            old = f"{N}/out/fix_fh_null_source/fh_null_source_"
            assert a.count(old) == 1, a
            a = a.replace(old, f"{N}/out/fix_fb_null_source/fb_null_source_")
        rows.append(("fb_" + n[3:], a))
    (J / f"fix_fb_{kind}.tsv").write_text("".join(f"{n}\t{a}\n" for n, a in rows))
    names += [n for n, _ in rows]; total += len(rows); print(kind, len(rows))
assert len(names) == len(set(names))
print("total", total)
