"""Independent arithmetic check for the experimental count hurdle likelihood.

Run: python3 code/joint_model/test_hurdle.py
"""
import numpy as np
import jax
from scipy.special import expit, gammaln
from scipy.stats import nbinom
from numpyro.handlers import seed, trace
from numpyro.infer.util import log_density

from model_multi import observe

y = np.array([0, 2, 1, 0, 5, 0])
cell = np.array([0, 0, 1, 1, 2, 2])
prog = np.array([0, 0, 0, 0, 1, 1])
uq, mult = np.unique(np.stack([y, prog], 1), axis=0, return_counts=True)
D = dict(programs=["A", "B"], visit_prog=np.array([0, 1]), s=np.array([0, 0, 1]),
         t=np.array([0, 0, 0]), v=np.array([0, 0, 1]), zone=np.array([0, 1, 0]),
         month=np.array([0, 0, 0]), log_area=np.log([2.0, 2.0, 1.0]),
         obs_prog=np.array([0, 0, 1]), n_units=np.array([2., 2., 2.]),
         cell_nzero=np.bincount(cell, weights=y == 0),
         cell_npos=np.bincount(cell, weights=y > 0),
         cell_y=np.bincount(cell, weights=y), uniq_y=uq[:, 0].astype(float),
         uniq_prog=uq[:, 1], uniq_mult=mult.astype(float),
         prog_units=np.bincount(prog, minlength=2).astype(float))
state = np.zeros((1, 2))
kwargs = dict(count_obs="hurdle", expose=True)
tr = trace(seed(observe, jax.random.PRNGKey(41))).get_trace(D, state, **kwargs)
params = {k: v["value"] for k, v in tr.items() if v["type"] == "sample" and k != "y"}
full = float(log_density(observe, (D, state), kwargs, params)[0])
empty = dict(D, cell_nzero=np.zeros(3), cell_npos=np.zeros(3), cell_y=np.zeros(3),
             uniq_mult=np.zeros(len(uq)), prog_units=np.zeros(2))
none = float(log_density(observe, (empty, state), kwargs, params)[0])
means = np.asarray(tr["count_mean"]["value"])[cell]
phi = 1.0 / np.clip(np.asarray(params["inv_sqrt_phi"]), 1e-4, None) ** 2
alpha = np.asarray(params["count_zero_intercept"])
slope = float(params["count_zero_slope"])
p0 = expit(alpha[prog] - slope * np.log1p(means))
pnb = phi[prog] / (phi[prog] + means)
log_nb0 = nbinom.logpmf(0, phi[prog], pnb)
expected = (1 - p0) * means / (1 - np.exp(log_nb0))
model_expected = np.asarray(tr["count_expected"]["value"])[cell]
assert np.allclose(model_expected, expected, rtol=1e-5), (model_expected, expected)
log_nb = nbinom.logpmf(y, phi[prog], pnb)
independent = np.where(y == 0, np.log(p0), np.log1p(-p0) + log_nb - np.log1p(-np.exp(log_nb0)))
# The model deliberately drops log(y!), which is constant in every fit.
independent += gammaln(y + 1)
assert abs((full - none) - independent.sum()) < 1e-5 * abs(independent.sum())
print("hurdle log likelihood matches independent SciPy calculation", full - none, independent.sum())
print("hurdle expected observed count matches independent calculation")
nb = trace(seed(observe, jax.random.PRNGKey(41))).get_trace(D, state, count_obs="nb", expose=True)
assert np.allclose(np.asarray(nb["count_expected"]["value"]),
                   np.asarray(nb["count_mean"]["value"]), rtol=1e-6)
print("negative-binomial expected count equals its latent mean")

# A mean-dependent positive-count dispersion needs the exact cell-specific
# gamma terms. Check those against an independent per-unit calculation.
uc, cmult = np.unique(np.stack([y, cell], 1), axis=0, return_counts=True)
D2 = dict(D, uniq_cell_y=uc[:, 0].astype(float), uniq_cell_ix=uc[:, 1].astype(int),
          uniq_cell_mult=cmult.astype(float), logcount_center=np.array([0.5, 1.0]))
kw2 = dict(count_obs="hurdle_varyphi", expose=True)
tr2 = trace(seed(observe, jax.random.PRNGKey(41))).get_trace(D2, state, **kw2)
params2 = {k: v["value"] for k, v in tr2.items() if v["type"] == "sample" and k != "y"}
full2 = float(log_density(observe, (D2, state), kw2, params2)[0])
empty2 = dict(D2, cell_nzero=np.zeros(3), cell_npos=np.zeros(3), cell_y=np.zeros(3),
              uniq_cell_mult=np.zeros(len(uc)), n_units=np.zeros(3), prog_units=np.zeros(2))
none2 = float(log_density(observe, (empty2, state), kw2, params2)[0])
mu2 = np.asarray(tr2["count_mean"]["value"])[cell]
ph2 = np.asarray(tr2["count_phi"]["value"])[cell]
p02 = expit(np.asarray(params2["count_zero_intercept"])[prog]
             - float(params2["count_zero_slope"]) * np.log1p(mu2))
nb02 = nbinom.logpmf(0, ph2, ph2 / (ph2 + mu2))
ll2 = nbinom.logpmf(y, ph2, ph2 / (ph2 + mu2))
independent2 = np.where(y == 0, np.log(p02),
                        np.log1p(-p02) + ll2 - np.log1p(-np.exp(nb02))) + gammaln(y + 1)
print("dynamic dispersion likelihood arithmetic", full2 - none2, independent2.sum(), "difference", (full2 - none2) - independent2.sum())
assert abs((full2 - none2) - independent2.sum()) < 1e-5 * abs(independent2.sum())
expected2 = (1 - p02) * mu2 / (1 - np.exp(nb02))
assert np.allclose(np.asarray(tr2["count_expected"]["value"])[cell], expected2, rtol=1e-5)
print("mean-dependent hurdle likelihood and expected counts match independent calculations")

# Visit x zone cell effects (count_obs="hurdle_cell", fix plan 2026-11-17 F1). Two cells share a visit-zone here so
# the shared effect is exercised; the independent calculation rebuilds both effects from the sampled values.
D3 = dict(D, v=np.array([0, 0, 0]), zone=np.array([0, 0, 1]), vz=np.array([0, 0, 1]), vz_prog=np.array([0, 0]),
          visit_prog=np.array([0]), obs_prog=np.array([0, 0, 0]))
prog3 = np.zeros(len(y), int)
uq3, mult3 = np.unique(np.stack([y, prog3], 1), axis=0, return_counts=True)
D3.update(uniq_y=uq3[:, 0].astype(float), uniq_prog=uq3[:, 1], uniq_mult=mult3.astype(float),
          prog_units=np.bincount(prog3, minlength=2).astype(float))
kw3 = dict(count_obs="hurdle_cell", expose=True)
tr3 = trace(seed(observe, jax.random.PRNGKey(43))).get_trace(D3, state, **kw3)
pa3 = {k: v["value"] for k, v in tr3.items() if v["type"] == "sample" and k != "y"}
full3 = float(log_density(observe, (D3, state), kw3, pa3)[0])
empty3 = dict(D3, cell_nzero=np.zeros(3), cell_npos=np.zeros(3), cell_y=np.zeros(3),
              uniq_mult=np.zeros(len(uq3)), prog_units=np.zeros(2))
none3 = float(log_density(observe, (empty3, state), kw3, pa3)[0])
g = lambda k: np.asarray(pa3[k])
zeta3 = np.concatenate([[0.0], g("zone")]); mon3 = g("month_raw") - g("month_raw").mean()
eta3 = (g("sigma_visit")[0] * g("z_visit"))[D3["v"]] + zeta3[D3["zone"]] + mon3[D3["month"]]
nocell = np.exp(eta3 + D3["log_area"])
assert np.allclose(np.asarray(tr3["count_mean_nocell"]["value"]), nocell, rtol=1e-5)
mu3 = nocell * np.exp(g("sigma_cell")[0] * g("z_cell"))[D3["vz"]]
assert np.allclose(np.asarray(tr3["count_mean"]["value"]), mu3, rtol=1e-5)
lg3 = (g("count_zero_intercept")[0] - float(g("count_zero_slope")) * np.log1p(mu3)
       + (g("sigma_cell_zero")[0] * g("z_cell_zero"))[D3["vz"]])
assert np.allclose(np.asarray(tr3["count_logit0"]["value"]), lg3, rtol=1e-5)
ph3 = 1.0 / np.clip(g("inv_sqrt_phi")[0], 1e-4, None) ** 2
mu3u, p03 = mu3[cell], expit(lg3[cell])
pr3 = ph3 / (ph3 + mu3u)
ind3 = np.where(y == 0, np.log(p03), np.log1p(-p03) + nbinom.logpmf(y, ph3, pr3)
                - np.log1p(-nbinom.pmf(0, ph3, pr3))) + gammaln(y + 1)
print("cell-effect hurdle", full3 - none3, ind3.sum())
assert abs((full3 - none3) - ind3.sum()) < 1e-5 * abs(ind3.sum())
print("cell-effect hurdle likelihood, means and zero logit match independent calculations")
