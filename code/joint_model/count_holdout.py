"""Fixed within-cell count holdouts and posterior predictive scoring."""
import hashlib

import numpy as np
from scipy.special import expit, logsumexp
from scipy.stats import nbinom


UNIT_KEYS = ("unit_id", "unit_station", "unit_year", "unit_area", "y", "unit_cell", "unit_prog")


def partition(D, seed, fraction=0.2):
    """Hold out units, always retaining at least one in each visit/zone/area cell."""
    if D.get("canopy"):
        raise ValueError("count holdout is for survey units, not canopy quarters")
    D = dict(D)
    y = np.asarray(D["y"])
    cell = np.asarray(D["unit_cell"])
    ids = np.asarray(D["unit_id"])
    assert len(ids) == len(set(ids.tolist()))
    rng = np.random.default_rng(int(seed))
    hold = rng.random(len(y)) < fraction
    for c in np.unique(cell):
        idx = np.flatnonzero(cell == c)
        if len(idx) == 1:
            hold[idx] = False
        elif hold[idx].all():
            hold[idx[rng.integers(len(idx))]] = False
    train = ~hold
    assert hold.any() and np.all(np.bincount(cell[train], minlength=len(D["log_area"])) > 0)
    selected_ids = sorted(ids[hold].astype(str).tolist())
    checksum = hashlib.sha256("\n".join(selected_ids).encode("utf-8")).hexdigest()
    D["count_holdout"] = dict(y=y[hold], cell=cell[hold], prog=np.asarray(D["unit_prog"])[hold],
                              area=np.asarray(D["unit_area"])[hold], unit_id=ids[hold])
    for key in UNIT_KEYS:
        D[key] = np.asarray(D[key])[train]
    D["n_units"] = np.bincount(D["unit_cell"], minlength=len(D["log_area"])).astype(float)
    D["log_mean_density"] = float(np.log(D["y"].sum() / np.asarray(D["unit_area"]).sum()))
    D["count_holdout_meta"] = dict(seed=int(seed), checksum=checksum, training=int(train.sum()),
                                    heldout=int(hold.sum()), by_program={
                                        str(name): int(np.sum(np.asarray(D["count_holdout"]["prog"]) == i))
                                        for i, name in enumerate(D["programs"])})
    return D


def heap_logratio(y, mu, phi, logit, prog, lo=20):
    """NumPy twin of model_multi.heap_correction, per draw and unit (draws x units); zero for y < lo."""
    from scipy.special import gammaln
    lg = np.concatenate([np.zeros(logit.shape[:2] + (1,)), logit], axis=2)
    pi = np.exp(lg - lg.max(2, keepdims=True)); pi /= pi.sum(2, keepdims=True); pi = pi[:, prog, :]
    yy = np.broadcast_to(y[None, :].astype(float), mu.shape)

    def window(off):
        tot = np.zeros(mu.shape)
        for o in off:
            x = yy + o
            lr = (gammaln(x + phi) - gammaln(yy + phi) - gammaln(x + 1) + gammaln(yy + 1)
                  + (x - yy) * (np.log(mu) - np.log(mu + phi)))
            tot += np.where(x >= lo, np.exp(lr), 0.0)
        return tot
    m5, m10 = (yy % 5 == 0), (yy % 10 == 0)
    r = np.log(pi[..., 0] + pi[..., 1] * m5 * window(range(-2, 3)) + pi[..., 2] * m10 * window(range(-5, 5)))
    return np.where(yy >= lo, r, 0.0)


def draws(mc, data, edges, config, kw, n_draws, seed):
    assert kw.get("count_obs") not in ("hurdle_occ", "hurdle_occ_heap"), "no conditional held-out score for empty visit-zone families"
    """Return held-out log likelihood and replicated counts for every posterior draw."""
    import jax
    from numpyro.infer import Predictive
    tags = [g for g, D in data.items() if "count_holdout" in D]
    if not tags:
        return {}
    post = mc.get_samples()
    n = len(next(iter(post.values())))
    idx = np.linspace(0, n - 1, min(n_draws, n)).astype(int)
    thin = {k: v[idx] for k, v in post.items()}
    from model_multi import model
    pred = Predictive(model, posterior_samples=thin,
                      return_sites=[f"{g}:count_mean" for g in tags] +
                                   [f"{g}:count_phi" for g in tags] +
                                   ([f"{g}:count_logit0" for g in tags]
                                    if kw.get("count_obs") in ("hurdle_visit", "hurdle_cell", "hurdle_cell_heap") else []))(
        jax.random.PRNGKey(seed + 191), data, edges, config, **{**kw, "expose": True})
    rng = np.random.default_rng(seed + 193)
    out = {}
    for g in tags:
        h = data[g]["count_holdout"]
        c = np.asarray(h["cell"], dtype=int)
        p = np.asarray(h["prog"], dtype=int)
        y = np.asarray(h["y"], dtype=int)
        mu = np.asarray(pred[f"{g}:count_mean"])[:, c]
        phi = np.asarray(pred[f"{g}:count_phi"])[:, c]
        prob = phi / (phi + mu)
        nb_log = nbinom.logpmf(y[None, :], phi, prob)
        if kw.get("count_obs", "nb") in ("hurdle", "hurdle_varyphi", "hurdle_visit", "hurdle_cell", "hurdle_cell_heap"):
            if kw.get("count_obs") in ("hurdle_visit", "hurdle_cell", "hurdle_cell_heap"):
                # Held-out units share a visit-zone cell with training units, so the posterior visit or cell
                # effects (already in count_mean and in the model's own zero logit) are used: a conditional score.
                pzero = expit(np.asarray(pred[f"{g}:count_logit0"])[:, c])
            else:
                a = np.asarray(thin[f"{g}:count_zero_intercept"])
                b = np.asarray(thin[f"{g}:count_zero_slope"])
                pzero = expit(a[:, p] - b[:, None] * np.log1p(mu))
            nb0_log = nbinom.logpmf(0, phi, prob)
            logp = np.where(y[None, :] == 0, np.log(pzero),
                            np.log1p(-pzero) + nb_log - np.log(-np.expm1(nb0_log)))
            is_zero = rng.random(mu.shape) < pzero
            q = np.minimum(np.exp(nb0_log) + (-np.expm1(nb0_log)) * rng.random(mu.shape),
                           np.nextafter(1.0, 0.0))
            rep = np.where(is_zero, 0, np.maximum(1, nbinom.ppf(q, phi, prob)))
            if kw.get("count_obs") == "hurdle_cell_heap":
                from run_multi import heap_round
                lg = np.asarray(thin[f"{g}:count_heap_logit"])
                logp = logp + heap_logratio(y, mu, phi, lg, p)
                rep = heap_round(rep, lg, p, rng)
        else:
            logp = nb_log
            rep = rng.negative_binomial(phi, prob)
        assert np.isfinite(logp).all(), (g, kw.get("count_obs"))
        out[f"{g}|h_logp"] = logp
        out[f"{g}|h_rep"] = rep
        out[f"{g}|h_y"] = y
        out[f"{g}|h_prog"] = p
        out[f"{g}|h_cell"] = c
    return out


def summarize(parts, programs):
    """Combine chain draws before computing mixture log score and discrete coverage."""
    out = {}
    tags = sorted({k.split("|")[0] for k in parts[0] if k.endswith("|h_logp")})
    for g in tags:
        y = parts[0][f"{g}|h_y"]
        p = parts[0][f"{g}|h_prog"]
        c = parts[0][f"{g}|h_cell"]
        assert all(np.array_equal(x[f"{g}|h_y"], y) and np.array_equal(x[f"{g}|h_prog"], p)
                   and np.array_equal(x[f"{g}|h_cell"], c)
                   for x in parts)
        logp = np.concatenate([x[f"{g}|h_logp"] for x in parts], axis=0)
        rep = np.concatenate([x[f"{g}|h_rep"] for x in parts], axis=0)
        score = logsumexp(logp, axis=0) - np.log(len(logp))
        lo, hi = np.quantile(rep, [.05, .95], axis=0)
        out[g] = {"unit_log_score": np.round(score, 4).tolist(),
                  "unit_program": p.astype(int).tolist(), "unit_cell": c.astype(int).tolist()}
        for i, name in enumerate(programs[g]):
            for kind, mask in (("all", p == i), ("zero", (p == i) & (y == 0)),
                               ("positive", (p == i) & (y > 0))):
                if not mask.any():
                    continue
                out[g][f"{name}|{kind}"] = dict(n=int(mask.sum()),
                                               mean_log_score=round(float(score[mask].mean()), 4),
                                               cover90=round(float(((y[mask] >= lo[mask]) &
                                                                    (y[mask] <= hi[mask])).mean()), 4),
                                               mean_observed=round(float(y[mask].mean()), 4))
    return out
