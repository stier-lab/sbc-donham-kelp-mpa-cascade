"""R38 check: the stationary-SD coordinates leave the prior of (sigma_process, rho) unchanged.

Samples the prior both ways with NUTS and compares quantiles with each other and with the exact HalfNormal(1) and
0.95 * Beta(2, 2) quantiles. Prints PASS if every quantile agrees within 0.02.
"""
import os
import jax
import numpy as np
import numpyro
import numpyro.distributions as dist
from numpyro.infer import MCMC, NUTS
from scipy import stats

numpyro.set_host_device_count(4)


def original():
    rho = 0.95 * numpyro.sample("rho_raw", dist.Beta(2.0, 2.0))
    numpyro.deterministic("rho", rho)
    numpyro.sample("sigma_process", dist.HalfNormal(1.0))


def marginal():
    rho = 0.95 * numpyro.sample("rho_raw", dist.Beta(2.0, 2.0))
    numpyro.deterministic("rho", rho)
    s = numpyro.sample("sigma_process_marg", dist.ImproperUniform(dist.constraints.positive, (), ()))
    sd = s * jax.numpy.sqrt(1 - rho ** 2)
    numpyro.factor("prior", dist.HalfNormal(1.0).log_prob(sd) + 0.5 * jax.numpy.log(1 - rho ** 2))
    numpyro.deterministic("sigma_process", sd)


qs = np.array([0.05, 0.25, 0.5, 0.75, 0.95])
out = {}
for name, m in (("original", original), ("marginal", marginal)):
    mc = MCMC(NUTS(m), num_warmup=2000, num_samples=25000, num_chains=4, progress_bar=False)
    mc.run(jax.random.PRNGKey(7))
    s = mc.get_samples()
    out[name] = {k: np.quantile(np.asarray(s[k]), qs) for k in ("sigma_process", "rho")}
exact = {"sigma_process": stats.halfnorm.ppf(qs), "rho": 0.95 * stats.beta(2, 2).ppf(qs)}
worst = 0.0
for k in ("sigma_process", "rho"):
    for name in out:
        d = np.abs(out[name][k] - exact[k]).max(); worst = max(worst, d)
        print(k, name, np.round(out[name][k], 3), "exact", np.round(exact[k], 3), "max diff", round(float(d), 4))
print("PASS" if worst < 0.02 else "FAIL", "worst", round(worst, 4))
