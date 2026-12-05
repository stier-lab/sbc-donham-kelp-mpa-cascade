"""Fixed-nuisance hurdle count generator for source-design null calibration."""

import numpy as np
from scipy.special import expit
from scipy.stats import nbinom


# Posterior means from the source-checked piecewise kelp hurdle fit,
# sskelp_hurdle_pw.json (SHA256 2ba54020e01bde0fa026ad2db7f19caafffe1ea2467c764c7106f5567d2a9857).
# Program order is KFM, LTER, PISCO. These describe one fitted-data realism
# scenario; they are fixed before the null simulations and are not independent
# evidence that the hurdle family describes the observed counts.
KELP = dict(intercept=np.array([4.3949, 13.3881, 7.1597]), slope=3.4047,
            inv_sqrt_phi=np.array([0.669, 0.9872, 0.7777]))


def probabilities(mu, program, nuisance=KELP):
    mu = np.asarray(mu, dtype=float)
    program = np.asarray(program, dtype=int)
    assert mu.shape == program.shape and np.isfinite(mu).all() and (mu > 0).all()
    assert program.min() >= 0 and program.max() < len(nuisance["intercept"])
    phi = 1 / np.asarray(nuisance["inv_sqrt_phi"])[program] ** 2
    p_zero = expit(np.asarray(nuisance["intercept"])[program] - nuisance["slope"] * np.log1p(mu))
    nb_zero = nbinom.pmf(0, phi, phi / (phi + mu))
    return phi, p_zero, nb_zero


def expected_count(mu, program, nuisance=KELP):
    _, p_zero, nb_zero = probabilities(mu, program, nuisance)
    return (1 - p_zero) * np.asarray(mu) / (1 - nb_zero)


def sample_count(mu, program, rng, nuisance=KELP):
    phi, p_zero, nb_zero = probabilities(mu, program, nuisance)
    prob = phi / (phi + mu)
    is_zero = rng.random(len(mu)) < p_zero
    q = np.minimum(nb_zero + (1 - nb_zero) * rng.random(len(mu)), np.nextafter(1.0, 0.0))
    positive = np.maximum(1, nbinom.ppf(q, phi, prob)).astype(int)
    y = np.where(is_zero, 0, positive)
    assert (y >= 0).all()
    return y


# R31 (docs/FIXES_PLAN_20261117.md, 5 Dec 2026): general hurdle generator for station-year urchin totals. Nuisance values
# are posterior means read from a cleared fit at run time (run_multi --sim-hurdle-from). phi_slope / center are the
# hurdle_varyphi dispersion slope and its centring constant (None for the plain hurdle).
def general_probabilities(mu, program, nuis):
    mu = np.asarray(mu, dtype=float); program = np.asarray(program, dtype=int)
    assert mu.shape == program.shape and np.isfinite(mu).all() and (mu > 0).all()
    phi = 1 / np.asarray(nuis["inv_sqrt_phi"], dtype=float)[program] ** 2
    if nuis.get("phi_slope") is not None:
        phi = phi * np.exp(np.clip(np.asarray(nuis["phi_slope"], dtype=float)[program] * (np.log1p(mu) - np.asarray(nuis["center"], dtype=float)[program]), -8, 8))
    p_zero = expit(np.asarray(nuis["intercept"], dtype=float)[program] - nuis["slope"] * np.log1p(mu))
    nb_zero = nbinom.pmf(0, phi, phi / (phi + mu))
    return phi, p_zero, nb_zero


def sample_general(mu, program, rng, nuis):
    phi, p_zero, nb_zero = general_probabilities(mu, program, nuis)
    is_zero = rng.random(len(mu)) < p_zero
    q = np.minimum(nb_zero + (1 - nb_zero) * rng.random(len(mu)), np.nextafter(1.0, 0.0))
    positive = np.maximum(1, nbinom.ppf(q, phi, phi / (phi + mu))).astype(int)
    return np.where(is_zero, 0, positive)


def level_shift(log_mu, program, nuis, target_zero_share):
    """Shift of the latent log density at which the expected share of zero units equals the observed share
    (the rule the negative binomial truths use for their 'level'; run.py TRUTHS). Bisection; p_zero falls with the shift."""
    lo, hi = -12.0, 12.0
    f = lambda d: float(general_probabilities(np.exp(log_mu + d), program, nuis)[1].mean())
    assert f(lo) > target_zero_share > f(hi), "observed zero share is outside the generator's range"
    for _ in range(60):
        mid = .5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) > target_zero_share else (lo, mid)
    return .5 * (lo + hi)
