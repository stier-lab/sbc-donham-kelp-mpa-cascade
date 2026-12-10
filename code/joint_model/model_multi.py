"""Multi-taxon joint density model (stage 2 of docs/JOINT_MODEL_DESIGN.md, section 4.5 test 2), in NumPyro.

EXPERIMENTAL, review only. Every taxon keeps the single-taxon model of model.py (same sites, same priors, same
likelihood; sites are prefixed "<tag>:"). The taxa are linked by lagged paths between latent states at the same station:

    latent log density of target k at station s, year t
        = [single-taxon terms for k]  +  sum over sources j of  beta_kj * c_j[s, t - lag]

    c_j[s, t] = (station level + station AR(1) deviation + protection function + paths into j) for source j,
                minus that station's own mean over its surveyed span.

So c_j is the source taxon's log density at that station relative to the station's usual level, with the region-year
effect of the source removed (regional swings such as a heatwave do not count as predictor variation). beta_kj is an
elasticity: the change in log density of k that follows a one-unit change in log density of j a year earlier.

Because the protection function of the source is part of c_j, a protection effect on predators carries through to
urchins, and from urchins to kelp. The response curve g_k of a target is then the DIRECT effect of protection (what is
not carried by the measured sources), and

    total_k(age) = g_k(age) + sum_j beta_kj * total_j(age - lag)

is the total. Both are reported (E10_direct, E10_total, E10_via:<source>).

Reading the paths as causal assumes the elasticity seen in station-level fluctuations and in differences between MPAs
also applies to the average change caused by protection, and that no unmeasured local driver moves both taxa.
"""
import os
import numpy as np
import jax
import jax.numpy as jnp
from jax.scipy.special import gammaln, log_ndtr
from jax import lax
import numpyro
import numpyro.distributions as dist
from numpyro.handlers import scope

HN = dist.HalfNormal
KNOTS = np.array([0, 4, 8, 12, 16, 20], dtype=float)


def basis_row(age):
    return np.clip((age - KNOTS[:-1]) / np.diff(KNOTS), 0.0, 1.0)


def latent(D, curve="rw", shock=True, centered=True, level_dev=False, marg_b=True, drift="regional", inc_scale=2.0,
           tau_d_scale=1.0, cluster_drift=False, station_trend=False, pretrend=False):
    """Single-taxon latent terms on the year x station grid. Mirrors model.py line for line (checked numerically by
    test_multi.py); returns level (station baseline + AR(1) deviation), region-year effects, protection function."""
    S, M, P, R, T = len(D["stations"]), len(D["mpas"]), len(D["programs"]), len(D["regions"]), len(D["years"])
    J = D["grid_B"].shape[-1]
    mu_b = numpyro.sample("mu_b", dist.Normal(D["log_mean_density"], 3.0).expand([P]))
    sigma_b = numpyro.sample("sigma_b", HN(1.5).expand([P]))
    marg_b = marg_b and centered
    if marg_b:
        b0 = mu_b[D["st_prog"]]
    else:
        b0 = mu_b[D["st_prog"]] + sigma_b[D["st_prog"]] * numpyro.sample("z_b", dist.Normal(0, 1).expand([S]))
    mu_lam = numpyro.sample("mu_lambda", dist.Normal(0, 1.0))
    sigma_lam = numpyro.sample("sigma_lambda", HN(1.0))
    z_lam = numpyro.sample("z_lambda", dist.Normal(0, 1).expand([M]))
    lam = jnp.where(jnp.asarray(D["mpa_ba"]) == 1, mu_lam + sigma_lam * z_lam, 3.0 * z_lam)
    numpyro.deterministic("lambda", lam)
    b = b0 + D["st_prot"] * lam[D["st_mpa"]]
    sigma_g = numpyro.sample("sigma_region_year", HN(1.0))
    gam = sigma_g * numpyro.sample("z_region_year", dist.Normal(0, 1).expand([R, T]))
    if drift != "none":
        s_a = numpyro.sample("sigma_drift", HN(0.3))
        alpha = jnp.cumsum(s_a * numpyro.sample("z_drift", dist.Normal(0, 1).expand([T])))
        alpha = alpha - alpha.mean()
        numpyro.deterministic("drift", alpha)
        gam = gam + alpha[None, :]
        if drift == "regional":
            s_r = numpyro.sample("sigma_drift_region", HN(0.3))
            beta = jnp.cumsum(s_r * numpyro.sample("z_drift_region", dist.Normal(0, 1).expand([R, T])), axis=1)
            gam = gam + beta - beta.mean(1, keepdims=True)
    rho = 0.95 * numpyro.sample("rho_raw", dist.Beta(2.0, 2.0))
    numpyro.deterministic("rho", rho)
    if os.environ.get("MPA_AR1_MARGINAL_SD") == "1":
        # plan 10 Dec R38: same model and prior, new coordinates. Sample the stationary SD s = sigma_process /
        # sqrt(1 - rho^2), which the data pin down, instead of sigma_process. The factor is the unchanged HalfNormal(1)
        # prior on sigma_process plus the log Jacobian 0.5 log(1 - rho^2), so the posterior of (sigma_process, rho)
        # is exactly the same; only the sampler's geometry changes. Unset, nothing changes.
        s_marg = numpyro.sample("sigma_process_marg", dist.ImproperUniform(dist.constraints.positive, (), ()))
        sigma_d = s_marg * jnp.sqrt(1 - rho ** 2)
        numpyro.factor("sigma_process_prior", HN(1.0).log_prob(sigma_d) + 0.5 * jnp.log(1 - rho ** 2))
        numpyro.deterministic("sigma_process", sigma_d)
    else:
        sigma_d = numpyro.sample("sigma_process", HN(1.0))
    first, inside = D["span_first"], D["span_inside"]
    if centered:
        delta = numpyro.sample("delta", dist.ImproperUniform(dist.constraints.real, (), (T, S)))
        lp_out = dist.Normal(0.0, 1.0).log_prob(delta)
        if marg_b:
            r = delta + D["log_mean_density"] - b[None, :]
            prev_r = jnp.concatenate([jnp.zeros((1, S)), r[:-1]], 0)
            lp_first = dist.Normal(0.0, sigma_d / jnp.sqrt(1 - rho ** 2)).log_prob(r)
            lp_next = dist.Normal(rho * prev_r, sigma_d).log_prob(r)
            has_next = jnp.concatenate([inside[1:], jnp.zeros((1, S))], 0)
            w = (first + inside) * ((1 - rho ** 2 * first) + rho ** 2 * has_next - rho * (inside + has_next)) / sigma_d ** 2
            a = jnp.sum(w, 0); c = jnp.sum(w * r, 0); sb2 = sigma_b[D["st_prog"]] ** 2
            rank_one = jnp.sum(-0.5 * jnp.log1p(sb2 * a) + 0.5 * sb2 * c ** 2 / (1 + sb2 * a))
            numpyro.factor("ar1", jnp.sum(first * lp_first + inside * lp_next + (1 - first - inside) * lp_out) + rank_one)
            level = delta + D["log_mean_density"]
        else:
            prev = jnp.concatenate([jnp.zeros((1, S)), delta[:-1]], 0)
            lp_first = dist.Normal(0.0, sigma_d / jnp.sqrt(1 - rho ** 2)).log_prob(delta)
            lp_next = dist.Normal(rho * prev, sigma_d).log_prob(delta)
            numpyro.factor("ar1", jnp.sum(first * lp_first + inside * lp_next + (1 - first - inside) * lp_out))
            level = b[None, :] + delta
    else:
        z = numpyro.sample("delta", dist.Normal(0, 1).expand([T, S]))
        def step(prev, x):
            zt, f, i = x
            cur = f * sigma_d * zt / jnp.sqrt(1 - rho ** 2) + i * (rho * prev + sigma_d * zt)
            return cur, cur
        _, delta = lax.scan(step, jnp.zeros(S), (z, first, inside))
        level = b[None, :] + delta
    if curve == "piecewise":
        s_inc = numpyro.sample("sigma_curve", HN(0.4 * inc_scale))
        inc = s_inc * numpyro.sample("z_curve", dist.Normal(0, 1).expand([J]))
    else:
        first_inc = numpyro.sample("inc_first", dist.Normal(0, 0.6 * inc_scale))
        s_inc = numpyro.sample("sigma_curve", HN(0.3))
        steps = s_inc * numpyro.sample("z_curve", dist.Normal(0, 1).expand([J - 1]))
        inc = first_inc + jnp.concatenate([jnp.zeros(1), jnp.cumsum(steps)])
    numpyro.deterministic("increments", inc)
    numpyro.deterministic("g_knots", jnp.cumsum(inc))
    tau_D = numpyro.sample("tau_D", HN(1.0 * tau_d_scale))
    Dm = tau_D * numpyro.sample("z_D", dist.Normal(0, 1).expand([M]))
    numpyro.deterministic("D_mpa", Dm)
    if level_dev:
        tau_L = numpyro.sample("tau_L", HN(1.0))
        Lm = tau_L * numpyro.sample("z_L", dist.Normal(0, 1).expand([M]))
        numpyro.deterministic("L_mpa", Lm)
    else:
        Lm = jnp.zeros(M)
    if shock:
        sigma_w = numpyro.sample("sigma_shock", HN(0.5))
        omega = sigma_w * numpyro.sample("z_shock", dist.Normal(0, 1).expand([T]))
        numpyro.deterministic("shock", omega)
    else:
        omega = jnp.zeros(T)
    m = D["st_mpa"]
    # 7 Dec 2026 (per-MPA pages): each MPA's protection function at age 10, without the year shock. Deterministic only;
    # nothing sampled changes. For MPAs with before-and-after surveys it is the departure from the before level; for
    # post-only MPAs the level at protection is absorbed by lambda, so it reads as change from protection to year 10.
    e10_mpa = jnp.asarray(basis_row(10.0)) @ inc + Lm + Dm
    numpyro.deterministic("E10_mpa", e10_mpa)
    F = D["grid_after"] * (D["grid_B"] @ inc + Lm[m][None, :] + Dm[m][None, :] * D["grid_age"] / 10.0 + omega[:, None])
    # Structure options added 2026-11-11 after the placebo failures (see STRUCTURE_PLAN_v3.md). Both are off by default.
    local = jnp.zeros_like(F); trend = jnp.zeros_like(F)
    if cluster_drift:
        # Local trend: a random-walk year effect shared by one MPA's protected stations and the reference stations
        # assigned to it (design 4.3, the cluster-year term). The regional trend then only has to describe the region;
        # protection is judged against that MPA's own references.
        s_c = numpyro.sample("sigma_cluster", HN(0.3))
        chi = jnp.cumsum(s_c * numpyro.sample("z_cluster", dist.Normal(0, 1).expand([M, T])), axis=1)
        chi = chi - chi.mean(1, keepdims=True)
        w = jnp.asarray(D.get("st_cluster_weights", jnp.eye(M)[m]))
        local = chi.T @ w.T
    if station_trend:
        # Station slope: every station may drift on its own (log units per decade), so that one station's long-run
        # drift is not read as a protection effect unless protected stations depart from the spread of all stations.
        s_k = numpyro.sample("sigma_trend", HN(0.5))
        kap = s_k * numpyro.sample("z_trend", dist.Normal(0, 1).expand([S]))
        yrs = jnp.asarray(D["years"], dtype=float)
        trend = kap[None, :] * ((yrs - yrs.mean()) / 10.0)[:, None]
    if pretrend:
        # Pre-trend sensitivity (the Nov 3 policy's alternative to the flat baseline): at MPAs with before data, the
        # protected stations may already be diverging from their references before designation (log units per decade).
        # That line is extended through the after years, so the protection function measures departure from it.
        mu_p = numpyro.sample("mu_pretrend", dist.Normal(0, 1.0))
        s_p = numpyro.sample("sigma_pretrend", HN(0.5))
        phi = mu_p + s_p * numpyro.sample("z_pretrend", dist.Normal(0, 1).expand([M]))
        numpyro.deterministic("pretrend", phi * jnp.asarray(D["mpa_ba"]))
        trend = trend + phi[m][None, :] * D["grid_rel"]
    return dict(level=level, gam=gam, F=F, inc=inc, local=local, trend=trend, e10_mpa=e10_mpa)


HEAP_OFF5 = jnp.arange(-2, 3)       # true counts that round to y at the nearest 5
HEAP_OFF10 = jnp.arange(-5, 5)      # ... at the nearest 10 (half up)
HEAP_MIN = 20


def heap_correction(y, mu, phi, pi, m5, m10):
    """Sum over units of log[pi0 + pi5 m5 S5 + pi10 m10 S10], S = sum over the rounding window of NB(x)/NB(y),
    x >= HEAP_MIN. pi: units x 3 (exact, nearest 5, nearest 10)."""
    def window(off):
        x = y[:, None] + off[None, :]
        lr = (gammaln(x + phi[:, None]) - gammaln(y + phi)[:, None] - gammaln(x + 1) + gammaln(y + 1)[:, None]
              + (x - y[:, None]) * (jnp.log(mu) - jnp.log(mu + phi))[:, None])
        return jnp.sum(jnp.where(x >= HEAP_MIN, jnp.exp(lr), 0.0), axis=1)
    return jnp.sum(jnp.log(pi[:, 0] + pi[:, 1] * m5 * window(HEAP_OFF5) + pi[:, 2] * m10 * window(HEAP_OFF10)))


def observe(D, state, count_obs="nb", expose=False):
    """Count likelihood for one taxon given its latent log density on the grid (region-year effect included)."""
    P, V = len(D["programs"]), len(D["visit_prog"])
    s, t = D["s"], D["t"]
    if D.get("station_year"):
        # plan 24 Nov R10: one observation per station-year, so a visit effect would be an observation-level term
        # confounded with the negative binomial dispersion; none is fitted
        nu = jnp.zeros(V)
    else:
        sigma_v = numpyro.sample("sigma_visit", HN(1.0).expand([P]))
        nu = sigma_v[D["visit_prog"]] * numpyro.sample("z_visit", dist.Normal(0, 1).expand([V]))
    zeta = jnp.concatenate([jnp.zeros(1), numpyro.sample("zone", dist.Normal(0, 1.0).expand([3]))])
    mon = numpyro.sample("month_raw", dist.Normal(0, 0.5).expand([12]))
    mon = mon - mon.mean()
    inv_sqrt_phi = numpyro.sample("inv_sqrt_phi", HN(1.0).expand([P]))
    phi = 1.0 / jnp.clip(inv_sqrt_phi, 1e-4, None) ** 2      # numerical guard, see model.py
    eta = state[t, s] + nu[D["v"]] + zeta[D["zone"]] + mon[D["month"]]
    if count_obs in ("hurdle_cell", "hurdle_cell_heap", "hurdle_cell_varyphi"):
        # Fix plan 2026-11-17 (FIXES_PLAN_20261117.md, F1): the extended predictive checks showed counts cluster
        # within a visit and depth zone beyond what the site-date visit effect implies (too few all-empty and too
        # many mixed visit-zones, too few PISCO singletons in replicates). One effect per visit x zone on the mean,
        # and one on the chance of an empty unit, both non-centred with a scale per program.
        sc = numpyro.sample("sigma_cell", HN(1.0).expand([P]))
        zc = numpyro.sample("z_cell", dist.Normal(0, 1).expand([len(D["vz_prog"])]))
        if expose:
            numpyro.deterministic("count_mean_nocell", jnp.exp(eta + D["log_area"]))
        eta = eta + (sc[D["vz_prog"]] * zc)[D["vz"]]
    mean = jnp.exp(eta + D["log_area"])
    if expose:
        numpyro.deterministic("count_mean", mean)
    # hurdle_cell_varyphi (fix plan, lobster second attempt): cell effects plus dispersion that changes with the expected count
    vary_phi = count_obs in ("hurdle_varyphi", "hurdle_cell_varyphi")
    if vary_phi:
        # plan 26 Nov R15: optional bound on the dispersion slope (environment variable MPA_PHI_SLOPE_BOUND). The R14
        # station-year fits stalled one chain at a KFM slope near 3, where the exp(+-8) guard below goes flat. With the
        # bound b the prior is Normal(0, 0.5) truncated to [-b, b]; unset, the model is unchanged.
        _b = os.environ.get("MPA_PHI_SLOPE_BOUND")
        if os.environ.get("MPA_PHI_SLOPE_POOL"):
            # plan 27 Nov R22: program slopes partially pooled. R15 and R21 showed the KFM slope is weakly identified
            # on its own (chains at equal density disagree on it) while the PISCO and LTER slopes are well determined.
            # slope[p] = mu + tau * z[p], mu ~ Normal(0, 0.5) (the old prior for each slope), tau ~ HalfNormal(0.25).
            _mu = numpyro.sample("count_phi_slope_mu", dist.Normal(0, 0.5))
            _tau = numpyro.sample("count_phi_slope_tau", HN(0.25))
            _z = numpyro.sample("count_phi_slope_z", dist.Normal(0, 1).expand([P]))
            slope = numpyro.deterministic("count_phi_slope", _mu + _tau * _z)
        elif _b:
            slope = numpyro.sample("count_phi_slope", dist.TruncatedNormal(0.0, 0.5, low=-float(_b), high=float(_b)).expand([P]))
        else:
            slope = numpyro.sample("count_phi_slope", dist.Normal(0, 0.5).expand([P]))
        centred = jnp.log1p(mean) - D["logcount_center"][D["obs_prog"]]
        ph = phi[D["obs_prog"]] * jnp.exp(jnp.clip(slope[D["obs_prog"]] * centred, -8, 8))
    else:
        ph = phi[D["obs_prog"]]
    if expose:
        numpyro.deterministic("count_phi", ph)
    lpm = jnp.log(ph + mean)
    log_nb0 = -ph * jnp.log1p(mean / ph)
    if count_obs in ("hurdle", "hurdle_varyphi", "hurdle_visit", "hurdle_cell", "hurdle_cell_heap", "hurdle_occ", "hurdle_cell_varyphi", "hurdle_occ_heap"):
        # Separate the chance of an empty survey unit from the distribution of
        # positive counts. Both depend on the expected count, so zeros still
        # inform the latent abundance. This lets the positive tail have its own
        # dispersion rather than forcing one NB parameter to explain both.
        a = numpyro.sample("count_zero_intercept", dist.Normal(0, 2).expand([P]))
        b = numpyro.sample("count_zero_slope", HN(2.0))
        logit0 = a[D["obs_prog"]] - b * jnp.log1p(mean)
        if count_obs == "hurdle_visit":
            # Sensitivity added 2026-11-17 (plan D9): the extended predictive checks showed more all-empty visits
            # in the surveys than the simple hurdle predicts. A visit effect on the chance of an empty unit lets
            # emptiness cluster within a visit beyond what the visit effect on the mean already implies.
            s0 = numpyro.sample("sigma_visit_zero", HN(1.0).expand([P]))
            z0 = numpyro.sample("z_visit_zero", dist.Normal(0, 1).expand([V]))
            logit0 = logit0 + (s0[D["visit_prog"]] * z0)[D["v"]]
        if count_obs in ("hurdle_cell", "hurdle_cell_heap", "hurdle_cell_varyphi"):
            s0 = numpyro.sample("sigma_cell_zero", HN(1.0).expand([P]))
            z0 = numpyro.sample("z_cell_zero", dist.Normal(0, 1).expand([len(D["vz_prog"])]))
            logit0 = logit0 + (s0[D["vz_prog"]] * z0)[D["vz"]]
        if expose:
            numpyro.deterministic("count_logit0", logit0)
        log_pos_nb = jnp.log(-jnp.expm1(log_nb0))
        if expose:
            # The latent NB mean is not the hurdle model's expected observed count.
            numpyro.deterministic("count_expected", jnp.exp(eta + D["log_area"]
                                  + jax.nn.log_sigmoid(-logit0) - log_pos_nb))
        ll_cells = (D["cell_nzero"] * jax.nn.log_sigmoid(logit0)
                    + D["cell_npos"] * (jax.nn.log_sigmoid(-logit0) + log_nb0 - log_pos_nb)
                    + D["cell_y"] * (eta + D["log_area"] - lpm))
        if count_obs in ("hurdle_occ", "hurdle_occ_heap"):
            # Fix plan 2026-11-17 F1, second attempt for kelp: the simple hurdle (D5) plus a visit x zone that is
            # empty as a whole with probability logistic(e0[program] - e1 * latent log density). Marginal over the
            # two states: an all-zero visit-zone is either empty or occupied with every unit empty by the hurdle;
            # a visit-zone with any positive count is occupied.
            e0 = numpyro.sample("count_empty_intercept", dist.Normal(0, 3).expand([P]))
            e1 = numpyro.sample("count_empty_slope", HN(2.0))
            le = e0[D["vz_prog"]] - e1 * eta[D["vz_first"]]
            if expose:
                numpyro.deterministic("count_empty_logit", le)
            nv = len(D["vz_prog"])
            ll_vz = jax.ops.segment_sum(D["cell_nzero"] * jax.nn.log_sigmoid(logit0), D["vz"], num_segments=nv)
            occ = jax.nn.log_sigmoid(-le)
            mix = jnp.logaddexp(jax.nn.log_sigmoid(le), occ + ll_vz) - ll_vz
            ll_cells = jnp.sum(ll_cells) + jnp.sum(jnp.where(D["vz_allzero"] > 0, mix, occ))
        if count_obs in ("hurdle_cell_heap", "hurdle_occ_heap"):
            # Fix plan 2026-11-17 F2: urchin counts of 20 or more are heaped on multiples of 5 and 10 (rounded
            # estimates). A share pi5 / pi10 of such counts (per program) is reported rounded to the nearest 5 / 10;
            # the rest exactly. The NB terms already in ll_cells give log NB(y); this adds
            # log[(1 - pi5 - pi10) + pi5 [5|y] sum_x NB(x)/NB(y) + pi10 [10|y] sum_x NB(x)/NB(y)] per unit.
            lh = numpyro.sample("count_heap_logit", dist.Normal(-2.0, 1.5).expand([P, 2]))
            pi = jax.nn.softmax(jnp.concatenate([jnp.zeros((P, 1)), lh], axis=1), axis=1)
            if expose:
                numpyro.deterministic("count_heap_pi", pi[:, 1:])
            ll_cells = jnp.sum(ll_cells) + heap_correction(D["heap_y"], mean[D["heap_cell"]], ph[D["heap_cell"]],
                                                           pi[D["heap_prog"]], D["heap_m5"], D["heap_m10"])
    elif count_obs == "nb":
        if expose:
            numpyro.deterministic("count_expected", mean)
        ll_cells = D["n_units"] * log_nb0 + D["cell_y"] * (eta + D["log_area"] - lpm)
    else:
        raise ValueError(f"unknown count observation model: {count_obs}")
    if vary_phi:
        ll_disp = (jnp.sum(D["uniq_cell_mult"] * gammaln(D["uniq_cell_y"] + ph[D["uniq_cell_ix"]]))
                   - jnp.sum(D["n_units"] * gammaln(ph)))
    else:
        ll_disp = jnp.sum(D["uniq_mult"] * gammaln(D["uniq_y"] + phi[D["uniq_prog"]])) - jnp.sum(D["prog_units"] * gammaln(phi))
    numpyro.factor("y", jnp.sum(ll_cells) + ll_disp)


def centre_in_cells(eps, w, cell, n_cell):
    """eps minus its w-weighted mean within each cell (lognormal_trc group effects)."""
    w = jnp.asarray(w, dtype=float); cell = jnp.asarray(cell)
    num = jax.ops.segment_sum(w * eps, cell, num_segments=n_cell); den = jax.ops.segment_sum(w, cell, num_segments=n_cell)
    return eps - (num / jnp.maximum(den, 1e-12))[cell]


def trunc_location(L, s, U, steps=10):
    """Location mu of a normal on log mass, truncated above at U with scale s, whose exponential has mean exp(L):
        f(mu) = mu + s^2/2 + log Phi(a - s) - log Phi(a) - L = 0,  a = (U - mu) / s.
    f is increasing in mu (slope 1 - [lambda(a - s) - lambda(a)] / s, in (0, 1], lambda = phi / Phi). Newton steps
    (a lax loop, so the compiled graph stays small) from the larger of the untruncated value and the deep-truncation
    approximation U + s^2 / (U - L) - 2 s. Residual below 1e-12 for s <= 1.6 and below 2e-5 everywhere for s <= 3 and
    U - L >= 0.05 (the model keeps L <= U - 0.05). mu is kept below L + 100 s. Returns mu and a."""
    def lam(x):
        return jnp.exp(-0.5 * x ** 2 - 0.5 * jnp.log(2 * jnp.pi) - log_ndtr(x))

    def step(_, mu):
        a = (U - mu) / s
        f = mu + 0.5 * s ** 2 + log_ndtr(a - s) - log_ndtr(a) - L
        d = jnp.maximum(1.0 - (lam(a - s) - lam(a)) / s, 1e-3)
        return jnp.minimum(mu - f / d, L + 100 * s)
    mu0 = jnp.maximum(L - 0.5 * s ** 2, U + s ** 2 / (U - L) - 2 * s)
    mu = lax.fori_loop(0, steps, step, mu0 + 0.0 * (L + s + U))
    return mu, (U - mu) / s


def trunc_rel_var(L, mu, s, a):
    """Var(m) / E(m)^2 for one individual of the truncated lognormal with mean exp(L)."""
    log_m2 = 2 * mu + 2 * s ** 2 + log_ndtr(a - 2 * s) - log_ndtr(a)
    return jnp.maximum(jnp.expm1(log_m2 - 2 * L), 1e-12)


LOG2 = float(np.log(2.0))


def skn_location(L, om, al):
    """Location xi of a skew-normal on log mass (scale om, shape al) whose exponential has mean exp(L):
    E[exp(X)] = 2 exp(xi + om^2 / 2) Phi(delta om), delta = al / sqrt(1 + al^2)  (closed form; plan 23 Nov R6)."""
    dl = al / jnp.sqrt(1.0 + al ** 2)
    return L - 0.5 * om ** 2 - LOG2 - log_ndtr(dl * om)


def skn_rel_var(om, al):
    """Var(m) / E(m)^2 for one skew-normal-on-log individual: exp(om^2) Phi(2 delta om) / (2 Phi(delta om)^2) - 1."""
    dl = al / jnp.sqrt(1.0 + al ** 2)
    return jnp.maximum(jnp.expm1(om ** 2 + log_ndtr(2 * dl * om) - LOG2 - 2 * log_ndtr(dl * om)), 1e-12)


def mass_layer(M, curve="rw", mass_scale=1.0, fluct=None, mass_link=False, expose=False, mass_obs="gamma", mass_cluster=False, return_mpa=False):
    """Mean individual mass on the year x station grid of the stations that have measured animals (design 4.2).

        log M[s, t] = station level + siting difference (protected stations) + region-year effect (independent part,
                      shared random walk, regional random walk) + station AR(1) deviation
                      + after * (response curve by years since designation + MPA rate deviation * age / 10)
                      [+ theta * same-year fluctuation of the taxon's own density at that station, if mass_link]
        mean mass of a group of n animals ~ Gamma(n * k[program], mean M * zone effect)                 (mass_obs="gamma")
        or, mass_obs="lognormal": individual masses lognormal with log-SD s[program] and mean M * zone effect; the mean of
        n of them is taken as lognormal with the same mean and variance (exact for n = 1; Fenton-Wilkinson otherwise):
            s_n^2 = log(1 + (exp(s^2) - 1) / n),   log(group mean) ~ Normal(log(M * zone) - s_n^2 / 2, s_n)
        Added 2026-11-12 after the predictive check (M7): Gamma replicates of small groups have a much longer lower
        tail than the data. Off by default.

    Same response-curve machinery as density, with priors half as wide (a decade's change in mean mass beyond about
    x2.7 is implausible for slow-growing animals). Returns the response increments."""
    S, Mn, P, R, T = len(M["mass_stations"]), len(M["mpa_ba"]), int(M["st_prog"].max()) + 1, int(M["st_region"].max()) + 1, M["span"].shape[0]
    P = max(P, int(M["g_prog"].max()) + 1); J = M["grid_B"].shape[-1]
    mu_c = numpyro.sample("m_mu", dist.Normal(M["log_mean_mass"], 2.0).expand([P]))
    sigma_c = numpyro.sample("m_sigma_station", HN(1.0).expand([P]))
    c = mu_c[M["st_prog"]] + sigma_c[M["st_prog"]] * numpyro.sample("m_z_station", dist.Normal(0, 1).expand([S]))
    mu_lam = numpyro.sample("m_mu_lambda", dist.Normal(0, 0.5))
    sigma_lam = numpyro.sample("m_sigma_lambda", HN(0.5))
    z_lam = numpyro.sample("m_z_lambda", dist.Normal(0, 1).expand([Mn]))
    lam = jnp.where(jnp.asarray(M["mpa_ba"]) == 1, mu_lam + sigma_lam * z_lam, 1.5 * z_lam)
    c = c + M["st_prot"] * lam[M["st_mpa"]]
    gam = numpyro.sample("m_sigma_region_year", HN(0.5)) * numpyro.sample("m_z_region_year", dist.Normal(0, 1).expand([R, T]))
    alpha = jnp.cumsum(numpyro.sample("m_sigma_drift", HN(0.15)) * numpyro.sample("m_z_drift", dist.Normal(0, 1).expand([T])))
    beta = jnp.cumsum(numpyro.sample("m_sigma_drift_region", HN(0.15)) * numpyro.sample("m_z_drift_region", dist.Normal(0, 1).expand([R, T])), axis=1)
    gam = gam + (alpha - alpha.mean())[None, :] + beta - beta.mean(1, keepdims=True)
    rho = 0.95 * numpyro.sample("m_rho_raw", dist.Beta(2.0, 2.0))
    numpyro.deterministic("m_rho", rho)
    sigma_e = numpyro.sample("m_sigma_process", HN(0.5))
    z = numpyro.sample("m_delta", dist.Normal(0, 1).expand([T, S]))
    def step(prev, x):
        zt, f, i = x
        cur = f * sigma_e * zt / jnp.sqrt(1 - rho ** 2) + i * (rho * prev + sigma_e * zt)
        return cur, cur
    _, e = lax.scan(step, jnp.zeros(S), (z, M["span_first"], M["span_inside"]))
    if curve == "piecewise":
        s_inc = numpyro.sample("m_sigma_curve", HN(0.2 * mass_scale))
        inc = s_inc * numpyro.sample("m_z_curve", dist.Normal(0, 1).expand([J]))
    else:
        first_inc = numpyro.sample("m_inc_first", dist.Normal(0, 0.3 * mass_scale))
        s_inc = numpyro.sample("m_sigma_curve", HN(0.15 * mass_scale))
        inc = first_inc + jnp.concatenate([jnp.zeros(1), jnp.cumsum(s_inc * numpyro.sample("m_z_curve", dist.Normal(0, 1).expand([J - 1])))])
    numpyro.deterministic("m_increments", inc)
    numpyro.deterministic("m_g_knots", jnp.cumsum(inc))
    tau_D = numpyro.sample("m_tau_D", HN(0.5))
    Dm = tau_D * numpyro.sample("m_z_D", dist.Normal(0, 1).expand([Mn]))
    numpyro.deterministic("m_D_mpa", Dm)
    e10m_mpa = jnp.asarray(basis_row(10.0)) @ inc + Dm      # 7 Dec 2026: per-MPA mass effect at age 10 (deterministic only)
    numpyro.deterministic("E10_mass_mpa", e10m_mpa)
    m = M["st_mpa"]
    logM = c[None, :] + gam[M["st_region"]].T + e + M["grid_after"] * (M["grid_B"] @ inc + Dm[m][None, :] * M["grid_age"] / 10.0)
    if mass_cluster:
        # plan 24 Nov R11: local random-walk trend in mean mass shared by one MPA's protected stations and its
        # references (the mass-layer analogue of cluster_drift; prior half as wide, as for the other mass terms)
        s_mc = numpyro.sample("m_sigma_cluster", HN(0.15))
        chi = jnp.cumsum(s_mc * numpyro.sample("m_z_cluster", dist.Normal(0, 1).expand([Mn, T])), axis=1)
        chi = chi - chi.mean(1, keepdims=True)
        logM = logM + chi.T @ jnp.asarray(M["st_cluster_weights"]).T
    if mass_link and fluct is not None:
        theta = numpyro.sample("m_theta", dist.Normal(0, 0.5))
        logM = logM + theta * fluct[:, M["dens_index"]]
    zeta = jnp.concatenate([jnp.zeros(1), numpyro.sample("m_zone", dist.Normal(0, 0.5).expand([3]))])
    mean = jnp.exp(logM[M["g_t"], M["g_s"]] + zeta[M["g_zone"]])
    if mass_obs == "lognormal_ind":
        # Fix plan 2026-11-17 F3: size model by source. Individual masses are lognormal with log-SD s[program] around
        # a group mean M * zone * exp(eps_group); eps_group ~ N(0, tau[program]) is the visit-to-visit sampling
        # variation of the animals measured. Groups of measured animals (KFM, PISCO, LTER fish and lobster) enter
        # through their exact individual-level likelihood from n, sum log m and sum (log m)^2; groups with only a
        # mean (LTER urchin average lengths, kelp) enter as the mean of n draws of the same distribution
        # (Fenton-Wilkinson, as mass_obs="lognormal").
        sd = numpyro.sample("m_sd_log", HN(1.0).expand([P]))[M["g_prog"]]
        tau = numpyro.sample("m_sigma_group", HN(0.5).expand([P]))
        eps = tau[M["g_prog"]] * numpyro.sample("m_z_group", dist.Normal(0, 1).expand([len(M["g_prog"])]))
        lm = jnp.log(mean) + eps
        n_ = M["g_n"]; mu_i = lm - 0.5 * sd ** 2
        ll_ind = -n_ * jnp.log(sd) - (M["g_slog2"] - 2 * mu_i * M["g_slog"] + n_ * mu_i ** 2) / (2 * sd ** 2)
        s2n = jnp.log1p(jnp.expm1(sd ** 2) / n_)
        ll_mean = dist.LogNormal(lm - 0.5 * s2n, jnp.sqrt(s2n)).log_prob(M["g_mean"])
        numpyro.factor("m_obs", jnp.sum(jnp.where(M["g_ind"] > 0, ll_ind, ll_mean)))
        if "g_post" in M and "g_prot" in M:
            # Diagnostic only (2026-11-18 M7 diagnosis): the protected-minus-reference, after-minus-before contrast
            # carried by the exchangeable group effects, weighted by animals as in the M7 check statistic. Large values
            # mean the group effects are absorbing structure the mean surface does not reproduce.
            w_ = jnp.asarray(M["g_n"], dtype=float); pr = jnp.asarray(M["g_prot"]) > 0; po = jnp.asarray(M["g_post"]) > 0
            def wm(mask):
                ww = w_ * mask
                return jnp.sum(ww * eps) / jnp.maximum(jnp.sum(ww), 1e-12)
            numpyro.deterministic("m_eps_contrast", (wm(pr & po) - wm(~pr & po)) - (wm(pr & ~po) - wm(~pr & ~po)))
    elif mass_obs == "lognormal_trc":
        # Resolution plan 2026-11-20 R1 (size model attempt 2). As lognormal_ind, with two changes:
        # (1) the visit-group effects are centred (animal-weighted) within each station x (before, after) cell, so a
        #     systematic station-period shift cannot sit in them and must be carried by the mean surface;
        # (2) individual log masses are normal truncated above at U[program] (largest individual in that program's
        #     data). The group's location mu is solved from its arithmetic mean by fixed-point steps, so the mass surface
        #     keeps its meaning (log arithmetic mean mass). Groups with only a mean use a lognormal matched to the mean
        #     and variance of the mean of n truncated individuals.
        sd = numpyro.sample("m_sd_log", HN(1.0).expand([P]))[M["g_prog"]]
        tau = numpyro.sample("m_sigma_group", HN(0.5).expand([P]))
        eps = centre_in_cells(tau[M["g_prog"]] * numpyro.sample("m_z_group", dist.Normal(0, 1).expand([len(M["g_prog"])])),
                              M["g_n"], M["g_cell"], M["n_cell"])
        U = jnp.asarray(M["trunc_U"])[M["g_prog"]]
        lm = jnp.minimum(jnp.log(mean) + eps, U - 0.05)
        mu_i, la = trunc_location(lm, sd, U)
        n_ = M["g_n"]
        ll_ind = -n_ * jnp.log(sd) - (M["g_slog2"] - 2 * mu_i * M["g_slog"] + n_ * mu_i ** 2) / (2 * sd ** 2) - n_ * log_ndtr(la)
        s2n = jnp.log1p(trunc_rel_var(lm, mu_i, sd, la) / n_)
        ll_mean = dist.LogNormal(lm - 0.5 * s2n, jnp.sqrt(s2n)).log_prob(M["g_mean"])
        numpyro.factor("m_obs", jnp.sum(jnp.where(M["g_ind"] > 0, ll_ind, ll_mean)))
        if "g_post" in M and "g_prot" in M:
            w_ = jnp.asarray(M["g_n"], dtype=float); pr = jnp.asarray(M["g_prot"]) > 0; po = jnp.asarray(M["g_post"]) > 0
            def wm(mask):
                ww = w_ * mask
                return jnp.sum(ww * eps) / jnp.maximum(jnp.sum(ww), 1e-12)
            numpyro.deterministic("m_eps_contrast", (wm(pr & po) - wm(~pr & po)) - (wm(pr & ~po) - wm(~pr & ~po)))
    elif mass_obs == "skewnorm_ind":
        # Plan 2026-11-23 R6 (size model attempt 3, approved exception to the two-attempt rule). As lognormal_trc
        # without truncation; individual log masses are skew-normal with scale omega[program] and shape alpha[program]
        # (attempts 1-2: KFM log sizes are left-skewed). The group location xi solves the group's arithmetic mean in
        # closed form. Individual groups: the normal part of the density from n, sum x, sum x^2 plus the skew factor
        # sum w log Phi(alpha (x - xi) / omega) over the group's unique log masses (i_g, i_lm, i_w). Mean-only groups:
        # lognormal matched on the mean and variance of the mean of n skew-normal individuals.
        sd = numpyro.sample("m_sd_log", HN(1.0).expand([P]))[M["g_prog"]]
        alpha = numpyro.sample("m_skew", dist.Normal(0.0, 3.0).expand([P]))
        al = alpha[M["g_prog"]]
        tau = numpyro.sample("m_sigma_group", HN(0.5).expand([P]))
        eps = centre_in_cells(tau[M["g_prog"]] * numpyro.sample("m_z_group", dist.Normal(0, 1).expand([len(M["g_prog"])])),
                              M["g_n"], M["g_cell"], M["n_cell"])
        lm = jnp.log(mean) + eps
        xi = skn_location(lm, sd, al)
        n_ = M["g_n"]
        ll_ind = n_ * (LOG2 - jnp.log(sd)) - (M["g_slog2"] - 2 * xi * M["g_slog"] + n_ * xi ** 2) / (2 * sd ** 2)
        ig = jnp.asarray(M["i_g"])
        ll_skew = jnp.sum(jnp.asarray(M["i_w"]) * log_ndtr(al[ig] * (jnp.asarray(M["i_lm"]) - xi[ig]) / sd[ig]))
        s2n = jnp.log1p(skn_rel_var(sd, al) / n_)
        ll_mean = dist.LogNormal(lm - 0.5 * s2n, jnp.sqrt(s2n)).log_prob(M["g_mean"])
        numpyro.factor("m_obs", jnp.sum(jnp.where(M["g_ind"] > 0, ll_ind, ll_mean)) + ll_skew)
        if "g_post" in M and "g_prot" in M:
            w_ = jnp.asarray(M["g_n"], dtype=float); pr = jnp.asarray(M["g_prot"]) > 0; po = jnp.asarray(M["g_post"]) > 0
            def wm(mask):
                ww = w_ * mask
                return jnp.sum(ww * eps) / jnp.maximum(jnp.sum(ww), 1e-12)
            numpyro.deterministic("m_eps_contrast", (wm(pr & po) - wm(~pr & po)) - (wm(pr & ~po) - wm(~pr & ~po)))
    elif mass_obs == "lognormal":
        sd = numpyro.sample("m_sd_log", HN(1.0).expand([P]))
        s2n = jnp.log1p(jnp.expm1(sd[M["g_prog"]] ** 2) / M["g_n"])
        numpyro.sample("m_obs", dist.LogNormal(jnp.log(mean) - 0.5 * s2n, jnp.sqrt(s2n)), obs=M["g_mean"])
    else:
        k = numpyro.sample("m_shape", dist.LogNormal(0.0, 1.0).expand([P]))
        conc = M["g_n"] * k[M["g_prog"]]
        if mass_obs == "gamma_floor":
            excess = jnp.maximum(mean - M["g_floor"], 1e-6)
            numpyro.sample("m_obs", dist.Gamma(conc, conc / excess), obs=M["g_mean"] - M["g_floor"])
        else:
            numpyro.sample("m_obs", dist.Gamma(conc, conc / mean), obs=M["g_mean"])
    if expose:   # for predictive checks: expected mean mass of every fitted group and of every held-out group
        numpyro.deterministic("m_mu_groups", M["g_floor"] + excess if mass_obs == "gamma_floor" else mean)
        if "h_s" in M and len(M["h_s"]):
            held_mean = jnp.exp(logM[M["h_t"], M["h_s"]] + zeta[M["h_zone"]])
            if mass_obs == "gamma_floor":
                held_mean = M["h_floor"] + jnp.maximum(held_mean - M["h_floor"], 1e-6)
            numpyro.deterministic("m_mu_holdout", held_mean)
    return (inc, e10m_mpa) if return_mpa else inc


def observe_canopy(D, state, expose=False, polygon_detection=False, presence_state=None, identified=False):
    """Landsat canopy likelihood for one polygon-quarter given the latent log canopy density (kg wet per m2) of that
    polygon and year (region-year effect included).

        mu = latent level + quarter offset (offsets sum to zero over the quarters used)
        canopy detected  ~ Bernoulli(logistic(a + b * (mu + log observed pixels - centre))),  b > 0
        log density | detected ~ Student-t(5 d.f., mu, s)

    A quarter without canopy is a detection event, not a biomass of zero: it pulls the latent level down by an amount
    the data decide (through b) and never to minus infinity. The latent level therefore describes canopy when present
    and how often it is present, on one scale. Heavy tails because quarterly canopy has occasional extreme values."""
    Q = len(D["quarters"])
    if Q > 1:      # Q - 1 free offsets; the last is minus their sum
        raw = numpyro.sample("c_quarter", dist.Normal(0, 1.0).expand([Q - 1]))
        kq = jnp.concatenate([raw, -jnp.sum(raw, keepdims=True)])
    else:
        kq = jnp.zeros(1)
    if not (identified and presence_state is not None):
        a = numpyro.sample("c_det0", dist.Normal(0, 5.0))
        b = numpyro.sample("c_det_slope", HN(2.0))
    sd = numpyro.sample("c_sd", HN(1.5))
    mu = state[D["c_t"], D["c_s"]] + kq[D["c_q"]]
    if expose:
        numpyro.deterministic("c_mu", mu)
    if presence_state is None:
        logit = a + b * (mu + D["c_logpix"] - D["c_centre"])
    else:
        # two-part model: detection follows its own latent field (with its own quarter offsets), amount follows state
        if Q > 1:
            rp = numpyro.sample("c_quarter_p", dist.Normal(0, 1.0).expand([Q - 1]))
            kp = jnp.concatenate([rp, -jnp.sum(rp, keepdims=True)])
        else:
            kp = jnp.zeros(1)
        if identified:
            # second attempt (fix plan F4): a and b are not identified against the presence field's own level and
            # scale (first attempt: c_det0 R-hat 1.07-1.15). The presence field is the logit itself; observed pixels
            # keep a coefficient of their own.
            cp = numpyro.sample("c_det_pix", dist.Normal(1.0, 1.0))
            logit = presence_state[D["c_t"], D["c_s"]] + kp[D["c_q"]] + cp * (D["c_logpix"] - D["c_centre"])
        else:
            logit = a + b * (presence_state[D["c_t"], D["c_s"]] + kp[D["c_q"]] + D["c_logpix"] - D["c_centre"])
    if polygon_detection:
        sigma_poly = numpyro.sample("c_sigma_det_poly", HN(1.0))
        z_poly = numpyro.sample("c_z_det_poly", dist.Normal(0, 1).expand([len(D["stations"])]))
        logit = logit + sigma_poly * (z_poly[D["c_s"]] - jnp.mean(z_poly))
    if expose:
        numpyro.deterministic("c_logit", logit)
    ll = D["c_pos"] * (jax.nn.log_sigmoid(logit) + dist.StudentT(5.0, mu, sd).log_prob(D["c_logy"])) + (1 - D["c_pos"]) * jax.nn.log_sigmoid(-logit)
    numpyro.factor("y", jnp.sum(ll))


def model(data, edges, config, curve="rw", lag=1, beta_scale=0.5, paths=True, split=False, mass=None, mass_scale=1.0, mass_link=False, expose=False, mass_obs="gamma", count_obs="nb", canopy_polygon_detection=False, counterfactual_zero=False, canopy_two_part=False, mass_cluster=False, **common):
    canopy_identified = canopy_two_part == "identified"
    """data: {tag: inputs}; edges: [(target, source, link)]; config: {tag: dict(centered=, level_dev=)}.
    paths=False fits the taxa side by side with no links (must reproduce the single-taxon fits).
    split=True gives every link two coefficients instead of one:
        beta      on the source's station-level fluctuation (baseline + AR(1) deviation + what its own sources'
                  fluctuations carry), centred within station. This is year-to-year co-variation at a station.
        beta_prot on the source's protection function (plus what its own sources' protection functions carry).
                  This is learned from how much the source responded to protection, MPA by MPA and year by year.
      Only beta_prot carries a protection effect downstream. With one coefficient (split=False) the two kinds of
      evidence are forced to agree; in the first real-data fit (2026-11-11) they did not, and the model bent the
      lobster protection estimate to reconcile them."""
    dev, prot, inc, total = {}, {}, {}, {}
    E = len(edges)
    if paths and E:
        beta = numpyro.sample("beta", dist.Normal(0, beta_scale).expand([E]))
        beta_p = numpyro.sample("beta_prot", dist.Normal(0, beta_scale).expand([E])) if split else beta
    for g, D in data.items():
        with scope(prefix=g, divider=":"):
            L = latent(D, curve=curve, **config[g], **common)
        F = jnp.zeros_like(L["F"]) if counterfactual_zero else L["F"]
        path = jnp.zeros_like(L["F"]); path_p = jnp.zeros_like(L["F"]); via = {}
        if paths:
            for e, (k, j, lk) in enumerate(edges):
                if k == g:
                    path = path + beta[e] * lk["valid"] * dev[j][lk["src_t"]][:, lk["src_s"]]
                    if split:
                        path_p = path_p + beta_p[e] * lk["valid"] * prot[j][lk["src_t"]][:, lk["src_s"]]
                    via[j] = beta_p[e]
        n = jnp.sum(D["span"], 0)
        if split:
            prot[g] = F + path_p
            d = L["level"] + L["trend"] + path
            dev[g] = D["span"] * (d - jnp.sum(D["span"] * d, 0) / jnp.where(n > 0, n, 1.0))
            d = d + prot[g]
        else:
            d = L["level"] + L["trend"] + F + path
            dev[g] = D["span"] * (d - jnp.sum(D["span"] * d, 0) / jnp.where(n > 0, n, 1.0))
        inc[g] = jnp.zeros_like(L["inc"]) if counterfactual_zero else L["inc"]
        # regional mean effect of protection at a given age: direct curve plus what the sources carry
        def tot(age, g=g, via=via):
            return jnp.asarray(basis_row(age)) @ inc[g] + sum(bj * total[j](max(age - lag, 0.0)) for j, bj in via.items())
        total[g] = tot
        with scope(prefix=g, divider=":"):
            numpyro.deterministic("E10_direct", jnp.asarray(basis_row(10.0)) @ inc[g])
            numpyro.deterministic("E10_total", tot(10.0))
            for j, bj in via.items():
                numpyro.deterministic(f"E10_via_{j}", bj * total[j](10.0 - lag))
            if D.get("canopy") and canopy_two_part:
                # Fix plan 2026-11-17 F4: presence gets its own latent field (own station levels, region-year
                # effects, AR(1) deviations and protection curve) under the prefix "<tag>p"; the amount when present
                # keeps the tag's field. Two ten-year effects, reported separately.
                with scope(prefix=g + "p", divider=":"):
                    Lp = latent(D, curve=curve, **config[g], **common)
                    Fp = jnp.zeros_like(Lp["F"]) if counterfactual_zero else Lp["F"]
                    numpyro.deterministic("E10_total", jnp.asarray(basis_row(10.0)) @ (jnp.zeros_like(Lp["inc"]) if counterfactual_zero else Lp["inc"]))
                    pres = Lp["level"] + Lp["trend"] + Fp + Lp["local"] + Lp["gam"][D["st_region"]].T
                observe_canopy(D, d + L["local"] + L["gam"][D["st_region"]].T, expose=expose,
                               polygon_detection=canopy_polygon_detection, presence_state=pres, identified=canopy_identified)
            elif D.get("canopy"):
                observe_canopy(D, d + L["local"] + L["gam"][D["st_region"]].T, expose=expose,
                               polygon_detection=canopy_polygon_detection)
            else:
                observe(D, d + L["local"] + L["gam"][D["st_region"]].T, count_obs=count_obs, expose=expose)
            # mean individual mass and biomass (design 4.2): log biomass effect = log density effect + log mass effect
            if mass is not None and mass.get(g) is not None:
                lv = L["level"]
                fl = D["span"] * (lv - jnp.sum(D["span"] * lv, 0) / jnp.where(n > 0, n, 1.0)) if mass_link else None
                minc, e10m_mpa = mass_layer(mass[g], curve=curve, mass_scale=mass_scale, fluct=fl, mass_link=mass_link, expose=expose, mass_obs=mass_obs,
                                            mass_cluster=mass_cluster, return_mpa=True)
                if not paths or not edges:      # per-MPA biomass = per-MPA density + per-MPA mass (same MPA index; no paths in the cleared fits)
                    numpyro.deterministic("E10_biomass_mpa", L["e10_mpa"] + e10m_mpa)
                e10m = jnp.asarray(basis_row(10.0)) @ minc
                numpyro.deterministic("E10_mass", e10m)
                numpyro.deterministic("E10_biomass", tot(10.0) + e10m)
