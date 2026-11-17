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
