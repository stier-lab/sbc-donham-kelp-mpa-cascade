"""Write proposed kelp hurdle tasks; do not submit until source realism is repaired.

The 2026-11-15 source check fails program-level zero and upper-tail matching.
See outputs/joint_model_20261109/REPORT_hurdle_null_source.md.
"""
from pathlib import Path

here = Path(__file__).resolve().parent
common = ("simulate --taxa kelp --no-paths --scenario nopaths --sim-strict-null "
          "--sim-pretrend 0.5 0.3 --sim-count-obs hurdle --count-obs hurdle")


def make(short=False):
    lines = []
    seeds = (101,) if short else range(101, 121)
    for curve, suffix in (("rw", "rw"), ("piecewise", "pw")):
        for seed in seeds:
            for variant in ("flat", "pretrend"):
                name = f"ss_hurdle_null_{suffix}_s{seed}_{variant}{'_smoke' if short else ''}.json"
                sampler = "--cpus 1 --chains 1 --warmup 100 --samples 100 --thin 1" if short else \
                          "--cpus 4 --chains 4 --warmup 3000 --samples 6000 --thin 2"
                args = f"{common} --curve {curve} --seed {seed} {sampler} --depth 11"
                if variant == "pretrend":
                    args += " --pretrend"
                lines.append(f"{name}\t{args}")
    path = here / ("single_species_hurdle_null_smoke.tsv" if short else "single_species_hurdle_null.tsv")
    path.write_text("\n".join(lines) + "\n")
    print(path, len(lines))


make(True)
make(False)
