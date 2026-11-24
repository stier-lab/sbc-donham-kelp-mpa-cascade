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
from model_multi import model, basis_row
from run_multi import fit


def retained_signal(mu, thin, D, taxon, pretrend):
    """Protection-like signal left in a latent density field, by least squares, draw by draw.

    mu: draws x cells of the latent count mean. Visit, depth-zone, month and area terms are removed to
    recover the station-year state exactly; that state is then regressed on station effects,
    region-year effects, the model's own age basis at protected stations after designation and, when
    the model has a pretrend, one pre-existing slope per before-after reserve. Returned is the fitted
    curve at age ten for each draw. With the protection terms set to zero the state holds only the
    station baseline, the region-year effect, the retained station deviations and the pretrend, so a
    non-zero value is signal the known-zero source kept. No shrinkage is applied, so this shows the
    sign and rough size of what a refit can find, not the refit's estimate.
    """
    g = lambda k: np.asarray(thin[f"{taxon}:{k}"])
    t, s = np.asarray(D["t"], dtype=int), np.asarray(D["s"], dtype=int)
    nu = g("sigma_visit")[:, np.asarray(D["visit_prog"], dtype=int)] * g("z_visit")
    zeta = np.concatenate([np.zeros((len(mu), 1)), g("zone")], axis=1)
    mon = g("month_raw") - g("month_raw").mean(1, keepdims=True)
    state = (np.log(mu) - np.asarray(D["log_area"])[None, :] - nu[:, np.asarray(D["v"], dtype=int)]
             - zeta[:, np.asarray(D["zone"], dtype=int)] - mon[:, np.asarray(D["month"], dtype=int)])
    key = t * (s.max() + 1) + s
    order = np.argsort(key, kind="stable")
    uniq, first, n_cells = np.unique(key[order], return_index=True, return_counts=True)
    spread = max(float(np.ptp(state[:, order[a:a + n]], axis=1).max()) for a, n in zip(first, n_cells))
    assert spread < 1e-3, spread
    rows = order[first]
    tt, ss, y = t[rows], s[rows], state[:, rows]
    S, T = int(s.max()) + 1, int(t.max()) + 1
    region = np.asarray(D["st_region"], dtype=int)[ss]
    mpa = np.asarray(D["st_mpa"], dtype=int)[ss]
    after = np.asarray(D["grid_after"])[tt, ss]
    B = np.asarray(D["grid_B"])[tt, ss] * after[:, None]
    J = B.shape[1]
    n = len(rows)
    fe = [np.eye(S)[ss], np.eye((region.max() + 1) * T)[region * T + tt]]
    if pretrend:
        rel = np.asarray(D["grid_rel"])[tt, ss]
        ba = np.flatnonzero(np.asarray(D["mpa_ba"]) == 1)
        fe.append(np.stack([rel * (mpa == m) for m in ba], axis=1))
    fe = np.concatenate(fe, axis=1)
    fe = fe[:, np.abs(fe).sum(0) > 0]
    X = np.concatenate([fe, B], axis=1)
    estimable = int(np.linalg.matrix_rank(X) - np.linalg.matrix_rank(fe))
    w = np.sqrt(np.bincount(np.searchsorted(uniq, key), weights=np.asarray(D["n_units"], dtype=float), minlength=n))
    row10 = np.asarray(basis_row(10.0))
    plain = np.linalg.lstsq(X, y.T, rcond=None)[0][-J:].T @ row10
    weighted = np.linalg.lstsq(X * w[:, None], (y * w[None, :]).T, rcond=None)[0][-J:].T @ row10
    return dict(station_years=int(n), protected_after_station_years=int((after > 0).sum()),
                curve_terms=int(J), curve_terms_estimable=estimable, state_spread_within_station_year=spread,
                age10=[round(float(x), 5) for x in plain], age10_unit_weighted=[round(float(x), 5) for x in weighted])


def summaries(y, p, keep, programs):
    out = {}
    for pi, program in enumerate(programs):
        z = y[(p == pi) & keep]
        assert len(z)
        out[program] = dict(n=int(len(z)), zero_share=float(np.mean(z == 0)),
                            q99_count=float(np.quantile(z, .99)))
    return out


ap = argparse.ArgumentParser()
ap.add_argument("--taxon", required=True, choices=("lob", "shp", "kelp", "pur", "red"))
ap.add_argument("--family", default="hurdle", choices=("hurdle", "hurdle_varyphi", "hurdle_cell", "hurdle_cell_heap", "hurdle_occ", "hurdle_cell_varyphi", "hurdle_occ_heap", "nb"))
ap.add_argument("--station-year", action="store_true", help="plan 24 Nov R10")
ap.add_argument("--cluster-drift", action="store_true", help="plan 24 Nov R11-R12")
ap.add_argument("--curve", default="piecewise", choices=("piecewise", "rw"))
ap.add_argument("--uses", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--name", default=None)
ap.add_argument("--seed", type=int, default=77)
ap.add_argument("--warmup", type=int, default=100)
ap.add_argument("--samples", type=int, default=100)
ap.add_argument("--draws", type=int, default=8)
ap.add_argument("--depth", type=int, default=11)
ap.add_argument("--cpus", type=int, default=1, help="read by run.py at import (host device count, chain method); the fit here is still one chain")
ap.add_argument("--omit-station", action="append", default=[],
                help='leave out a station ("Source|site"), as in run_multi.py')
ap.add_argument("--retained-signal", action="store_true",
                help="also measure protection-like signal left in the zeroed latent field (see retained_signal)")
ap.add_argument("--keep-protection", action="store_true",
                help="known-effect source: draw counts from the fitted state with its protection terms left in. "
                     "Each draw's E10_total is then the known truth for a refit of that draw")
a = ap.parse_args()

data, edges = build_multi(a.uses, (a.taxon,), edges=[], omit_stations=a.omit_station, station_year=a.station_year)
stations_removed = int(data[a.taxon]["stations_removed"])
assert not edges
config = {a.taxon: CONFIG[a.taxon]}
ys = {a.taxon: data[a.taxon]["y"]}
mc, seconds, data2, kw = fit(data, edges, ys, config, curve=a.curve,
                            paths=False, count_obs=a.family,
                            pretrend=(a.taxon != "kelp"), warmup=a.warmup,
                            samples=a.samples, chains=1, seed=a.seed,
                            depth=a.depth, thin=1, cluster_drift=a.cluster_drift)
posterior = mc.get_samples()
draws = min(a.draws, len(next(iter(posterior.values()))))
index = np.linspace(0, len(next(iter(posterior.values()))) - 1, draws).astype(int)
thin = {k: v[index] for k, v in posterior.items()}
sites = [f"{a.taxon}:count_mean"]
if a.family == "hurdle_varyphi":
    sites.append(f"{a.taxon}:count_phi")
cellfx = a.family in ("hurdle_cell", "hurdle_cell_heap", "hurdle_cell_varyphi")
if cellfx:
    # The source draws fresh visit x zone effects from the fitted scales; the latent field without them is used,
    # so posterior cell effects (fitted to the observed counts) cannot carry protection signal into the source.
    sites.append(f"{a.taxon}:count_mean_nocell")
occ = a.family in ("hurdle_occ", "hurdle_occ_heap")
if occ:
    sites.append(f"{a.taxon}:count_empty_logit")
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
mean_site = f"{a.taxon}:count_mean_nocell" if cellfx else f"{a.taxon}:count_mean"
mu_actual = np.asarray(actual[mean_site])[:, cell]
mu_null = np.asarray(null[mean_site])[:, cell]
max_unchanged = float(np.max(np.abs(mu_actual[:, unaffected] - mu_null[:, unaffected])))
assert max_unchanged < 1e-5, max_unchanged
rng = np.random.default_rng(a.seed + 3)
replicas = []
counts = []
assert not (a.keep_protection and a.family == "hurdle_varyphi")
for i in range(draws):
    mu = (mu_actual if a.keep_protection else mu_null)[i]
    zero_shift = 0.0
    if cellfx:
        vz, vzp = np.asarray(D["vz"], dtype=int), np.asarray(D["vz_prog"], dtype=int)
        sc = np.asarray(thin[f"{a.taxon}:sigma_cell"])[i][vzp]
        s0c = np.asarray(thin[f"{a.taxon}:sigma_cell_zero"])[i][vzp]
        mu = mu * np.exp(sc * rng.standard_normal(len(vzp)))[vz][cell]
        zero_shift = (s0c * rng.standard_normal(len(vzp)))[vz][cell]
    if a.family == "hurdle_cell_varyphi":
        cen = np.asarray(D["logcount_center"])[p]; sl = np.asarray(thin[f"{a.taxon}:count_phi_slope"])[i][p]
        phi = (1 / np.clip(np.asarray(thin[f"{a.taxon}:inv_sqrt_phi"])[i, p], 1e-4, None) ** 2) * np.exp(np.clip(sl * (np.log1p(mu) - cen), -8, 8))
    elif a.family == "hurdle_varyphi":
        phi = np.asarray(null[f"{a.taxon}:count_phi"])[i, cell]
    else:
        phi = 1 / np.clip(np.asarray(thin[f"{a.taxon}:inv_sqrt_phi"])[i, p], 1e-4, None) ** 2
    prob = phi / (phi + mu)
    if a.family == "nb":     # plan 24 Nov R10: plain negative binomial (station-year totals), no hurdle
        y = rng.negative_binomial(phi, prob).astype(int)
    else:
        intercept = np.asarray(thin[f"{a.taxon}:count_zero_intercept"])[i]
        slope = float(np.asarray(thin[f"{a.taxon}:count_zero_slope"])[i])
        p_zero = expit(intercept[p] - slope * np.log1p(mu) + zero_shift)
        nb_zero = nbinom.pmf(0, phi, prob)
        q = np.minimum(nb_zero + (1 - nb_zero) * rng.random(len(mu)), np.nextafter(1.0, 0.0))
        y = np.where(rng.random(len(mu)) < p_zero, 0,
                     np.maximum(1, nbinom.ppf(q, phi, prob))).astype(int)
    if occ:   # empty visit x zones drawn from the zeroed (or kept) latent field
        pe = expit(np.asarray((actual if a.keep_protection else null)[f"{a.taxon}:count_empty_logit"])[i])
        y = np.where((rng.random(len(pe)) < pe)[np.asarray(D["vz"], dtype=int)][cell], 0, y)
    if a.family in ("hurdle_cell_heap", "hurdle_occ_heap"):
        from run_multi import heap_round
        y = heap_round(y[None, :], np.asarray(thin[f"{a.taxon}:count_heap_logit"])[i:i + 1], p, rng)[0].astype(int)
    counts.append(y)
    replicas.append(dict(all=summaries(y, p, np.ones(len(y), bool), D["programs"]),
                         unaffected=summaries(y, p, unaffected, D["programs"])))

result = dict(ok=True, taxon=a.taxon, family=a.family, curve=a.curve, source_units=len(p),
              omit_station=list(a.omit_station), stations_removed=stations_removed,
              depth=a.depth, source_seed=a.seed,
              n_draws=draws, one_chain_seconds=seconds, protection_kept=bool(a.keep_protection),
              draw_E10_total=[round(float(x), 5) for x in np.asarray(thin[f"{a.taxon}:E10_total"])],
              unaffected_mean_max_difference=max_unchanged,
              observed_all=summaries(np.asarray(D["y"]), p, np.ones(len(p), bool), D["programs"]),
              observed_unaffected=summaries(np.asarray(D["y"]), p, unaffected, D["programs"]),
              null_replicas=replicas)
if a.retained_signal:
    pre = a.taxon != "kelp"
    result["retained_signal"] = dict(
        zeroed=retained_signal(np.asarray(null[mean_site]), thin, D, a.taxon, pre),
        fitted=retained_signal(np.asarray(actual[mean_site]), thin, D, a.taxon, pre),
        E10_total=[round(float(x), 5) for x in np.asarray(thin[f"{a.taxon}:E10_total"])],
        mu_pretrend=([round(float(x), 5) for x in np.asarray(thin[f"{a.taxon}:mu_pretrend"])] if pre else None),
        sigma_curve=[round(float(x), 5) for x in np.asarray(thin[f"{a.taxon}:sigma_curve"])])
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
