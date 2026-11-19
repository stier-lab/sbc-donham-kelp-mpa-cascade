"""Job lists for fix F1 (count family hurdle_cell), 2026-11-17. See docs/FIXES_PLAN_20261117.md.

Every list mirrors a 16-17 Nov batch line for line; only the count family, result names and (for refits) the source
path change. Run from code/joint_model: python3 hpc/make_fix_jobs_20261117.py
"""
import sys
from pathlib import Path

SNAP = "/home/hpc-scratch/astier/mpa-fix-20261117"          # F1 snapshot
SNAP_HH = "/home/hpc-scratch/astier/mpa-fix-hh-20261117"    # F2 snapshot (separate, so F1 tasks keep their code)
J = Path("jobs")
KELP = ("--omit-station 'LTER|ABUR' --omit-station 'LTER|GOLB' --omit-station 'LTER|IVEE' "
        "--omit-station 'LTER|MOHK' --omit-station 'LTER|AQUE' --omit-station 'LTER|NAPL'")
SAMPLER = "--seed 1 --cpus 4 --chains 4 --warmup 3000 --samples 6000 --thin 2"
DEPTH = {"lob": 11, "shp": 11, "kelp": 12}
CURVES = {"rw": "rw", "pw": "piecewise"}


def base(t, curve):
    pre = "" if t == "kelp" else " --pretrend"
    omit = f" {KELP}" if t == "kelp" else ""
    return f"fit --taxa {t} --no-paths --count-obs hurdle_cell{pre} --curve {curve}{omit}"


def write(name, rows):
    (J / f"{name}.tsv").write_text("".join(f"{a}\t{b}\n" for a, b in rows))
    print(name, len(rows))


def swap(src, prefix):
    rows = []
    for line in (J / f"{src}.tsv").read_text().splitlines():
        n, a = line.split("\t", 1)
        assert " --count-obs hurdle " in a + " ", (src, a)
        a = (a + " ").replace(" --count-obs hurdle ", " --count-obs hurdle_cell ").rstrip()
        if " --taxa kelp " in a:
            a = a.replace(" --depth 11", " --depth 12")
        rows.append((prefix + n, a))
    return rows


TAXA = ("lob", "shp", "kelp")
write("fix_hc_ppc", [(f"hc_ppc_{t}_{c}.json", f"{base(t, cv)} --count-ppc 100 {SAMPLER} --depth {DEPTH[t]}")
                     for t in TAXA for c, cv in CURVES.items()])
write("fix_hc_holdout", [(f"hc_hold_{t}_{c}_h{h}.json",
                          f"{base(t, cv)} --count-holdout {h} --count-holdout-draws 50 {SAMPLER} --depth {DEPTH[t]}")
                         for t in TAXA for c, cv in CURVES.items() for h in (101, 102, 103, 104)])
for src, dst in (("single_species_label_permutation", "fix_hc_permute"), ("single_species_space_placebo", "fix_hc_placebo")):
    rows = swap(src, "hc_")
    assert all("LTER|NAPL" in a for _, a in rows if "--taxa kelp" in a), src
    write(dst, rows)

# Known-zero and known-effect sources: pilot_posterior_null_source.py lines (no "fit"); family flag swapped.
# Kelp uses the D4 plants-only lists (kelp_plants_*), not the pooled-roster kelp lines of the single_species lists.
def lines(src, keep=lambda a: True):
    return [l.split("\t", 1) for l in (J / f"{src}.tsv").read_text().splitlines() if keep(l.split("\t", 1)[1])]


not_kelp = lambda a: "--taxon kelp" not in a and "--taxa kelp" not in a
for srcs, dst in (([("single_species_posterior_null_full", not_kelp), ("kelp_plants_null_source", lambda a: True)],
                   "fix_hc_null_source"),
                  ([("lobster_known_effect_source", lambda a: True)], "fix_hc_known_source")):
    rows = []
    for src, keep in srcs:
        for n, a in lines(src, keep):
            assert "--family hurdle " in a
            rows.append(("hc_" + n, a.replace("--family hurdle ", "--family hurdle_cell ")))
    write(dst, rows)

# Refits: point at the new sources in this snapshot.
for parts, dst in (
        ([("single_species_null_refit_full", "/home/hpc-scratch/astier/mpa-posterior-null-source-20261116/out/full/", not_kelp),
          ("kelp_plants_null_refit", "/home/hpc-scratch/astier/mpa-kelp-plants-completion-20261116/out/source/", lambda a: True)],
         "fix_hc_null_refit"),
        ([("lobster_known_effect_refit", "/home/hpc-scratch/astier/mpa-known-effect-20261116/out/source/", lambda a: True)],
         "fix_hc_known_refit")):
    rows = []
    for src, old_dir, keep in parts:
        for n, a in swap(src, "hc_"):
            if not keep(a):
                continue
            assert old_dir in a, (src, a)
            if "--taxa kelp" in a:
                assert "LTER|NAPL" in a
            rows.append((n, a.replace(old_dir, f"{SNAP}/out/{dst.replace('refit', 'source')}/hc_")))
    write(dst, rows)

# ---- F2: urchins, count family hurdle_cell_heap (declared in docs/FIXES_PLAN_20261117.md before any fit) ----
U = ("pur", "red")


def ubase(t, curve, extra=""):
    return f"fit --taxa {t} --no-paths --count-obs hurdle_cell_heap --pretrend --curve {curve}{extra}"


UD = 12
KL = " --omit-station 'PISCO|*'"
write("fix_hh_main",
      [(f"hh_ppc_{t}_{c}.json", f"{ubase(t, cv)} --count-ppc 100 {SAMPLER} --depth {UD}") for t in U for c, cv in CURVES.items()]
      + [(f"hh_kl_ppc_{t}_{c}.json", f"{ubase(t, cv, KL)} --count-ppc 100 {SAMPLER} --depth {UD}")
         for t in U for c, cv in CURVES.items()]
      + [(f"hh_hold_{t}_{c}_h{h}.json", f"{ubase(t, cv)} --count-holdout {h} --count-holdout-draws 50 {SAMPLER} --depth {UD}")
         for t in U for c, cv in CURVES.items() for h in (101, 102, 103, 104)])


def from_lob(src, prefix, taxon):
    rows = []
    for n, a in lines(src, lambda a: "--taxa lob" in a or "--taxon lob" in a):
        a = a.replace("--taxa lob", f"--taxa {taxon}").replace("--taxon lob", f"--taxon {taxon}")
        a = a.replace("--count-obs hurdle ", "--count-obs hurdle_cell_heap ").replace("--family hurdle ", "--family hurdle_cell_heap ")
        a = a.replace("--depth 11", f"--depth {UD}").replace("_lob_", f"_{taxon}_")
        rows.append((prefix + n.replace("_lob_", f"_{taxon}_"), a))
    return rows


write("fix_hh_permute", [r for t in U for r in from_lob("single_species_label_permutation", "hh_", t)])
write("fix_hh_placebo", [r for t in U for r in from_lob("single_species_space_placebo", "hh_", t)])
write("fix_hh_null_source", [r for t in U for r in from_lob("single_species_posterior_null_full", "hh_", t)])
old_dir = "/home/hpc-scratch/astier/mpa-posterior-null-source-20261116/out/full/"
write("fix_hh_null_refit", [(n, a.replace(old_dir, f"{SNAP_HH}/out/fix_hh_null_source/hh_"))
                            for t in U for n, a in from_lob("single_species_null_refit_full", "hh_", t)])
for f in ("fix_hh_main", "fix_hh_permute", "fix_hh_placebo", "fix_hh_null_source", "fix_hh_null_refit"):
    for line in (J / f"{f}.tsv").read_text().splitlines():
        assert "hurdle_cell_heap" in line and " lob" not in line and "_lob_" not in line, (f, line)

# ---- F3: size model by source (mass_obs lognormal_ind). Mirrors the 12 Nov mass-validation lists (M1-M9) line for
# line; real-data fits use each taxon's fixed count family (F1/F2) and the kelp D4 roster; simulations keep the
# negative-binomial density of 12 Nov so that only the mass layer changes in M3/M4. ----
FAM = {"lob": "hurdle_cell", "shp": "hurdle_cell", "kelp": "hurdle_cell", "pur": "hurdle_cell_heap", "red": "hurdle_cell_heap"}


def taxon_of(a):
    return a.split("--taxa ")[1].split()[0]


def ln_real(a):
    t = taxon_of(a)
    a = a + f" --mass-obs lognormal_ind --count-obs {FAM[t]}"
    if t == "kelp":
        a += " " + KELP
    return a


rows = []
mf = [(n, a) for n, a in lines("m_mass_fit") if not any(x in n for x in ("_link", "_wide"))]
rows += [("ln_" + n, ln_real(a)) for n, a in mf]
rows += [("ln_" + n, ln_real(a)) for n, a in lines("v_chk") if not n.startswith("v_time_kelp")]
rows += [("ln_" + n, ln_real(a)) for n, a in lines("v_chk2")]
rows += [("ln_" + n, ln_real(a)) for n, a in lines("v_big")]
write("fix_ln_real", rows)
write("fix_ln_sim", [("ln_" + n, a + " --mass-obs lognormal_ind") for n, a in lines("v_sim")])
for f in ("fix_ln_real", "fix_ln_sim"):
    for line in (J / f"{f}.tsv").read_text().splitlines():
        assert "--mass-obs lognormal_ind" in line and "--mass" in line, (f, line)
        if "--taxa kelp" in line and f == "fix_ln_real":
            assert "LTER|NAPL" in line, line

# ---- F4: canopy two-part model (--canopy-two-part). Mirrors the canopy lists C2-C9 (jobs/make_canopy.py): main
# spring fits (both curves, second seed) with the absence/positive predictive check, time placebos, 40 shuffles per
# curve, 20 + 20 simulations, leave one MPA out. Sensitivity variants (C8) are not rerun until the gates are read. ----
def c_lines(src):
    return [l.split("\t", 1) for l in (J / f"{src}.tsv").read_text().splitlines() if l.strip()]


TP = " --canopy-two-part"
crows = []
for n, a in c_lines("c_fit"):
    stem = n[:-5]
    if stem in ("can_spring_rw", "can_spring_pw", "can_spring_rw_s2"):
        crows.append(("tp_" + n, a + TP + " --canopy-ppc 50"))
    elif stem.startswith("can_time_"):
        crows.append(("tp_" + n, a + TP))
crows += [("tp_" + n, a + TP) for src in ("c_perm", "c_loo") for n, a in c_lines(src)]
write("fix_tp_real", crows)
write("fix_tp_sim", [("tp_" + n, a + TP) for n, a in c_lines("c_sim")])

# ---- Second attempts (plan section "Second attempts"): kelp hurdle_occ, canopy identified two-part ----
SNAP2 = "/home/hpc-scratch/astier/mpa-fix2-20261117"
for src, dst in (("fix_hc_ppc", "fix_ho_ppc"), ("fix_hc_permute", "fix_ho_permute"), ("fix_hc_placebo", "fix_ho_placebo"),
                 ("fix_hc_null_source", "fix_ho_null_source"), ("fix_hc_null_refit", "fix_ho_null_refit")):
    rows = []
    for n, a in lines(src, lambda a: "--taxa kelp" in a or "--taxon kelp" in a):
        a = a.replace("hurdle_cell", "hurdle_occ").replace(f"{SNAP}/out/fix_hc_null_source/hc_", f"{SNAP2}/out/fix_ho_null_source/ho_")
        assert "LTER|NAPL" in a and "hurdle_occ" in a and SNAP + "/" not in a, a
        rows.append(("ho_" + n[3:], a))
    write(dst, rows)
for src, dst in (("fix_tp_real", "fix_tp2_real"), ("fix_tp_sim", "fix_tp2_sim")):
    write(dst, [("tp2_" + n[3:], a.replace("--canopy-two-part", "--canopy-two-part --canopy-identified")) for n, a in c_lines(src)])

# ---- Lobster attempt 2: hurdle_cell_varyphi (plan section "Overnight work") ----
SNAP3 = "/home/hpc-scratch/astier/mpa-fix3-20261117"
for src in ("ppc", "permute", "placebo", "null_source", "null_refit", "known_source", "known_refit"):
    rows = []
    for n, a in lines(f"fix_hc_{src}", lambda a: "--taxa lob" in a or "--taxon lob" in a):
        a = a.replace("hurdle_cell", "hurdle_cell_varyphi")
        for k in ("null", "known"):
            a = a.replace(f"{SNAP}/out/fix_hc_{k}_source/hc_", f"{SNAP3}/out/fix_hv_{k}_source/hv_")
        assert SNAP + "/" not in a and "hurdle_cell_varyphi" in a, a
        rows.append(("hv_" + n[3:], a))
    write(f"fix_hv_{src}", rows)

# ---- Urchin attempt 2: hurdle_occ_heap (plan entry 18 Nov 21:10) ----
SNAP4 = "/home/hpc-scratch/astier/mpa-fix4-20261118"
rows = [(n.replace("hh_", "oh_", 1), a.replace("hurdle_cell_heap", "hurdle_occ_heap")) for n, a in lines("fix_hh_main")
        if n.startswith(("hh_ppc_", "hh_kl_ppc_"))]
assert len(rows) == 8 and all("hurdle_occ_heap" in a for _, a in rows)
write("fix_oh_ppc", rows)
for src in ("permute", "placebo", "null_source", "null_refit"):
    rows = []
    for n, a in lines(f"fix_hh_{src}"):
        a = a.replace("hurdle_cell_heap", "hurdle_occ_heap").replace(f"{SNAP_HH}/out/fix_hh_null_source/hh_", f"{SNAP4}/out/fix_oh_null_source/oh_")
        assert SNAP_HH + "/" not in a, a
        if src == "null_source":
            a = a + " --cpus 4"
        rows.append(("oh_" + n[3:], a))
    write(f"fix_oh_{src}", rows)
