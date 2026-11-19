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

# Heaped counts (count_obs="hurdle_cell_heap", fix plan F2): the model's correction against a direct SciPy mixture.
from model_multi import heap_correction
from count_holdout import heap_logratio
yh = np.array([20., 25., 30., 23., 40., 21.]); muh = np.array([22., 18., 35., 25., 30., 19.]); phh = np.array([2., 2., 3., 3., 1.5, 4.])
lg = np.array([[[-1.0, -0.5]]]); pih = np.exp(np.r_[0, lg[0, 0]]); pih /= pih.sum()
nbp = lambda x, m, f: nbinom.pmf(x, f, f / (f + m))
direct = []
for yy, m, f in zip(yh, muh, phh):
    p = pih[0] * nbp(yy, m, f)
    if yy % 5 == 0:
        p += pih[1] * sum(nbp(x, m, f) for x in range(int(yy) - 2, int(yy) + 3) if x >= 20)
    if yy % 10 == 0:
        p += pih[2] * sum(nbp(x, m, f) for x in range(int(yy) - 5, int(yy) + 5) if x >= 20)
    direct.append(np.log(p) - np.log(nbp(yy, m, f)))
direct = np.array(direct)
mj = float(heap_correction(yh, muh, phh, np.tile(pih, (6, 1)), (yh % 5 == 0).astype(float), (yh % 10 == 0).astype(float)))
nq = heap_logratio(yh, muh[None, :], phh[None, :], lg, np.zeros(6, int))[0]
assert abs(mj - direct.sum()) < 1e-4 * abs(direct.sum()), (mj, direct.sum())
assert np.allclose(nq, direct, rtol=1e-6), (nq, direct)
# Replicated rounding must keep the same window convention: rounding to 5 maps y-2..y+2 to y, to 10 maps y-5..y+4.
from run_multi import heap_round
rr = np.random.default_rng(1)
xs = np.arange(20, 200)[None, :].repeat(2000, 0).astype(float)
out = heap_round(xs, np.array([[[3.0, -60.0]]]).repeat(2000, 0), np.zeros(xs.shape[1], int), rr)
assert np.all((out == xs) | (np.abs(out - xs) <= 2) & (out % 5 == 0))
print("heaping correction (JAX and NumPy) matches a direct SciPy mixture; replicated rounding windows agree")
# observe() with heaping: total log density equals the cell-effect hurdle plus heap_correction at the same parameters.
y4 = np.array([0, 25, 1, 20, 33, 0]); D4 = dict(D3)
D4.update(cell_nzero=np.bincount(cell, weights=y4 == 0), cell_npos=np.bincount(cell, weights=y4 > 0), cell_y=np.bincount(cell, weights=y4))
uq4, mult4 = np.unique(np.stack([y4, prog3], 1), axis=0, return_counts=True)
D4.update(uniq_y=uq4[:, 0].astype(float), uniq_prog=uq4[:, 1], uniq_mult=mult4.astype(float))
h4 = np.flatnonzero(y4 >= 20)
D4.update(heap_y=y4[h4].astype(float), heap_cell=cell[h4], heap_prog=prog3[h4], heap_m5=(y4[h4] % 5 == 0).astype(float), heap_m10=(y4[h4] % 10 == 0).astype(float))
kw4 = dict(count_obs="hurdle_cell_heap", expose=True)
tr4 = trace(seed(observe, jax.random.PRNGKey(5))).get_trace(D4, state, **kw4)
pa4 = {k: v["value"] for k, v in tr4.items() if v["type"] == "sample" and k != "y"}
with_heap = float(log_density(observe, (D4, state), kw4, pa4)[0])
pa4c = {k: v for k, v in pa4.items() if k != "count_heap_logit"}
from numpyro.distributions import Normal
without = float(log_density(observe, (D4, state), dict(count_obs="hurdle_cell", expose=True), pa4c)[0])
prior = float(Normal(-2.0, 1.5).log_prob(pa4["count_heap_logit"]).sum())
pi4 = np.asarray(tr4["count_heap_pi"]["value"]); pi4 = np.c_[1 - pi4.sum(1), pi4]
mu4 = np.asarray(tr4["count_mean"]["value"]); ph4 = 1.0 / np.clip(np.asarray(pa4["inv_sqrt_phi"]), 1e-4, None) ** 2
corr = float(heap_correction(D4["heap_y"], mu4[D4["heap_cell"]], ph4[0] * np.ones(len(h4)), pi4[D4["heap_prog"]], D4["heap_m5"], D4["heap_m10"]))
assert abs(with_heap - (without + prior + corr)) < 1e-4, (with_heap, without, prior, corr)
print("observe() with heaping = cell-effect hurdle + prior + correction")

# Empty visit x zones (count_obs="hurdle_occ", fix plan F1 second attempt for kelp), against a direct calculation.
y5 = np.array([0, 0, 0, 0, 3, 0]); cell5 = np.array([0, 0, 1, 1, 2, 2])     # vz 0 = cells 0,1 (all zero); vz 1 = cell 2
D5 = dict(D3, vz=np.array([0, 0, 1]), vz_prog=np.array([0, 0]), vz_first=np.array([0, 2]))
D5.update(cell_nzero=np.bincount(cell5, weights=y5 == 0), cell_npos=np.bincount(cell5, weights=y5 > 0), cell_y=np.bincount(cell5, weights=y5))
uq5, mult5 = np.unique(np.stack([y5, prog3], 1), axis=0, return_counts=True)
D5.update(uniq_y=uq5[:, 0].astype(float), uniq_prog=uq5[:, 1], uniq_mult=mult5.astype(float), vz_allzero=np.array([1.0, 0.0]))
kw5 = dict(count_obs="hurdle_occ", expose=True)
tr5 = trace(seed(observe, jax.random.PRNGKey(11))).get_trace(D5, state, **kw5)
pa5 = {k: v["value"] for k, v in tr5.items() if v["type"] == "sample" and k != "y"}
full5 = float(log_density(observe, (D5, state), kw5, pa5)[0])
pr5 = sum(float(tr5[k]["fn"].log_prob(pa5[k]).sum()) for k in pa5)
mu5 = np.asarray(tr5["count_mean"]["value"])[cell5]; le5 = np.asarray(tr5["count_empty_logit"]["value"])
ph5 = 1.0 / np.clip(np.asarray(pa5["inv_sqrt_phi"])[0], 1e-4, None) ** 2
p05 = expit(np.asarray(pa5["count_zero_intercept"])[0] - float(pa5["count_zero_slope"]) * np.log1p(mu5))
unit = np.where(y5 == 0, p05, (1 - p05) * nbinom.pmf(y5, ph5, ph5 / (ph5 + mu5)) / (1 - nbinom.pmf(0, ph5, ph5 / (ph5 + mu5))))
pe5 = expit(le5); vzu = np.array([0, 0, 0, 0, 1, 1])
direct5 = np.log(pe5[0] + (1 - pe5[0]) * unit[vzu == 0].prod()) + np.log((1 - pe5[1]) * unit[vzu == 1].prod())
# the model omits the constant -gammaln(y+1) of the NB pmf
print("empty visit-zone hurdle", full5 - pr5, direct5 + gammaln(y5 + 1).sum())
assert abs((full5 - pr5) - (direct5 + gammaln(y5 + 1).sum())) < 1e-4
print("empty visit-zone mixture matches a direct calculation")

# Cell effects with dispersion that follows the expected count (count_obs="hurdle_cell_varyphi", lobster second attempt).
uc6, m6 = np.unique(np.stack([y, cell], 1), axis=0, return_counts=True)
D6 = dict(D3, uniq_cell_y=uc6[:, 0].astype(float), uniq_cell_ix=uc6[:, 1].astype(int), uniq_cell_mult=m6.astype(float),
          logcount_center=np.array([0.7, 0.0]))
kw6 = dict(count_obs="hurdle_cell_varyphi", expose=True)
tr6 = trace(seed(observe, jax.random.PRNGKey(21))).get_trace(D6, state, **kw6)
pa6 = {k: v["value"] for k, v in tr6.items() if v["type"] == "sample" and k != "y"}
full6 = float(log_density(observe, (D6, state), kw6, pa6)[0])
pr6 = sum(float(tr6[k]["fn"].log_prob(pa6[k]).sum()) for k in pa6)
mu6 = np.asarray(tr6["count_mean"]["value"]); lg6 = np.asarray(tr6["count_logit0"]["value"])
ph6 = (1.0 / np.clip(np.asarray(pa6["inv_sqrt_phi"])[0], 1e-4, None) ** 2) * np.exp(np.clip(np.asarray(pa6["count_phi_slope"])[0] * (np.log1p(mu6) - 0.7), -8, 8))
assert np.allclose(np.asarray(tr6["count_phi"]["value"]), ph6, rtol=1e-5)
m_, f_, p0_ = mu6[cell], ph6[cell], expit(lg6[cell]); q_ = f_ / (f_ + m_)
ind6 = np.where(y == 0, np.log(p0_), np.log1p(-p0_) + nbinom.logpmf(y, f_, q_) - np.log1p(-nbinom.pmf(0, f_, q_))) + gammaln(y + 1)
print("cell + varying dispersion", full6 - pr6, ind6.sum())
assert abs((full6 - pr6) - ind6.sum()) < 2e-5 * abs(ind6.sum())
print("cell-effect hurdle with varying dispersion matches an independent calculation")

# Empty visit-zones plus heaping (count_obs="hurdle_occ_heap", urchin second attempt): the total equals the
# hurdle_occ log density plus the heaping prior and correction at the same parameters.
y7 = np.array([0, 0, 0, 25, 3, 40]); cell7 = np.array([0, 0, 1, 1, 2, 2])
D7 = dict(D5)
D7.update(cell_nzero=np.bincount(cell7, weights=y7 == 0), cell_npos=np.bincount(cell7, weights=y7 > 0), cell_y=np.bincount(cell7, weights=y7))
uq7, mult7 = np.unique(np.stack([y7, prog3], 1), axis=0, return_counts=True)
D7.update(uniq_y=uq7[:, 0].astype(float), uniq_prog=uq7[:, 1], uniq_mult=mult7.astype(float), vz_allzero=np.array([0.0, 0.0]))
h7 = np.flatnonzero(y7 >= 20)
D7.update(heap_y=y7[h7].astype(float), heap_cell=cell7[h7], heap_prog=prog3[h7], heap_m5=(y7[h7] % 5 == 0).astype(float), heap_m10=(y7[h7] % 10 == 0).astype(float))
D7["vz_allzero"] = (np.bincount(D7["vz"], weights=D7["cell_npos"], minlength=2) == 0).astype(float)
kw7 = dict(count_obs="hurdle_occ_heap", expose=True)
tr7 = trace(seed(observe, jax.random.PRNGKey(31))).get_trace(D7, state, **kw7)
pa7 = {k: v["value"] for k, v in tr7.items() if v["type"] == "sample" and k != "y"}
with7 = float(log_density(observe, (D7, state), kw7, pa7)[0])
occ7 = float(log_density(observe, (D7, state), dict(count_obs="hurdle_occ", expose=True), {k: v for k, v in pa7.items() if k != "count_heap_logit"})[0])
prior7 = float(Normal(-2.0, 1.5).log_prob(pa7["count_heap_logit"]).sum())
pi7 = np.asarray(tr7["count_heap_pi"]["value"]); pi7 = np.c_[1 - pi7.sum(1), pi7]
mu7 = np.asarray(tr7["count_mean"]["value"]); ph7 = 1.0 / np.clip(np.asarray(pa7["inv_sqrt_phi"])[0], 1e-4, None) ** 2
corr7 = float(heap_correction(D7["heap_y"], mu7[D7["heap_cell"]], ph7 * np.ones(len(h7)), pi7[D7["heap_prog"]], D7["heap_m5"], D7["heap_m10"]))
assert abs(with7 - (occ7 + prior7 + corr7)) < 1e-4, (with7, occ7, prior7, corr7)
print("empty visit-zones plus heaping = hurdle_occ + heaping prior + correction")
