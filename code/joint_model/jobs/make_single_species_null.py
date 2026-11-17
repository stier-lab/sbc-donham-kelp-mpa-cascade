"""Write the fixed lobster, sheephead and diver-kelp known-zero task lists."""
from pathlib import Path

here = Path(__file__).resolve().parent
smoke = []
full = []
for tag in ("lob", "shp", "kelp"):
    smoke.append(f"ssnull_{tag}_smoke.json\tsimulate --taxa {tag} --no-paths --sim-strict-null --scenario nopaths --curve rw --sim-pretrend 0.5 0.3 --pretrend --seed 101 --cpus 1 --chains 1 --warmup 25 --samples 30 --depth 11")
    for curve in ("rw", "piecewise"):
        for seed in range(101, 121):
            for label, extra in (("flat", ""), ("pretrend", " --pretrend")):
                name = f"ssnull_{tag}_{curve}_s{seed}_{label}.json"
                args = (f"simulate --taxa {tag} --no-paths --sim-strict-null --scenario nopaths "
                        f"--curve {curve} --sim-pretrend 0.5 0.3{extra} --seed {seed} "
                        "--cpus 4 --chains 4 --warmup 1500 --samples 1500 --depth 11")
                full.append(f"{name}\t{args}")
(here / "single_species_null_smoke.tsv").write_text("\n".join(smoke) + "\n")
(here / "single_species_null_full.tsv").write_text("\n".join(full) + "\n")
print(f"Wrote {len(smoke)} smokes and {len(full)} full paired tasks")
