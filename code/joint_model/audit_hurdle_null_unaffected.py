"""Check the trial kelp null source on reference and pre-designation units.

This is a source-only audit; it does not fit a model or validate an effect.
"""

import json
import os
from pathlib import Path

import numpy as np

from data_multi import build_multi
from run_multi import simulate


ROOT = Path(__file__).resolve().parents[2]
USES = Path(os.environ.get("MPA_JOINT_USES", ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"))
OUT = ROOT / "outputs/joint_model_20261109/validation/hurdle_null_unaffected.json"


def summarize(y, program, mask, names):
    return {name: dict(n=int(np.sum(mask & (program == pi))),
                       zero_share=float(np.mean(y[mask & (program == pi)] == 0)),
                       q99_count=float(np.quantile(y[mask & (program == pi)], .99)))
            for pi, name in enumerate(names)}


data, edges = build_multi(str(USES), ("kelp",), edges=[])
D = data["kelp"]
unit_program = np.asarray(D["unit_prog"])
cell = np.asarray(D["unit_cell"])
protected_after = np.asarray(D["grid_after"])[np.asarray(D["t"])[cell], np.asarray(D["s"])[cell]] > 0
reference_or_before = ~protected_after
observed = np.asarray(D["y"])
result = dict(programs=list(D["programs"]), n_units=len(observed),
              observed_all=summarize(observed, unit_program, np.ones(len(observed), bool), D["programs"]),
              observed_unaffected=summarize(observed, unit_program, reference_or_before, D["programs"]),
              simulated_seeds=[101, 102, 103, 104])
for seed in (101, 102, 103, 104):
    y, truth = simulate(data, edges, "nopaths", seed, strict_null=True,
                        pretrend=(.5, .3), sim_count_obs="hurdle")
    result[seed] = dict(all=summarize(y["kelp"], unit_program, np.ones(len(observed), bool), D["programs"]),
                        unaffected=summarize(y["kelp"], unit_program, reference_or_before, D["programs"]))
    assert truth["kelp"]["E10_total"] == 0
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, indent=2) + "\n")
print(OUT)
for program in D["programs"]:
    o = result["observed_unaffected"][program]
    z = [result[s]["unaffected"][program]["zero_share"] for s in (101, 102, 103, 104)]
    q = [result[s]["unaffected"][program]["q99_count"] for s in (101, 102, 103, 104)]
    print(program, "n", o["n"], "zero", round(o["zero_share"], 3),
          "sim", round(min(z), 3), round(max(z), 3),
          "q99", round(o["q99_count"], 1), "sim", round(min(q), 1), round(max(q), 1))
