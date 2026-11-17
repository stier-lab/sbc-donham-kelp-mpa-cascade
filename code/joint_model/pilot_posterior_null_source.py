"""Pilot a conditional known-zero count source on the retained survey layout.

Fit one observed-data chain, keep its nuisance and site histories, set the
protection contribution to zero, then draw counts. This tests source realism
before any costly known-zero refits. The one-chain fit is not inferential.
"""

import argparse
import hashlib
import json
from pathlib import Path

import jax
import numpy as np
from numpyro.infer import Predictive
from scipy.special import expit
from scipy.stats import nbinom

from data_multi import build_multi, CONFIG
from model_multi import model
from run_multi import fit


def summaries(y, p, keep, programs):
    out = {}
    for pi, program in enumerate(programs):
        z = y[(p == pi) & keep]
        assert len(z)
        out[program] = dict(n=int(len(z)), zero_share=float(np.mean(z == 0)),
                            q99_count=float(np.quantile(z, .99)))
    return out


ap = argparse.ArgumentParser()
ap.add_argument("--taxon", required=True, choices=("lob", "shp", "kelp"))
ap.add_argument("--family", default="hurdle", choices=("hurdle", "hurdle_varyphi"))
ap.add_argument("--curve", default="piecewise", choices=("piecewise", "rw"))
ap.add_argument("--uses", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--name", default=None)
ap.add_argument("--seed", type=int, default=77)
ap.add_argument("--warmup", type=int, default=100)
ap.add_argument("--samples", type=int, default=100)
ap.add_argument("--draws", type=int, default=8)
a = ap.parse_args()

data, edges = build_multi(a.uses, (a.taxon,), edges=[])
assert not edges
config = {a.taxon: CONFIG[a.taxon]}
ys = {a.taxon: data[a.taxon]["y"]}
mc, seconds, data2, kw = fit(data, edges, ys, config, curve=a.curve,
                            paths=False, count_obs=a.family,
                            pretrend=(a.taxon != "kelp"), warmup=a.warmup,
                            samples=a.samples, chains=1, seed=a.seed,
                            depth=11, thin=1)
posterior = mc.get_samples()
draws = min(a.draws, len(next(iter(posterior.values()))))
index = np.linspace(0, len(next(iter(posterior.values()))) - 1, draws).astype(int)
thin = {k: v[index] for k, v in posterior.items()}
sites = [f"{a.taxon}:count_mean"]
if a.family == "hurdle_varyphi":
    sites.append(f"{a.taxon}:count_phi")
base_kw = {**kw, "expose": True}
actual = Predictive(model, posterior_samples=thin, return_sites=sites)(
    jax.random.PRNGKey(a.seed + 1), data2, edges, config, **base_kw)
null = Predictive(model, posterior_samples=thin, return_sites=sites)(
    jax.random.PRNGKey(a.seed + 2), data2, edges, config,
    **{**base_kw, "counterfactual_zero": True})
D = data2[a.taxon]
cell = np.asarray(D["unit_cell"], dtype=int)
p = np.asarray(D["unit_prog"], dtype=int)
unaffected = np.asarray(D["grid_after"])[np.asarray(D["t"])[cell],
                                           np.asarray(D["s"])[cell]] == 0
mu_actual = np.asarray(actual[f"{a.taxon}:count_mean"])[:, cell]
mu_null = np.asarray(null[f"{a.taxon}:count_mean"])[:, cell]
max_unchanged = float(np.max(np.abs(mu_actual[:, unaffected] - mu_null[:, unaffected])))
assert max_unchanged < 1e-5, max_unchanged
rng = np.random.default_rng(a.seed + 3)
replicas = []
counts = []
for i in range(draws):
    mu = mu_null[i]
    if a.family == "hurdle_varyphi":
        phi = np.asarray(null[f"{a.taxon}:count_phi"])[i, cell]
    else:
        phi = 1 / np.clip(np.asarray(thin[f"{a.taxon}:inv_sqrt_phi"])[i, p], 1e-4, None) ** 2
    intercept = np.asarray(thin[f"{a.taxon}:count_zero_intercept"])[i]
    slope = float(np.asarray(thin[f"{a.taxon}:count_zero_slope"])[i])
    p_zero = expit(intercept[p] - slope * np.log1p(mu))
    prob = phi / (phi + mu)
    nb_zero = nbinom.pmf(0, phi, prob)
    q = np.minimum(nb_zero + (1 - nb_zero) * rng.random(len(mu)), np.nextafter(1.0, 0.0))
    y = np.where(rng.random(len(mu)) < p_zero, 0,
                 np.maximum(1, nbinom.ppf(q, phi, prob))).astype(int)
    counts.append(y)
    replicas.append(dict(all=summaries(y, p, np.ones(len(y), bool), D["programs"]),
                         unaffected=summaries(y, p, unaffected, D["programs"])))

result = dict(ok=True, taxon=a.taxon, family=a.family, curve=a.curve, source_units=len(p),
              n_draws=draws, one_chain_seconds=seconds,
              unaffected_mean_max_difference=max_unchanged,
              observed_all=summaries(np.asarray(D["y"]), p, np.ones(len(p), bool), D["programs"]),
              observed_unaffected=summaries(np.asarray(D["y"]), p, unaffected, D["programs"]),
              null_replicas=replicas)
out = Path(a.out) / f"{a.name or f'pilot_null_{a.taxon}_{a.family}_{a.curve}'}.json"
out.parent.mkdir(parents=True, exist_ok=True)
counts_file = out.with_suffix(".npz")
np.savez_compressed(counts_file, counts=np.stack(counts).astype(np.int32),
                    unit_id=np.asarray(D["unit_id"], dtype=str),
                    source_seed=np.array([a.seed]), source_family=np.array([a.family]),
                    source_curve=np.array([a.curve]))
result["null_source_file"] = counts_file.name
result["null_source_sha256"] = hashlib.sha256(counts_file.read_bytes()).hexdigest()
out.write_text(json.dumps(result, indent=2) + "\n")
print(out)
for program in D["programs"]:
    observed = result["observed_unaffected"][program]
    zero = [r["unaffected"][program]["zero_share"] for r in replicas]
    high = [r["unaffected"][program]["q99_count"] for r in replicas]
    print(program, "n", observed["n"], "zero", round(observed["zero_share"], 3),
          "null", round(min(zero), 3), round(max(zero), 3),
          "q99", round(observed["q99_count"], 1), "null", round(min(high), 1), round(max(high), 1))
