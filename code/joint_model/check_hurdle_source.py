"""Inspect fixed-nuisance kelp hurdle source simulations before null fitting."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_multi import build_multi
from run_multi import simulate

uses = sys.argv[1]
data, edges = build_multi(uses, ["kelp"], [], lag=1, regions="three")
for seed in (101, 102, 110, 120):
    y, truth = simulate(data, edges, "nopaths", seed, pretrend=(.5, .3),
                        strict_null=True, sim_count_obs="hurdle")
    assert len(y["kelp"]) == 13940 and truth["kelp"]["E10_total"] == 0
    print(seed, truth["kelp"]["zero_fraction"], truth["kelp"]["sim_count_by_program"])
