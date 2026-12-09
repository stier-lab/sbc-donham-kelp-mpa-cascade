"""Fit and simulate the multi-taxon model (stage 2, experimental, review only).

Examples (from the repository root):
  python3 code/joint_model/run_multi.py fit --curve rw --cpus 4 --warmup 3000 --samples 6000 --thin 4
  python3 code/joint_model/run_multi.py fit --no-paths                      # taxa side by side, no links
  python3 code/joint_model/run_multi.py simulate --scenario paths --seed 1  # known path strengths, real design
  python3 code/joint_model/run_multi.py fit --taxa lob,pur                  # two taxa only
"""
import argparse, hashlib, json, sys, time
import os
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import run as single                      # sets the host device count and 64-bit mode before JAX starts
from run import write_retry, attach_counts, TRUTHS, CPUS, USES
import jax
import numpyro
from numpyro.infer import MCMC, NUTS, init_to_uniform
from data_multi import build_multi, TAXA, EDGES, CONFIG
from data_mass import build_mass, find_beside
from data_canopy import attach_canopy
from model_multi import model, basis_row
import model_multi as mm
import jax.numpy as jnp
from scipy import stats
from count_holdout import partition as partition_count_holdout, draws as count_holdout_draws, summarize as summarize_count_holdout

SITES = ["count_phi_slope_mu", "count_phi_slope_tau", "count_empty_intercept", "count_empty_slope", "c_det_pix", "c_quarter_p", "c_quarter", "c_det0", "c_det_slope", "c_sd", "c_sigma_det_poly", "c_z_det_poly", "count_zero_intercept", "count_zero_slope", "count_phi_slope", "sigma_cluster", "sigma_trend", "mu_pretrend", "sigma_pretrend", "pretrend", "E10_mass", "E10_biomass", "m_g_knots", "m_rho", "m_sigma_process", "m_sigma_region_year", "m_sigma_drift", "m_sigma_drift_region",
         "m_sigma_station", "m_shape", "m_sd_log", "m_skew", "m_sigma_cluster", "m_sigma_group", "m_eps_contrast", "m_tau_D", "m_mu_lambda", "m_sigma_lambda", "m_sigma_curve", "m_zone", "m_theta",
         "E10_direct", "E10_total", "g_knots", "rho", "sigma_process", "sigma_region_year", "sigma_drift", "sigma_drift_region",
         "E10_mpa", "E10_mass_mpa", "E10_biomass_mpa",
         "sigma_visit", "sigma_visit_zero", "sigma_cell", "sigma_cell_zero", "sigma_b", "inv_sqrt_phi", "tau_D", "tau_L", "sigma_shock", "mu_lambda", "sigma_lambda", "sigma_curve"]

# Simulation truths. Direct response increments per knot interval (0-4, 4-8, 8-12, 12-16, 16-20 years).
SIM_TRUTH = {"lob": "lobster", "shp": "lobster", "pur": "urchin", "red": "urchin", "kelp": "urchin"}
SIM_DIRECT = {"lob": [1.0, 0.7, 0.45, 0.4, 0.4], "shp": [0.1, 0.1, 0.05, 0.0, 0.0], "pur": [-0.15, -0.35, -0.30, -0.10, 0.0],
              "red": [-0.10, -0.10, -0.10, -0.10, -0.10], "kelp": [0.3, 0.3, 0.2, 0.0, 0.0]}
SIM_BETA = {"paths": {("pur", "lob"): -0.30, ("pur", "shp"): -0.20, ("red", "lob"): -0.20, ("red", "shp"): -0.10,
                      ("kelp", "pur"): -0.30, ("kelp", "red"): -0.15},
            "nopaths": {},
            # no paths, but a local driver shared by taxa at a station (tests whether a common cause fakes a path)
            "confounded": {}}
SIM_DRIFT = dict(sigma_drift=0.10, sigma_drift_region=0.10)
FLUCT = {}      # simulated station-level density fluctuation per taxon (for the coupled mass scenario)


def simulate(data, edges, scenario, seed, lag=1, direct=True, common_sd=0.0, station_trend_sd=0.0, cluster_trend_sd=0.0, pretrend=(0.0, 0.0), strict_null=False, sim_count_obs="nb", hurdle_nuis=None):
    """Independent NumPy simulator of the linked model on the real survey designs.
    common_sd > 0 adds a station-level AR(1) driver shared by every taxon (enters each taxon's log density with a
    loading 1); the fitted model has no such term. strict_null removes all protection response terms, including
    reserve-level deviations and the shared after-year shock, while retaining siting and other site histories.
    For a true zero, use it with scenario=nopaths or confounded."""
    if strict_null and scenario == "paths":
        raise ValueError("strict-null requires a scenario with no protection-carrying paths")
    rng = np.random.default_rng(seed)
    betas = SIM_BETA[scenario]; dev, truth = {}, {}
    all_st = sorted({s for D in data.values() for s in D["stations"]})
    y0 = min(int(D["years"][0]) for D in data.values()); y1 = max(int(D["years"][-1]) for D in data.values())
    common = np.zeros((y1 - y0 + 1, len(all_st)))
    if common_sd > 0:
        r = 0.9; common[0] = rng.normal(0, common_sd, len(all_st))
        for t in range(1, len(common)):
            common[t] = r * common[t - 1] + common_sd * np.sqrt(1 - r ** 2) * rng.normal(size=len(all_st))
    c_ix = {s: i for i, s in enumerate(all_st)}
    ys = {}
    for g, D in data.items():
        tr = TRUTHS[SIM_TRUTH[g]]
        S, M, R, T = len(D["stations"]), len(D["mpas"]), len(D["regions"]), len(D["years"])
        inc = np.array(SIM_DIRECT[g], dtype=float) * (0.0 if strict_null else 1.0 if direct else 0.0)
        lam = np.where(D["mpa_ba"] == 1, tr["mu_lambda"] + tr["sigma_lambda"] * rng.normal(size=M), rng.normal(0, 1.0, size=M))
        b = D["log_mean_density"] + tr["level"] + tr["sigma_b"] * rng.normal(size=S) + D["st_prot"] * lam[D["st_mpa"]]
        gam = tr["sigma_region_year"] * rng.normal(size=(R, T))
        a = np.cumsum(SIM_DRIFT["sigma_drift"] * rng.normal(size=T)); gam = gam + (a - a.mean())[None, :]
        br = np.cumsum(SIM_DRIFT["sigma_drift_region"] * rng.normal(size=(R, T)), axis=1); gam = gam + br - br.mean(1, keepdims=True)
        delta = np.zeros((T, S)); delta[0] = rng.normal(0, tr["sigma_process"] / np.sqrt(1 - tr["rho"] ** 2), size=S)
        for t in range(1, T):
            delta[t] = tr["rho"] * delta[t - 1] + tr["sigma_process"] * rng.normal(size=S)
        Dm = np.zeros(M) if strict_null else tr["tau_D"] * rng.normal(size=M)
        Lm = np.zeros(M) if strict_null else tr["tau_L"] * rng.normal(size=M)
        omega = np.zeros(T) if strict_null else tr["sigma_shock"] * rng.normal(size=T)
        m = D["st_mpa"]
        F = D["grid_after"] * (D["grid_B"] @ inc + Lm[m][None, :] + Dm[m][None, :] * D["grid_age"] / 10.0 + omega[:, None])
        path = np.zeros((T, S))
        for k, j, lk in edges:
            if k == g:
                path += betas.get((k, j), 0.0) * lk["valid"] * dev[j][lk["src_t"]][:, lk["src_s"]]
        cm = common[int(D["years"][0]) - y0: int(D["years"][0]) - y0 + T][:, [c_ix[s] for s in D["stations"]]]
        # heterogeneity the recommended structure has no term for (tests of the v3 structure options)
        yrs = np.asarray(D["years"], dtype=float)
        st_tr = station_trend_sd * rng.normal(size=S)[None, :] * ((yrs - yrs.mean()) / 10.0)[:, None]
        chi = np.cumsum(cluster_trend_sd * rng.normal(size=(M, T)), axis=1); chi = chi - chi.mean(1, keepdims=True)
        w = D.get("st_cluster_weights", np.eye(M)[D["st_mpa"]])
        chi = chi.T @ w.T
        # differential linear trend at protected stations of before-and-after MPAs (mean, SD across MPAs; per decade)
        pre = (pretrend[0] + pretrend[1] * rng.normal(size=M))[D["st_mpa"]][None, :] * D["grid_rel"] if any(pretrend) else 0.0
        d = b[None, :] + delta + F + path + cm + st_tr + chi + pre
        n = D["span"].sum(0)
        dev[g] = D["span"] * (d - (D["span"] * d).sum(0) / np.where(n > 0, n, 1.0))
        lv = b[None, :] + delta
        FLUCT[g] = D["span"] * (lv - (D["span"] * lv).sum(0) / np.where(n > 0, n, 1.0))
        nu = (0.0 if D.get("station_year") else tr["sigma_visit"]) * rng.normal(size=len(D["visit_prog"]))   # R10: no visit term for station-year totals
        eta = d[D["t"], D["s"]] + gam[D["st_region"][D["s"]], D["t"]] + nu[D["v"]] + np.array(tr["zeta"])[D["zone"]]
        mu = np.exp(eta + D["log_area"])[D["unit_cell"]]; phi = 1.0 / tr["inv_sqrt_phi"] ** 2
        if hurdle_nuis is not None:
            # R31 (5 Dec): station-year urchin totals from the fitted hurdle family; nuisance from a cleared fit
            from hurdle_simulation import sample_general, level_shift
            assert D.get("station_year") and len(data) == 1
            _y = np.asarray(D["y"])    # centring constant as attach_counts computes it, from the real totals the source fit saw
            nz = dict(hurdle_nuis, center=np.array([np.log1p(np.median(_y[D["unit_prog"] == pi])) if (D["unit_prog"] == pi).any() else 0.0 for pi in range(len(D["programs"]))]))
            lmu = (eta + D["log_area"])[D["unit_cell"]]
            shift = level_shift(lmu, D["unit_prog"], nz, float((np.asarray(D["y"]) == 0).mean()))
            ys[g] = sample_general(np.exp(lmu + shift), D["unit_prog"], rng, nz)
        elif sim_count_obs == "hurdle":
            from hurdle_simulation import KELP, sample_count
            assert g == "kelp" and list(D["programs"]) == ["KFM", "LTER", "PISCO"]
            ys[g] = sample_count(mu, D["unit_prog"], rng, KELP)
        else:
            ys[g] = rng.negative_binomial(phi, phi / (phi + mu))
        truth[g] = dict(inc=inc.tolist(), zero_fraction=float((ys[g] == 0).mean()), sim_count_obs="hurdle_fit" if hurdle_nuis is not None else sim_count_obs)
        if hurdle_nuis is not None:
            by = {}
            for pi, pn in enumerate(D["programs"]):
                k = D["unit_prog"] == pi
                if k.any():
                    zs, zo = ys[g][k], np.asarray(D["y"])[k]
                    st = lambda z: dict(zero_share=float((z == 0).mean()), positive_median=float(np.median(z[z > 0])) if (z > 0).any() else None, q99=float(np.quantile(z, .99)))
                    by[pn] = dict(simulated=st(zs), observed=st(zo))
            truth[g].update(level_shift=float(shift), hurdle_nuisance={k: (np.asarray(v).tolist() if v is not None else None) for k, v in hurdle_nuis.items()}, source_check=by)
        if sim_count_obs == "hurdle":
            by_program = {}
            for pi, name in enumerate(D["programs"]):
                z = ys[g][D["unit_prog"] == pi]
                assert len(z)
                by_program[name] = dict(zero_share=float((z == 0).mean()),
                                        q99_count=float(np.quantile(z, .99)))
            truth[g]["sim_count_by_program"] = by_program
    # true direct and total effects at ten years
    def tot(g, age):
        return float(basis_row(age) @ np.array(truth[g]["inc"])
                     + sum(betas.get((k, j), 0.0) * tot(j, max(age - lag, 0.0)) for k, j, _ in edges if k == g))
    for g in data:
        truth[g].update(E10_direct=float(basis_row(10.0) @ np.array(truth[g]["inc"])), E10_total=tot(g, 10.0))
    truth["beta"] = [betas.get((k, j), 0.0) for k, j, _ in edges]
    truth["common_sd"] = common_sd
    truth["station_trend_sd"] = station_trend_sd; truth["cluster_trend_sd"] = cluster_trend_sd; truth["pretrend"] = list(pretrend)
    truth["strict_null"] = bool(strict_null)
    return ys, truth


# Simulation truths for the canopy response: nuisance values rounded from the first fit to the real spring data
# (2026-11-12), so that the calibration test is as hard as the real problem; the protection curve is chosen, not fitted.
SIM_CANOPY = dict(inc=[0.30, 0.20, 0.10, 0.0, 0.0], sigma_b=0.8, mu_lambda=0.1, sigma_lambda=0.3, sigma_region_year=0.9, rho=0.55, sigma_process=0.9,
                  tau_D=0.5, sigma_shock=0.2, quarter=0.5, det0=4.5, det_slope=1.0, sd=1.0)


def simulate_canopy(D, seed, null=False, pretrend=(0.0, 0.0), two_part=False):
    """Independent NumPy simulator of the canopy response on the real polygon-quarter design (same generative steps as
    observe_canopy and latent, written separately). null=True: no protection effect."""
    rng = np.random.default_rng(seed); tr = SIM_CANOPY
    S, M, R, T = len(D["stations"]), len(D["mpas"]), len(D["regions"]), len(D["years"])
    inc = np.array(tr["inc"]) * (0.0 if null else 1.0)
    lam = tr["mu_lambda"] + tr["sigma_lambda"] * rng.normal(size=M)
    b = D["log_mean_density"] + tr["sigma_b"] * rng.normal(size=S) + D["st_prot"] * lam[D["st_mpa"]]
    gam = tr["sigma_region_year"] * rng.normal(size=(R, T))
    a_ = np.cumsum(SIM_DRIFT["sigma_drift"] * rng.normal(size=T)); gam = gam + (a_ - a_.mean())[None, :]
    br = np.cumsum(SIM_DRIFT["sigma_drift_region"] * rng.normal(size=(R, T)), axis=1); gam = gam + br - br.mean(1, keepdims=True)
    delta = np.zeros((T, S)); delta[0] = rng.normal(0, tr["sigma_process"] / np.sqrt(1 - tr["rho"] ** 2), size=S)
    for t in range(1, T):
        delta[t] = tr["rho"] * delta[t - 1] + tr["sigma_process"] * rng.normal(size=S)
    Dm = tr["tau_D"] * rng.normal(size=M) * (0.0 if null else 1.0); omega = tr["sigma_shock"] * rng.normal(size=T) * (0.0 if null else 1.0)
    m = D["st_mpa"]
    F = D["grid_after"] * (D["grid_B"] @ inc + Dm[m][None, :] * D["grid_age"] / 10.0 + omega[:, None])
    pre = (pretrend[0] + pretrend[1] * rng.normal(size=M))[m][None, :] * D["grid_rel"] if any(pretrend) else 0.0
    eta = b[None, :] + delta + F + pre + gam[D["st_region"]].T
    kq = tr["quarter"] * rng.normal(size=len(D["quarters"])); kq = kq - kq.mean()
    mu = eta[D["c_t"], D["c_s"]] + kq[D["c_q"]]
    e10 = float(basis_row(10.0) @ inc)
    if two_part:
        # presence field: same structure, drawn independently; protection effect on presence at half the amount truth
        inc_p = 0.5 * inc
        lam_p = tr["mu_lambda"] + tr["sigma_lambda"] * rng.normal(size=M)
        b_p = D["log_mean_density"] + tr["sigma_b"] * rng.normal(size=S) + D["st_prot"] * lam_p[D["st_mpa"]]
        gp = tr["sigma_region_year"] * rng.normal(size=(R, T))
        dp = np.zeros((T, S)); dp[0] = rng.normal(0, tr["sigma_process"] / np.sqrt(1 - tr["rho"] ** 2), size=S)
        for t in range(1, T):
            dp[t] = tr["rho"] * dp[t - 1] + tr["sigma_process"] * rng.normal(size=S)
        Fp = D["grid_after"] * (D["grid_B"] @ inc_p)
        kp = tr["quarter"] * rng.normal(size=len(D["quarters"])); kp = kp - kp.mean()
        psi = (b_p[None, :] + dp + Fp + gp[D["st_region"]].T)[D["c_t"], D["c_s"]] + kp[D["c_q"]]
    else:
        psi = mu
    p = 1.0 / (1.0 + np.exp(-(tr["det0"] + tr["det_slope"] * (psi + D["c_logpix"] - D["c_centre"]))))
    y = np.where(rng.random(len(mu)) < p, np.exp(mu + tr["sd"] * rng.standard_t(5, size=len(mu))), 0.0)
    out = dict(inc=inc.tolist(), E10_direct=e10, E10_total=e10, zero_fraction=float((y == 0).mean()), pretrend=list(pretrend))
    if two_part:
        e10p = float(basis_row(10.0) @ inc_p)
        out["presence"] = dict(inc=inc_p.tolist(), E10_direct=e10p, E10_total=e10p)
    return y, out


SIM_MASS = {"lob": [0.10, 0.08, 0.04, 0.0, 0.0], "shp": [0.08, 0.06, 0.02, 0.0, 0.0], "pur": [-0.05, -0.05, 0.0, 0.0, 0.0],
            "red": [0.05, 0.05, 0.04, 0.0, 0.0], "kelp": [0.0, 0.0, 0.0, 0.0, 0.0]}
MASS_TRUTH = dict(shape=1.5, sigma_station=0.4, mu_lambda=0.1, sigma_lambda=0.2, sigma_region_year=0.10, sigma_drift=0.04,
                  sigma_drift_region=0.04, rho=0.7, sigma_process=0.2, tau_D=0.2, zone=[0.0, 0.05, 0.10, 0.15],
                  sd_log=0.6, sigma_group=0.15, skew=-2.0)   # skew: skewnorm_ind truth (plan 23 Nov R6); before it: individual log-SD and group effect for mass_obs="lognormal_ind"


MASS_SCENARIOS = ["std", "null", "trend", "bimodal", "visitnoise", "coupled"]


def simulate_mass(mass, truth, seed, scenario="std", obs="gamma"):
    """Simulate group mean masses on the real measurement design at known values.
    std: from the fitted mass model. null: same with no protection effect on mass.
    trend: no protection effect, but a secular trend in mean mass shared by protected and reference stations
        (+2% a year, regions differing by SD 1% a year).
    Scenarios that break an assumption of the fitted model (protection effect as in std):
    bimodal: individual masses come from two cohorts (40% small, 60% about 4.5 times heavier) instead of a Gamma;
    visitnoise: every group's mean carries extra multiplicative noise (SD 0.25 on the log scale), as if the animals
        measured on a visit were not a random sample of the station;
    coupled: mean mass falls when that station's density is above its usual level (coefficient -0.3), as with a
        recruitment pulse; the fitted model treats density and mass as independent."""
    rng = np.random.default_rng(seed + 7919); tr = MASS_TRUTH; out = {}
    for g, M in mass.items():
        if M is None:
            out[g] = None; continue
        S, Mn = len(M["mass_stations"]), len(M["mpa_ba"]); T = M["span"].shape[0]; R = int(M["st_region"].max()) + 1
        inc = np.array(SIM_MASS[g], dtype=float) * (0.0 if scenario in ("null", "trend") else 1.0)
        lam = np.where(M["mpa_ba"] == 1, tr["mu_lambda"] + tr["sigma_lambda"] * rng.normal(size=Mn), rng.normal(0, 0.3, size=Mn))
        c = M["log_mean_mass"] + tr["sigma_station"] * rng.normal(size=S) + M["st_prot"] * lam[M["st_mpa"]]
        gam = tr["sigma_region_year"] * rng.normal(size=(R, T))
        al = np.cumsum(tr["sigma_drift"] * rng.normal(size=T)); br = np.cumsum(tr["sigma_drift_region"] * rng.normal(size=(R, T)), axis=1)
        gam = gam + (al - al.mean())[None, :] + br - br.mean(1, keepdims=True)
        if scenario == "trend":
            gam = gam + (0.02 + 0.01 * rng.normal(size=R))[:, None] * (np.arange(T) - (T - 1) / 2)[None, :]
        e = np.zeros((T, S)); e[0] = rng.normal(0, tr["sigma_process"] / np.sqrt(1 - tr["rho"] ** 2), size=S)
        for t in range(1, T):
            e[t] = tr["rho"] * e[t - 1] + tr["sigma_process"] * rng.normal(size=S)
        Dm = tr["tau_D"] * rng.normal(size=Mn)
        logM = c[None, :] + gam[M["st_region"]].T + e + M["grid_after"] * (M["grid_B"] @ inc + Dm[M["st_mpa"]][None, :] * M["grid_age"] / 10.0)
        if scenario == "coupled":
            logM = logM - 0.3 * FLUCT[g][:, M["dens_index"]]

        def draw(t_ix, s_ix, zone, n):
            mean = np.exp(logM[t_ix, s_ix] + np.array(tr["zone"])[zone])
            if scenario == "bimodal" and obs not in ("lognormal_ind", "lognormal_trc", "skewnorm_ind"):   # these draw their own two cohorts below
                sd = 0.3; mu = np.array([0.0, 1.5]); pr = np.array([0.4, 0.6]); norm = float(pr @ np.exp(mu + sd ** 2 / 2))
                y = np.empty(len(n))
                for i, k in enumerate(n.astype(int)):
                    comp = rng.random(k) < pr[1]
                    y[i] = np.exp(mu[comp.astype(int)] + sd * rng.normal(size=k)).mean() * mean[i] / norm
                return y
            if obs == "skewnorm_ind":
                # Plan 23 Nov R6: individuals skew-normal on log mass (shape tr["skew"]) with the location set so the
                # group's arithmetic mean is gm; bimodal draws the same two lognormal cohorts as attempts 1-2. Log
                # masses are rounded to 1e-3 so the individual records are compact, as the real data (mm sizes) are;
                # every statistic is computed from the rounded values.
                gm = mean * np.exp(tr["sigma_group"] * rng.normal(size=len(n)))
                k_ = np.maximum(np.round(n), 1).astype(int)
                if scenario == "bimodal":
                    xs = [np.log(gm[i]) - tr["sd_log"] ** 2 / 2 + tr["sd_log"] * rng.normal(size=k) for i, k in enumerate(k_)]
                    xs = [x + np.where(rng.random(len(x)) < 0.6, 1.5, 0.0) - np.log(0.4 + 0.6 * np.exp(1.5)) for x in xs]
                else:
                    xi = np.asarray(mm.skn_location(jnp.asarray(np.log(gm)), jnp.asarray(tr["sd_log"]), jnp.asarray(tr["skew"])))
                    xs = [xi[i] + tr["sd_log"] * stats.skewnorm.rvs(tr["skew"], size=k, random_state=rng) for i, k in enumerate(k_)]
                if scenario == "visitnoise":
                    f = rng.normal(-0.25 ** 2 / 2, 0.25, size=len(xs)); xs = [x + f[i] for i, x in enumerate(xs)]
                xs = [np.round(x, 3) for x in xs]
                y = np.array([np.exp(x).mean() for x in xs]); sl = np.array([x.sum() for x in xs]); sl2 = np.array([(x ** 2).sum() for x in xs])
                ind_stats.append((sl, sl2, xs))
                return np.maximum(y, 1e-9)
            if obs in ("lognormal_ind", "lognormal_trc"):
                # individual lognormal masses around a group mean carrying its own group effect; the sufficient
                # statistics are returned through ind_stats for groups the real data hold as individuals.
                # lognormal_trc (std, null, trend, visitnoise, coupled): individuals are drawn truncated above at the
                # program's bound, with the location solved so the group's arithmetic mean is gm
                gm = mean * np.exp(tr["sigma_group"] * rng.normal(size=len(n)))
                y = np.empty(len(n)); sl = np.empty(len(n)); sl2 = np.empty(len(n))
                if obs == "lognormal_trc":
                    Ug = np.asarray(M["trunc_U"])[np.asarray(M["st_prog"])[s_ix]]
                    Lg = np.minimum(np.log(gm), Ug - 0.05)
                    mug = np.asarray(mm.trunc_location(jnp.asarray(Lg), jnp.asarray(np.full(len(n), tr["sd_log"])), jnp.asarray(Ug))[0])
                for i, k in enumerate(np.maximum(np.round(n), 1).astype(int)):
                    if obs == "lognormal_trc" and scenario != "bimodal":
                        bnd = (Ug[i] - mug[i]) / tr["sd_log"]
                        lx = mug[i] + tr["sd_log"] * stats.truncnorm.rvs(-np.inf, bnd, size=k, random_state=rng)
                    else:
                        lx = np.log(gm[i]) - tr["sd_log"] ** 2 / 2 + tr["sd_log"] * rng.normal(size=k)
                    if scenario == "bimodal":
                        comp = rng.random(k) < 0.6
                        lx = lx + np.where(comp, 1.5, 0.0) - np.log(0.4 + 0.6 * np.exp(1.5))
                    y[i] = np.exp(lx).mean(); sl[i] = lx.sum(); sl2[i] = (lx ** 2).sum()
                if scenario == "visitnoise":
                    f = rng.normal(-0.25 ** 2 / 2, 0.25, size=len(y)); y = y * np.exp(f)
                    sl2 = sl2 + 2 * f * sl + np.maximum(np.round(n), 1) * f ** 2; sl = sl + np.maximum(np.round(n), 1) * f
                ind_stats.append((sl, sl2))
                return np.maximum(y, 1e-9)
            conc = n * tr["shape"]
            y = rng.gamma(conc, mean / conc)
            if scenario == "visitnoise":
                y = y * np.exp(rng.normal(-0.25 ** 2 / 2, 0.25, size=len(y)))
            return np.maximum(y, 1e-9)

        ind_stats = []
        M2 = dict(M); M2["g_mean"] = draw(M["g_t"], M["g_s"], M["g_zone"], M["g_n"])
        if obs in ("lognormal_ind", "lognormal_trc"):
            M2["g_slog"], M2["g_slog2"] = ind_stats[0]
        if obs == "skewnorm_ind":
            M2["g_slog"], M2["g_slog2"], xs = ind_stats[0]
            ig, il, iw = [], [], []
            for i in np.flatnonzero(np.asarray(M["g_ind"]) > 0):
                u_, c_ = np.unique(xs[i], return_counts=True)
                ig.append(np.full(len(u_), i)); il.append(u_); iw.append(c_.astype(float))
            # taxa without individual groups (kelp: mean-only) get empty arrays; the skew factor is then zero
            M2["i_g"] = np.concatenate(ig).astype(int) if ig else np.zeros(0, int)
            M2["i_lm"] = np.concatenate(il) if il else np.zeros(0); M2["i_w"] = np.concatenate(iw) if iw else np.zeros(0)
        if "h_s" in M:
            M2["h_mean"] = draw(M["h_t"], M["h_s"], M["h_zone"], M["h_n"])
        out[g] = M2
        e10m = float(basis_row(10.0) @ inc)
        truth[g].update(E10_mass=e10m, E10_biomass=truth[g]["E10_total"] + e10m, mass_scenario=scenario)
    return out


def mass_checks(mc, data, edges, config, kw, n_draws, seed):
    """Predictive checks of the mass layer from one chain's draws (arrays; the parent process merges chains).
    Replicates every fitted group's mean mass from the posterior and compares summary statistics with the data;
    for held-out groups, counts how many replicates fall below the observed mean (their predictive rank)."""
    from numpyro.infer import Predictive
    mass = kw.get("mass") or {}
    tags = [g for g, M in mass.items() if M is not None]
    if not tags:
        return {}
    post = mc.get_samples(); n = len(next(iter(post.values()))); idx = np.linspace(0, n - 1, min(n_draws, n)).astype(int)
    thin = {k: v[idx] for k, v in post.items()}
    sites = [f"{g}:m_mu_groups" for g in tags] + [f"{g}:m_mu_holdout" for g in tags if "h_s" in mass[g]]
    pred = Predictive(model, posterior_samples=thin, return_sites=sites)(jax.random.PRNGKey(seed + 11), data, edges, config, **{**kw, "expose": True})
    rng = np.random.default_rng(seed + 13); out = {}
    for g in tags:
        M = mass[g]; mu = np.asarray(pred[f"{g}:m_mu_groups"]); mobs = kw.get("mass_obs", "gamma")
        logn = mobs in ("lognormal", "lognormal_ind", "lognormal_trc", "skewnorm_ind")
        k = np.asarray(thin[f"{g}:m_sd_log" if logn else f"{g}:m_shape"])
        tau_g = np.asarray(thin[f"{g}:m_sigma_group"]) if mobs in ("lognormal_ind", "lognormal_trc", "skewnorm_ind") else None
        skw = np.asarray(thin[f"{g}:m_skew"]) if mobs == "skewnorm_ind" else None

        def draw(mu_, n_, prog_, floor_, cell_=None):   # replicate group means from the fitted observation model
            if mobs == "skewnorm_ind":
                # plan 23 Nov R6: as lognormal_trc (fresh centred group effects, mean of n individuals as a lognormal
                # matched on mean and variance), with the skew-normal relative variance and no truncation
                ep = tau_g[:, prog_] * rng.normal(size=mu_.shape)
                if cell_ is not None:
                    for cc in np.unique(cell_):
                        kk = cell_ == cc
                        ep[:, kk] -= (ep[:, kk] * n_[None, kk]).sum(1, keepdims=True) / n_[kk].sum()
                L_ = np.log(mu_) + ep
                rv = np.asarray(mm.skn_rel_var(jnp.asarray(k[:, prog_]), jnp.asarray(skw[:, prog_])))
                s2 = np.log1p(rv / n_[None, :])
                return np.exp(L_ - 0.5 * s2 + np.sqrt(s2) * rng.normal(size=mu_.shape))
            if mobs == "lognormal_trc":
                # fresh group effects, centred within station x period cells for fitted groups (as in the model), then
                # the mean of n truncated-lognormal individuals as a lognormal matched on mean and variance
                ep = tau_g[:, prog_] * rng.normal(size=mu_.shape)
                if cell_ is not None:
                    for cc in np.unique(cell_):
                        kk = cell_ == cc
                        ep[:, kk] -= (ep[:, kk] * n_[None, kk]).sum(1, keepdims=True) / n_[kk].sum()
                U_ = np.asarray(M["trunc_U"])[prog_][None, :]; s_ = k[:, prog_]
                L_ = np.minimum(np.log(mu_) + ep, U_ - 0.05)
                m_, a_ = mm.trunc_location(jnp.asarray(L_), jnp.asarray(s_), jnp.asarray(U_))
                rv = np.asarray(mm.trunc_rel_var(jnp.asarray(L_), m_, jnp.asarray(s_), a_))
                s2 = np.log1p(rv / n_[None, :])
                return np.exp(L_ - 0.5 * s2 + np.sqrt(s2) * rng.normal(size=mu_.shape))
            if tau_g is not None:
                # fresh group effects for every replicate (new sets of measured animals), then the mean of n
                # individuals by Fenton-Wilkinson (exact for n = 1)
                mu_ = mu_ * np.exp(tau_g[:, prog_] * rng.normal(size=mu_.shape))
            if logn:
                s2 = np.log1p(np.expm1(k[:, prog_] ** 2) / n_[None, :])
                return np.exp(np.log(mu_) - 0.5 * s2 + np.sqrt(s2) * rng.normal(size=mu_.shape))
            c_ = n_[None, :] * k[:, prog_]
            shift = floor_[None, :] if kw.get("mass_obs") == "gamma_floor" else 0.0
            return shift + np.maximum(rng.gamma(c_, np.maximum(mu_ - shift, 1e-6) / c_), 1e-12)
        progs = sorted(set(M["g_prog"].tolist())); w = M["g_n"]; prot = M["g_prot"] > 0; post_ = M["g_post"] > 0; age = M["g_age"]

        size_strata = [(pi, label, (M["g_prog"] == pi) & mask)
                       for pi in progs
                       for label, mask in (("n1", w == 1), ("n2to9", (w >= 2) & (w < 10)), ("n10plus", w >= 10))
                       if ((M["g_prog"] == pi) & mask).sum() >= 20]

        def stats(y):
            ly = np.log(y); o = []
            for p_ in progs:
                m = M["g_prog"] == p_
                o += [ly[m].std(), np.quantile(ly[m], .05), np.quantile(ly[m], .95)]
            for _, _, m in size_strata:
                o += [ly[m].std(), np.quantile(ly[m], .05), np.quantile(ly[m], .95)]
            def lr(mask):
                a_, b_ = mask & prot, mask & ~prot
                if a_.sum() == 0 or b_.sum() == 0:
                    return np.nan
                return np.average(ly[a_], weights=w[a_]) - np.average(ly[b_], weights=w[b_])
            o += [lr(post_) - lr(~post_), lr(age >= 10) - lr((age >= 0) & (age <= 5))]
            return o
        names = ([f"{s_}|prog{p_}" for p_ in progs for s_ in ("sd_log", "q05_log", "q95_log")]
                 + [f"{s_}_{label}|prog{pi}" for pi, label, _ in size_strata for s_ in ("sd_log", "q05_log", "q95_log")]
                 + ["contrast_after_minus_before", "contrast_age10plus_minus_age0to5"])
        yrep = draw(mu, w, M["g_prog"], M["g_floor"], M.get("g_cell"))
        reps = np.array([stats(yrep[d]) for d in range(len(idx))])
        out[f"{g}|names"] = np.array(names); out[f"{g}|obs"] = np.array(stats(M["g_mean"])); out[f"{g}|reps"] = reps
        if "h_s" in M:
            mh = np.asarray(pred[f"{g}:m_mu_holdout"])
            yh = draw(mh, M["h_n"], M["h_prog"], M["h_floor"])
            out[f"{g}|h_below"] = (yh < M["h_mean"][None, :]).sum(0).astype(float); out[f"{g}|h_draws"] = np.array([float(len(idx))])
            out[f"{g}|h_prog"] = M["h_prog"].astype(float)
    return out


def heap_round(y, logit, prog, rng, lo=20):
    """Round replicated counts of at least lo to the nearest 5 or 10 with the fitted per-program shares
    (count_obs="hurdle_cell_heap"). y: draws x units; logit: draws x programs x 2."""
    lg = np.concatenate([np.zeros(logit.shape[:2] + (1,)), logit], axis=2)
    pi = np.exp(lg - lg.max(2, keepdims=True)); pi /= pi.sum(2, keepdims=True)
    pi = pi[:, prog, :]                                   # draws x units x 3
    u = rng.random(y.shape)
    r5 = 5 * np.floor(y / 5 + 0.5); r10 = 10 * np.floor(y / 10 + 0.5)
    out = np.where(u < pi[..., 0], y, np.where(u < pi[..., 0] + pi[..., 1], r5, r10))
    return np.where(y >= lo, out, y)


def count_checks(mc, data, edges, config, kw, n_draws, seed):
    """Replicate empty units, upper tails and mixed visits from the fitted count likelihood."""
    from numpyro.infer import Predictive
    from scipy.special import expit
    from scipy.stats import nbinom
    tags = [g for g, D in data.items() if not D.get("canopy")]
    if not tags:
        return {}
    post = mc.get_samples(); n = len(next(iter(post.values())))
    idx = np.linspace(0, n - 1, min(n_draws, n)).astype(int)
    thin = {k: v[idx] for k, v in post.items()}
    sites = [f"{g}:count_mean" for g in tags]
    if kw.get("count_obs") == "hurdle_varyphi":
        sites += [f"{g}:count_phi" for g in tags]
    cellfx = kw.get("count_obs") in ("hurdle_cell", "hurdle_cell_heap", "hurdle_cell_varyphi")
    if cellfx:
        sites += [f"{g}:count_mean_nocell" for g in tags]
    occ = kw.get("count_obs") in ("hurdle_occ", "hurdle_occ_heap")
    if occ:
        sites += [f"{g}:count_empty_logit" for g in tags]
    pred = Predictive(model, posterior_samples=thin, return_sites=sites)(
        jax.random.PRNGKey(seed + 71), data, edges, config, **{**kw, "expose": True})
    rng = np.random.default_rng(seed + 73); out = {}
    for g in tags:
        D = data[g]; p = D["unit_prog"]; c = D["unit_cell"]
        # The source repeat-survey diagnostic groups units within a site,
        # date and depth zone. The model's visit effect spans all zones on a
        # date; grouping those zones here would inflate the mixed-visit rate.
        zone = np.asarray(D["zone"])[c]
        assert zone.min() >= 0 and zone.max() < 8
        _, first, v = np.unique(np.asarray(D["v"])[c] * 8 + zone, return_index=True, return_inverse=True)
        vp = p[first]
        if cellfx:
            # Mixed replication: the visit x zone effects are redrawn from their fitted scales for every replicate,
            # so a replicate is a new set of surveys rather than the same visits again. Reusing the posterior cell
            # effects would reproduce the observed clustering by construction and make the check trivial.
            vz = np.asarray(D["vz"], dtype=int); vzp = np.asarray(D["vz_prog"], dtype=int)
            sc = np.asarray(thin[f"{g}:sigma_cell"])[:, vzp]; s0c = np.asarray(thin[f"{g}:sigma_cell_zero"])[:, vzp]
            zc = rng.standard_normal(sc.shape); z0c = rng.standard_normal(sc.shape)
            mu = (np.asarray(pred[f"{g}:count_mean_nocell"]) * np.exp(sc * zc)[:, vz])[:, c]
            cell0 = (s0c * z0c)[:, vz][:, c]
        else:
            mu = np.asarray(pred[f"{g}:count_mean"])[:, c]
        if kw.get("count_obs") == "hurdle_cell_varyphi":
            # dispersion follows the replicate's own expected count (cell effects are redrawn), as in observe()
            inv = np.asarray(thin[f"{g}:inv_sqrt_phi"]); sl = np.asarray(thin[f"{g}:count_phi_slope"])
            cen = np.asarray(D["logcount_center"])[p]
            phi = (1.0 / np.clip(inv[:, p], 1e-4, None) ** 2) * np.exp(np.clip(sl[:, p] * (np.log1p(mu) - cen[None, :]), -8, 8))
        elif kw.get("count_obs") == "hurdle_varyphi":
            phi = np.asarray(pred[f"{g}:count_phi"])[:, c]
        else:
            inv = np.asarray(thin[f"{g}:inv_sqrt_phi"])
            phi = 1.0 / np.clip(inv[:, p], 1e-4, None) ** 2
        prob = phi / (phi + mu)
        if kw.get("count_obs", "nb") in ("hurdle", "hurdle_varyphi", "hurdle_visit", "hurdle_cell", "hurdle_cell_heap", "hurdle_occ", "hurdle_cell_varyphi", "hurdle_occ_heap"):
            a = np.asarray(thin[f"{g}:count_zero_intercept"])
            b = np.asarray(thin[f"{g}:count_zero_slope"])
            logit0 = a[:, p] - b[:, None] * np.log1p(mu)
            if kw.get("count_obs") == "hurdle_visit":
                s0 = np.asarray(thin[f"{g}:sigma_visit_zero"])[:, np.asarray(D["visit_prog"], dtype=int)]
                logit0 = logit0 + (s0 * np.asarray(thin[f"{g}:z_visit_zero"]))[:, np.asarray(D["v"], dtype=int)[c]]
            if cellfx:
                logit0 = logit0 + cell0
            p0 = expit(logit0)
            is_zero = rng.random(mu.shape) < p0
            if occ:   # a fresh empty/occupied state for every visit x zone in every replicate
                pe = expit(np.asarray(pred[f"{g}:count_empty_logit"]))
                is_zero = is_zero | (rng.random(pe.shape) < pe)[:, np.asarray(D["vz"], dtype=int)][:, c]
            nb0 = np.exp(phi * np.log(prob))
            q = np.minimum(nb0 + (1 - nb0) * rng.random(mu.shape), np.nextafter(1.0, 0.0))
            yrep = np.where(is_zero, 0, np.maximum(1, nbinom.ppf(q, phi, prob)))
            if kw.get("count_obs") in ("hurdle_cell_heap", "hurdle_occ_heap"):
                yrep = heap_round(yrep, np.asarray(thin[f"{g}:count_heap_logit"]), p, rng)
        else:
            yrep = rng.negative_binomial(phi, prob)
        yobs = np.asarray(D["y"])
        q90 = {pi: np.quantile(yobs[p == pi], .90) for pi in range(len(D["programs"]))}
        sy_ = bool(D.get("station_year"))   # plan 24 Nov R10: station-year totals have one observation per visit, so the
        # mixed-visit summary is replaced, as declared, by the median of the positive totals
        names = [f"{stat}|{src}" for src in D["programs"] for stat in ("zero_share", "q99_count", "positive_median" if sy_ else "mixed_visit_share")]

        def stats(y):
            vals = []
            for pi in range(len(D["programs"])):
                z = y[p == pi]
                ix = np.where(vp == pi)[0]
                nv = np.bincount(v, minlength=len(vp))
                nz = np.bincount(v, weights=(y == 0), minlength=len(vp))
                mx = np.zeros(len(vp)); np.maximum.at(mx, v, y)
                ok = ix[nv[ix] >= 2]
                mixed = (nz[ok] > 0) & (mx[ok] > q90[pi])
                if sy_:
                    pz = z[z > 0]
                    vals += [float((z == 0).mean()), float(np.quantile(z, .99)), float(np.median(pz)) if len(pz) else np.nan]
                else:
                    vals += [float((z == 0).mean()), float(np.quantile(z, .99)),
                             float(mixed.mean()) if len(ok) else np.nan]
            return vals
        out[f"{g}|c_names"] = np.array(names)
        out[f"{g}|c_obs"] = np.array(stats(yobs))
        out[f"{g}|c_reps"] = np.array([stats(y) for y in yrep])
        # Extended summaries (2026-11-16 audit). The nine above leave the body of the positive counts, whole-visit
        # emptiness and the protected/reference contrast itself unchecked, and a hurdle's free zero intercept makes
        # its zero-share check automatic. These are stored separately so the nine-summary record is unchanged.
        nv = np.bincount(v, minlength=len(vp)); multi = nv >= 2
        st = np.asarray(D["unit_station"], dtype=int); area = np.asarray(D["unit_area"], dtype=float)
        prot_u = np.asarray(D["st_prot"])[st] == 1
        after_u = np.asarray(D["unit_year"]) >= np.asarray(D["mpa_T"])[np.asarray(D["st_mpa"], dtype=int)[st]]
        xnames = [f"{stat}|{src}" for src in D["programs"]
                  for stat in ("singleton_share", "positive_median", "zero_and_positive_visit_share", "all_empty_visit_share")]
        xnames += ["log_ratio_after", "log_ratio_before", "log_ratio_change"]

        def extra(y):
            vals = []
            nz = np.bincount(v, weights=(y == 0), minlength=len(vp))
            for pi in range(len(D["programs"])):
                pos = y[(p == pi) & (y > 0)]
                ok = multi & (vp == pi)
                vals += [float((pos == 1).mean()) if len(pos) else np.nan, float(np.median(pos)) if len(pos) else np.nan,
                         float(((nz[ok] > 0) & (nz[ok] < nv[ok])).mean()) if ok.any() else np.nan,
                         float((nz[ok] == nv[ok]).mean()) if ok.any() else np.nan]
            dens = lambda m: (y[m].sum() + 0.5) / area[m].sum() if m.any() else np.nan
            la = np.log(dens(prot_u & after_u) / dens(~prot_u & after_u))
            lb = np.log(dens(prot_u & ~after_u) / dens(~prot_u & ~after_u))
            return vals + [float(la), float(lb), float(la - lb)]
        out[f"{g}|x_names"] = np.array(xnames)
        out[f"{g}|x_obs"] = np.array(extra(yobs))
        out[f"{g}|x_reps"] = np.array([extra(y) for y in yrep])
    return out


def merge_count_checks(parts):
    out = {}
    for g in sorted({k.split("|")[0] for k in parts[0] if k.endswith("|c_names")}):
        names = [str(x) for x in parts[0][f"{g}|c_names"]]
        obs = parts[0][f"{g}|c_obs"]
        reps = np.concatenate([p[f"{g}|c_reps"] for p in parts], 0)
        out[g] = {nm: dict(observed=round(float(obs[i]), 4), rep_q05=round(float(np.nanquantile(reps[:, i], .05)), 4),
                           rep_median=round(float(np.nanmedian(reps[:, i])), 4),
                           rep_q95=round(float(np.nanquantile(reps[:, i], .95)), 4)) for i, nm in enumerate(names)}
    return out


def merge_count_checks_extra(parts):
    """Extended count summaries with the predictive SD and tail share, so a miss has a size."""
    out = {}
    for g in sorted({k.split("|")[0] for k in parts[0] if k.endswith("|x_names")}):
        names = [str(x) for x in parts[0][f"{g}|x_names"]]
        obs = parts[0][f"{g}|x_obs"]
        reps = np.concatenate([p[f"{g}|x_reps"] for p in parts], 0)
        out[g] = {}
        for i, nm in enumerate(names):
            r = reps[:, i]
            if not np.isfinite(obs[i]) or not np.isfinite(r).any():
                continue
            out[g][nm] = dict(observed=round(float(obs[i]), 4), rep_q05=round(float(np.nanquantile(r, .05)), 4),
                              rep_median=round(float(np.nanmedian(r)), 4), rep_q95=round(float(np.nanquantile(r, .95)), 4),
                              rep_sd=round(float(np.nanstd(r)), 5), p_rep_ge_obs=round(float(np.nanmean(r >= obs[i])), 4),
                              replicates=int(np.isfinite(r).sum()))
    return out


def canopy_checks(mc, data, edges, config, kw, n_draws, seed):
    """Posterior predictive absence and positive-canopy checks on the original polygon-quarters."""
    from numpyro.infer import Predictive
    from scipy.special import expit
    tags = [g for g, D in data.items() if D.get("canopy")]
    if not tags:
        return {}
    post = mc.get_samples(); n = len(next(iter(post.values())))
    idx = np.linspace(0, n - 1, min(n_draws, n)).astype(int)
    thin = {k: v[idx] for k, v in post.items()}
    pred = Predictive(model, posterior_samples=thin, return_sites=[f"{g}:c_mu" for g in tags] +
                      [f"{g}:c_logit" for g in tags])(
        jax.random.PRNGKey(seed + 81), data, edges, config, **{**kw, "expose": True})
    rng = np.random.default_rng(seed + 83); out = {}
    for g in tags:
        D = data[g]; mu = np.asarray(pred[f"{g}:c_mu"])
        sd = np.asarray(thin[f"{g}:c_sd"])
        prob = expit(np.asarray(pred[f"{g}:c_logit"]))
        pos = rng.random(mu.shape) < prob
        logy = mu + sd[:, None] * rng.standard_t(5, size=mu.shape)
        prot = D["st_prot"][D["c_s"]] > 0
        post_ = D["years"][D["c_t"]] >= D["mpa_T"][D["st_mpa"][D["c_s"]]] + D["after_shift"]
        masks = {"all": np.ones(len(prot), dtype=bool)}
        for role, rm in (("protected", prot), ("reference", ~prot)):
            for period, pm in (("before", ~post_), ("after", post_)):
                masks[f"{role}_{period}"] = rm & pm
        for q in D["quarters"]:
            masks[f"quarter_{q}"] = np.asarray(D["quarters"])[D["c_q"]] == q
        names = [f"absent_share|{k}" for k in masks]
        positive_masks = {"all": masks["all"]}
        positive_masks.update({k: v for k, v in masks.items() if k.startswith("quarter_")})
        positive_masks.update({k: v for k, v in masks.items() if k.startswith(("protected_", "reference_"))})
        station_masks = {f"station_{s}": np.asarray(D["c_s"]) == s
                         for s in range(len(D["stations"]))}
        station_masks = {k: m for k, m in station_masks.items()
                         if np.count_nonzero((np.asarray(D["c_pos"]) > 0) & m) >= 20}
        positive_specs = [(k, m, stat) for k, m in positive_masks.items()
                          for stat in ("sd", "q05", "q50", "q95")]
        positive_specs += [(k, m, "q50") for k, m in station_masks.items()]
        names += [f"positive_log_{stat}|{k}" for k, _, stat in positive_specs]

        def stats(detected, ly):
            vals = [float((~detected[m]).mean()) if m.any() else np.nan for m in masks.values()]
            for _, m, stat in positive_specs:
                x = ly[detected & m]
                vals.append(float(np.std(x) if stat == "sd" else
                                  np.quantile(x, {"q05": .05, "q50": .5, "q95": .95}[stat]))
                            if len(x) else np.nan)
            return vals
        observed = D["c_pos"] > 0
        out[f"{g}|can_names"] = np.array(names)
        out[f"{g}|can_obs"] = np.array(stats(observed, D["c_logy"]))
        out[f"{g}|can_reps"] = np.array([stats(p, l) for p, l in zip(pos, logy)])
    return out


def merge_canopy_checks(parts):
    out = {}
    for g in sorted({k.split("|")[0] for k in parts[0] if k.endswith("|can_names")}):
        names = [str(x) for x in parts[0][f"{g}|can_names"]]
        obs = parts[0][f"{g}|can_obs"]
        reps = np.concatenate([p[f"{g}|can_reps"] for p in parts], 0)
        out[g] = {nm: dict(observed=round(float(obs[i]), 4), rep_q05=round(float(np.nanquantile(reps[:, i], .05)), 4),
                           rep_median=round(float(np.nanmedian(reps[:, i])), 4),
                           rep_q95=round(float(np.nanquantile(reps[:, i], .95)), 4)) for i, nm in enumerate(names)}
    return out


def level_bridge_checks(mc, data, edges, config, kw, n_draws, seed, uses_path, counterfactual=False, omit_stations=()):
    """Model expected inside/outside levels on each retained comparison's exact survey roster.

    A shared reference's expected physical count enters both comparison ratios,
    preserving their posterior dependence without duplicating its likelihood.
    """
    import pandas as pd
    from numpyro.infer import Predictive
    from level_bridge import design, levels

    tags = [g for g, D in data.items() if not D.get("canopy")]
    if not tags:
        return {}
    post = mc.get_samples(); n = len(next(iter(post.values())))
    idx = np.linspace(0, n - 1, min(n_draws, n)).astype(int)
    thin = {k: v[idx] for k, v in post.items()}
    pred = Predictive(model, posterior_samples=thin, return_sites=[f"{g}:count_expected" for g in tags])(
        jax.random.PRNGKey(seed + 91), data, edges, config, **{**kw, "expose": True})
    zero = (Predictive(model, posterior_samples=thin, return_sites=[f"{g}:count_expected" for g in tags])(
        jax.random.PRNGKey(seed + 92), data, edges, config,
        **{**kw, "expose": True, "counterfactual_zero": True}) if counterfactual else None)
    source = pd.read_parquet(uses_path)
    out = {}
    for g in tags:
        D = data[g]
        d = design(source, D["taxon"], omit_stations=omit_stations)
        assert np.array_equal(d["units"].unit_id.astype(str).to_numpy(), D["unit_id"]), (g, "physical-unit order changed")
        assert np.allclose(d["units"].area.to_numpy(), D["unit_area"]), (g, "unit area changed")
        unit_mu = np.asarray(pred[f"{g}:count_expected"])[:, D["unit_cell"]]
        histories, offset = levels(d, unit_mu)
        names = np.array([f"{mpa}|{src}" for mpa, src, _ in histories])
        values = np.stack([v for _, _, v in histories], axis=1)
        if counterfactual:
            zero_mu = np.asarray(zero[f"{g}:count_expected"])[:, D["unit_cell"]]
            cell = np.asarray(D["unit_cell"], dtype=int)
            unaffected = np.asarray(D["grid_after"])[np.asarray(D["t"])[cell], np.asarray(D["s"])[cell]] == 0
            assert np.allclose(unit_mu[:, unaffected], zero_mu[:, unaffected], atol=1e-5)
            zero_histories, zero_offset = levels(d, zero_mu)
            assert np.array_equal(names, np.array([f"{mpa}|{src}" for mpa, src, _ in zero_histories]))
            assert offset == zero_offset
            values -= np.stack([v for _, _, v in zero_histories], axis=1)
        assert np.isfinite(values).all()
        prefix = "eb" if counterfactual else "lb"
        out[f"{g}|{prefix}_names"] = names
        out[f"{g}|{prefix}_values"] = values
        out[f"{g}|{prefix}_offset"] = np.array([offset])
    return out


def merge_level_bridge(parts, prefix="lb", evidence=None):
    """evidence: {taxon: {MPA: 1 if it has matched before-protection years else 0}}; when given, the
    equal-history mean is also reported separately for before-after and post-only histories."""
    out = {}
    for g in sorted({k.split("|")[0] for k in parts[0] if k.endswith(f"|{prefix}_names")}):
        names = [str(x) for x in parts[0][f"{g}|{prefix}_names"]]
        assert all([str(x) for x in p[f"{g}|{prefix}_names"]] == names for p in parts)
        assert all(float(p[f"{g}|{prefix}_offset"][0]) == float(parts[0][f"{g}|{prefix}_offset"][0]) for p in parts)
        values = np.concatenate([p[f"{g}|{prefix}_values"] for p in parts], axis=0)
        assert values.shape[1] == len(names)
        pooled = values.mean(axis=1)
        interval = lambda x: dict(mean=round(float(x.mean()), 4), low=round(float(np.quantile(x, .05)), 4),
                                  high=round(float(np.quantile(x, .95)), 4))
        out[g] = dict(histories=len(names), posterior_draws=len(values),
                      offset=float(parts[0][f"{g}|{prefix}_offset"][0]),
                      equal_history_mean=interval(pooled),
                      per_history={name: interval(values[:, i]) for i, name in enumerate(names)})
        if evidence and g in evidence:
            flag = np.array([int(evidence[g][name.split("|")[0]]) for name in names])
            out[g]["by_evidence"] = {label: dict(histories=int(keep.sum()), **interval(values[:, keep].mean(axis=1)))
                                     for label, keep in (("before_after", flag == 1), ("post_only", flag == 0)) if keep.any()}
    return out


def merge_checks(parts, programs):
    """Combine per-chain predictive checks into the tables stored in the result file."""
    ppc, hold = {}, {}
    tags = sorted({k.split("|")[0] for k in parts[0] if k.endswith("|names")})
    for g in tags:
        names = [str(x) for x in parts[0][f"{g}|names"]]; obs = parts[0][f"{g}|obs"]; reps = np.concatenate([p[f"{g}|reps"] for p in parts], 0)
        ppc[g] = {}
        for i, nm in enumerate(names):
            if "|prog" in nm:
                st, pi = nm.split("|prog"); nm = f"{st}|{programs[g][int(pi)]}"
            r = reps[:, i]
            ppc[g][nm] = dict(observed=round(float(obs[i]), 4), rep_q05=round(float(np.nanquantile(r, .05)), 4), rep_median=round(float(np.nanmedian(r)), 4),
                              rep_q95=round(float(np.nanquantile(r, .95)), 4), p_rep_ge_obs=round(float(np.nanmean(r >= obs[i])), 3))
        if f"{g}|h_below" in parts[0]:
            pit = sum(p[f"{g}|h_below"] for p in parts) / sum(float(p[f"{g}|h_draws"][0]) for p in parts); hp = parts[0][f"{g}|h_prog"].astype(int)
            hold[g] = dict(n_groups=int(len(pit)), coverage90=round(float(((pit >= .05) & (pit <= .95)).mean()), 3), coverage50=round(float(((pit >= .25) & (pit <= .75)).mean()), 3),
                           mean_rank=round(float(pit.mean()), 3),
                           by_program={programs[g][int(q)]: dict(n=int((hp == q).sum()), coverage90=round(float(((pit[hp == q] >= .05) & (pit[hp == q] <= .95)).mean()), 3)) for q in sorted(set(hp.tolist()))})
    return ppc, hold



def _init_phi(site=None, sl=0.5, iv=0.4):
    """plan 26 Nov R21: fixed starting values for the count dispersion parameters; every other site as before."""
    if site["type"] == "sample" and not site["is_observed"]:
        nm = site["name"].split(":")[-1]
        if nm in ("count_phi_slope", "inv_sqrt_phi"):
            return jnp.full(site["fn"].shape(), sl if nm == "count_phi_slope" else iv)
        if nm in ("count_phi_slope_mu", "count_phi_slope_tau", "count_phi_slope_z"):     # plan 27 Nov R22
            return jnp.full(site["fn"].shape(), {"count_phi_slope_mu": sl, "count_phi_slope_tau": 0.1, "count_phi_slope_z": 0.0}[nm])
    return init_to_uniform(site, radius=0.5)

def fit(data, edges, ys, config, curve="rw", lag=1, beta_scale=0.5, paths=True, split=False, mass=None, warmup=600, samples=600, chains=4, seed=0,
        depth=10, accept=0.99, step0=0.01, thin=1, **common):
    data = {g: (attach_canopy if D.get("canopy") else attach_counts)(dict(D), ys[g]) for g, D in data.items()}
    kw = dict(curve=curve, lag=lag, beta_scale=beta_scale, paths=paths, split=split, mass=mass, **common)
    # plan 26 Nov R21: optional starting values for the count dispersion parameters (environment variable
    # MPA_INIT_PHI="slope,inv_sqrt_phi"); every other site starts as before. Unset, nothing changes.
    _ip = os.environ.get("MPA_INIT_PHI")
    if _ip:
        from functools import partial
        _sl, _iv = (float(x) for x in _ip.split(","))
        init = partial(_init_phi, sl=_sl, iv=_iv)     # NumPyro expects a functools.partial, like its own strategies
    else:
        init = init_to_uniform(radius=0.5)
    # plan 9 Dec R37: optional dense mass matrix for named blocks of sites (environment variable
    # MPA_DENSE_MASS="a,b,c;d,e"); sampler setting only, model and priors unchanged. Unset, nothing changes.
    _dm = os.environ.get("MPA_DENSE_MASS")
    dm = [tuple(s.strip() for s in blk.split(",") if s.strip()) for blk in _dm.split(";") if blk.strip()] if _dm else False
    if dm:      # every named site must be a latent site of this model, or the setting would silently do nothing
        from numpyro.infer.util import initialize_model
        _z = initialize_model(jax.random.PRNGKey(seed), model, init_strategy=init_to_uniform(radius=0.5),
                              model_args=(data, edges, config), model_kwargs=kw).param_info.z
        _bad = [s for blk in dm for s in blk if s not in _z]
        assert not _bad, f"MPA_DENSE_MASS names not latent sites: {_bad}; available: {sorted(_z)[:60]}"
        print("dense mass blocks:", dm, flush=True)
    kern = NUTS(model, init_strategy=init, target_accept_prob=accept, max_tree_depth=depth, step_size=step0, dense_mass=dm)
    mc = MCMC(kern, num_warmup=warmup, num_samples=samples, num_chains=chains, thinning=thin,
              chain_method="parallel" if CPUS > 1 else "sequential", progress_bar=False)
    t0 = time.time()
    mc.run(jax.random.PRNGKey(seed), data, edges, config, **kw,
           extra_fields=("diverging", "num_steps", "potential_energy", "adapt_state.step_size"))
    return mc, time.time() - t0, data, kw


def keep_sites(mc):
    """Sites worth keeping from one MCMC run, as arrays shaped (chains, draws, ...), plus sampler diagnostics."""
    grouped = mc.get_samples(group_by_chain=True)
    ex = mc.get_extra_fields(group_by_chain=True)
    keep = {k: np.asarray(v) for k, v in grouped.items()
            if k in ("beta", "beta_prot") or k.split(":")[-1] in SITES or k.split(":")[-1].startswith("E10_via") or k.split(":")[-1] == "increments"}
    extra = dict(diverging=np.asarray(ex["diverging"]), num_steps=np.asarray(ex["num_steps"]),
                 potential_energy=np.asarray(ex["potential_energy"]), step_size=np.asarray(ex["adapt_state.step_size"])[:, -1])
    return keep, extra


def summarize(keep, ex, edges, depth):
    from numpyro.diagnostics import summary
    s = summary({k: v for k, v in keep.items() if not k.endswith("increments")}, prob=0.9, group_by_chain=True)
    out = {}; worst, least = 1.0, np.inf; worst_site = None
    mw, ml = 1.0, np.inf
    for k, v in s.items():
        out[k] = {f: np.asarray(v[f]).round(4).tolist() for f in ("mean", "std", "5.0%", "95.0%", "n_eff", "r_hat")}
        r = float(np.nanmax(v["r_hat"]))
        if k.endswith("_mpa"):      # 7 Dec 2026: per-MPA outputs are diagnosed separately so the declared gates read the same sites as before
            mw = max(mw, r); ml = min(ml, float(np.nanmin(v["n_eff"]))); continue
        if r > worst:
            worst, worst_site = r, k
        least = min(least, float(np.nanmin(v["n_eff"])))
    out["worst_rhat"] = round(worst, 4); out["worst_rhat_site"] = worst_site; out["min_neff"] = round(least, 1)
    out["divergences"] = int(ex["diverging"].sum())
    if ml < np.inf:
        out["mpa_worst_rhat"] = round(mw, 4); out["mpa_min_neff"] = round(ml, 1)
    q = {}
    for k, v in keep.items():
        if k in ("beta", "beta_prot") or k.split(":")[-1].startswith("E10"):
            v2 = v.reshape(v.shape[0] * v.shape[1], -1)
            q[k] = dict(median=np.median(v2, 0).round(4).tolist(), q025=np.quantile(v2, .025, 0).round(4).tolist(),
                        q975=np.quantile(v2, .975, 0).round(4).tolist(), prob_negative=(v2 < 0).mean(0).round(4).tolist())
    out["intervals95"] = q
    out["edges"] = [f"{k}<-{j}" for k, j, _ in edges]
    pc = {k: v.reshape(v.shape[0], v.shape[1], -1).mean(1).round(3).tolist()
          for k, v in keep.items() if k in ("beta", "beta_prot") or k.split(":")[-1] in ("E10_total", "E10_direct", "sigma_process", "rho", "inv_sqrt_phi")}
    pc["potential_energy"] = ex["potential_energy"].mean(1).round(1).tolist()
    pc["step_size"] = ex["step_size"].round(5).tolist()
    pc["mean_leapfrog_steps"] = ex["num_steps"].mean(1).round(0).tolist()
    pc["fraction_at_tree_depth_ceiling"] = (ex["num_steps"] == 2 ** depth - 1).mean(1).round(4).tolist()
    pc["divergences"] = ex["diverging"].sum(1).tolist()
    out["per_chain"] = pc
    return out


def run_chains(a, data, edges, ys, config, opts):
    """One process per chain. Running the five-taxon model with NumPyro's parallel chains in one process leaks memory
    (about 3.4 MB per second per chain on 2026-11-11: 20 GB in 25 minutes with four chains; one chain alone does not
    leak). So each chain is a separate single-chain process with its own seed; this process waits and merges."""
    import subprocess, tempfile
    tmp = Path(tempfile.mkdtemp(prefix="mpa_multi_"))
    argv = [x for x in sys.argv[1:]]
    for flag in ("--cpus", "--chains"):
        if flag in argv:
            i = argv.index(flag); del argv[i:i + 2]
    procs = [subprocess.Popen([sys.executable, __file__] + argv + ["--chains", "1", "--worker", str(k), "--worker-dir", str(tmp)])
             for k in range(a.chains)]
    codes = [p.wait() for p in procs]
    if any(codes):
        raise SystemExit(f"chain processes failed: {codes}")
    parts = [np.load(tmp / f"chain{k}.npz") for k in range(a.chains)]
    keep = {k: np.concatenate([p[k] for p in parts], 0) for k in parts[0].files if not k.startswith("__")}
    ex = {k[2:]: np.concatenate([p[k] for p in parts], 0) for k in parts[0].files if k.startswith("__")}
    secs = float(max(p["__seconds"][0] for p in parts)); ex.pop("seconds")
    checks = [dict(np.load(tmp / f"checks{k}.npz", allow_pickle=False)) for k in range(a.chains) if (tmp / f"checks{k}.npz").exists()]
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    return keep, ex, secs, checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["simulate", "fit"])
    ap.add_argument("--taxa", default="lob,shp,pur,red,kelp", help="tags, sources before targets: " + ", ".join(f"{k}={v}" for k, v in TAXA.items()))
    ap.add_argument("--edges", default=None, help='links as "target<source,...", default: ' + ",".join(f"{k}<{j}" for k, j in EDGES))
    ap.add_argument("--no-paths", action="store_true", help="fit the taxa side by side with no links")
    ap.add_argument("--split", action="store_true", help="separate link coefficients for station-level fluctuation and for the protection function")
    ap.add_argument("--mass", action="store_true", help="add the mean individual mass layer (biomass = density x mean mass)")
    ap.add_argument("--mass-variant", default="main", choices=["main", "b_lo", "b_hi", "ge25"],
                    help="b_lo/b_hi: allometric exponent -0.1/+0.1; ge25: urchin mass from animals >= 25 mm only (KFM, LTER)")
    ap.add_argument("--mass-drop", action="append", default=[], help="leave out a program's mass groups (KFM, LTER, PISCO, KFM-roving)")
    ap.add_argument("--size25", action="store_true", help="urchins: density on the >= 25 mm definition for KFM and LTER (use with --mass-variant ge25)")
    ap.add_argument("--omit-station", action="append", default=[], help='leave out a station, e.g. "KFM|a-k-01"')
    ap.add_argument("--mass-scenario", default="std", choices=MASS_SCENARIOS, help="simulate: how group mean masses are generated")
    ap.add_argument("--mass-ppc", type=int, default=0, help="posterior draws per chain for predictive checks of the mass layer")
    ap.add_argument("--mass-holdout", type=int, default=None, help="seed: hold out 20%% of interior station-years of mass data and predict them")
    ap.add_argument("--placebo-year", type=int, default=None, help="time placebo: KFM years before the real designation, fake designation year")
    ap.add_argument("--canopy", default=None, help="canopy_quarterly.parquet from prep_canopy.py (default: beside the uses parquet or in outputs/.../private)")
    ap.add_argument("--canopy-season", default="spring", choices=["spring", "autumn", "all", "q2", "max"], help="quarters used for the canopy response (tag can)")
    ap.add_argument("--canopy-after", default="designation", choices=["designation", "next"], help="canopy: is the designation year after (designation) or before (next)")
    ap.add_argument("--canopy-depth", default="all", choices=["all", "to10m", "over10m"], help="canopy: pixels of this depth band only")
    ap.add_argument("--canopy-identified", action="store_true", help="with --canopy-two-part: second attempt, presence field is the detection logit (no free intercept or slope)")
    ap.add_argument("--canopy-two-part", action="store_true", help="fix plan 2026-11-17 F4: separate latent fields for canopy presence (tag canp) and amount when present")
    ap.add_argument("--canopy-polygon-detection", action="store_true", help="trial: polygon-level detection intercept with unchanged positive canopy likelihood")
    ap.add_argument("--sim-null", action="store_true", help="simulate (canopy): no protection effect")
    ap.add_argument("--pretrend", action="store_true", help="sensitivity: differential linear trend at protected stations of before-and-after MPAs, extended through the after years")
    ap.add_argument("--evidence", default="all", choices=["all", "ba", "post"],
                    help="one taxon only: keep MPAs with before-and-after surveys (ba) or without (post); the split is fixed by the survey record")
    ap.add_argument("--permute-seed", type=int, default=None, help="randomization placebo: deal the protected labels out at random within each MPA and its references")
    ap.add_argument("--space-placebo-seed", type=int, default=None, help="space placebo: reference stations only, one relabelled as protected per MPA")
    ap.add_argument("--mass-scale", type=float, default=1.0, help="multiplier on the prior scale of the mass response increments")
    ap.add_argument("--mass-obs", default="gamma", choices=["gamma", "lognormal", "gamma_floor", "lognormal_ind", "lognormal_trc", "skewnorm_ind"], help="group mean mass distribution (skewnorm_ind: size attempt 3, plan 23 Nov R6); gamma_floor: PISCO urchin size-floor trial")
    ap.add_argument("--count-obs", default="nb", choices=["nb", "hurdle", "hurdle_varyphi", "hurdle_visit", "hurdle_cell", "hurdle_cell_heap", "hurdle_occ", "hurdle_cell_varyphi", "hurdle_occ_heap"],
                    help="experimental count observation model; hurdle_varyphi lets positive-count dispersion vary with expected count")
    ap.add_argument("--mass-link", action="store_true", help="let mean mass depend on the same-year fluctuation of the taxon's density")
    ap.add_argument("--count-ppc", type=int, default=0, help="posterior predictive draws per chain for count diagnostics")
    ap.add_argument("--count-holdout", type=int, default=None, help="seed: hold out 20%% of multi-unit-cell counts for predictive scoring")
    ap.add_argument("--count-holdout-draws", type=int, default=50, help="posterior predictive draws per chain for count holdout")
    ap.add_argument("--canopy-ppc", type=int, default=0, help="posterior predictive draws per chain for canopy absence and positive density")
    ap.add_argument("--level-bridge", type=int, default=0, help="posterior draws per chain for expected protected/reference levels on the retained survey roster; main fit only")
    ap.add_argument("--effect-bridge", type=int, default=0, help="posterior draws per chain for the expected-count protection contribution on the retained survey roster; main fit only")
    ap.add_argument("--lag", type=int, default=1, choices=[0, 1, 2])
    ap.add_argument("--beta-scale", type=float, default=0.5, help="prior SD of the path coefficients")
    ap.add_argument("--curve", default="rw", choices=["piecewise", "rw"])
    ap.add_argument("--cluster-drift", action="store_true", help="local random-walk trend shared by each MPA's protected and reference stations")
    ap.add_argument("--mass-cluster", action="store_true", help="plan 24 Nov R11: the same local trend in the mean-mass layer")
    ap.add_argument("--station-year", action="store_true", help="plan 24 Nov R10: counts summed to one observation per station-year (use --count-obs nb)")
    ap.add_argument("--station-trend", action="store_true", help="a slope of its own for every station")
    ap.add_argument("--sim-station-trend", type=float, default=0.0, help="simulate: SD of station slopes (log units per decade)")
    ap.add_argument("--sim-pretrend", type=float, nargs=2, default=[0.0, 0.0], metavar=("MEAN", "SD"), help="simulate: protected-minus-reference trend per decade at before-and-after MPAs, extended through the after years")
    ap.add_argument("--sim-cluster-trend", type=float, default=0.0, help="simulate: SD of yearly steps of a local random walk per MPA cluster")
    ap.add_argument("--drift", default="regional", choices=["none", "global", "regional"])
    ap.add_argument("--inc-scale", type=float, default=2.0)
    ap.add_argument("--regions", default="three", choices=["seven", "three", "one"])
    ap.add_argument("--scenario", default="paths", choices=list(SIM_BETA))
    ap.add_argument("--no-direct", action="store_true", help="simulate: no direct protection effects")
    ap.add_argument("--sim-strict-null", action="store_true", help="simulate: no protection curve, MPA deviations or after-year shock; keep siting and site histories")
    ap.add_argument("--sim-count-obs", default="nb", choices=["nb", "hurdle"],
                    help="simulate: exploratory hurdle generator; its current kelp program-level source realism fails (see REPORT_hurdle_null_source.md)")
    ap.add_argument("--sim-hurdle-from", default=None, help="simulate (R31): fitted hurdle or hurdle_varyphi result whose posterior-mean count nuisance generates station-year urchin totals")
    ap.add_argument("--null-source", default=None, help="simulate: file of posterior-conditioned known-zero counts on the retained physical-unit order")
    ap.add_argument("--null-index", type=int, default=None, help="zero-based replicate in --null-source")
    ap.add_argument("--common-sd", type=float, default=0.0, help="simulate: SD of a local driver shared by all taxa")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--warmup", type=int, default=600)
    ap.add_argument("--samples", type=int, default=600)
    ap.add_argument("--thin", type=int, default=1)
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--cpus", type=int, default=1)
    ap.add_argument("--depth", type=int, default=10)
    ap.add_argument("--step0", type=float, default=0.01)
    ap.add_argument("--accept", type=float, default=0.99)
    ap.add_argument("--omit-mpa", action="append", default=[])
    ap.add_argument("--save-draws", action="store_true")
    ap.add_argument("--one-process", action="store_true", help="NumPyro parallel chains in one process (leaks memory with five taxa)")
    ap.add_argument("--worker", type=int, default=None, help=argparse.SUPPRESS)
    ap.add_argument("--worker-dir", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--name", default=None)
    ap.add_argument("--uses", default=USES)
    ap.add_argument("--out", default="outputs/joint_model_20261109")
    a = ap.parse_args()
    if a.sim_count_obs == "hurdle" and (a.mode != "simulate" or a.taxa != "kelp" or a.count_obs != "hurdle"):
        ap.error("--sim-count-obs hurdle requires simulate --taxa kelp --count-obs hurdle")
    if a.sim_count_obs == "hurdle" and a.chains > 1:
        ap.error("hurdle null generator fails the program-level source check; full calibration is disabled")
    if a.sim_hurdle_from and (a.mode != "simulate" or a.taxa not in ("pur", "red") or not a.station_year or a.count_obs not in ("hurdle", "hurdle_varyphi") or a.null_source):
        ap.error("--sim-hurdle-from requires simulate --taxa pur|red --station-year --count-obs hurdle|hurdle_varyphi")
    if (a.null_source is None) != (a.null_index is None):
        ap.error("--null-source and --null-index must be supplied together")
    if a.null_source and (a.mode != "simulate" or len(a.taxa.split(",")) != 1 or a.mass or
                          not a.sim_strict_null or a.scenario != "nopaths" or not a.no_paths):
        ap.error("external null counts require one taxon and simulate --scenario nopaths --no-paths --sim-strict-null without mass")
    if a.count_holdout is not None and (a.mode != "fit" or len(a.taxa.split(",")) != 1 or a.mass or
                                        a.count_ppc or a.level_bridge or a.effect_bridge or a.taxa == "can"):
        ap.error("--count-holdout requires a single non-canopy fitted count taxon without mass, count PPC or level bridge")
    if (a.level_bridge or a.effect_bridge) and (a.mode != "fit" or a.evidence != "all" or a.omit_mpa or a.permute_seed is not None or a.space_placebo_seed is not None or a.placebo_year is not None or a.size25):
        ap.error("--level-bridge/--effect-bridge requires the main fit roster; only --omit-station may restrict it")
    tags = a.taxa.split(",")
    ed = None if a.edges is None else [tuple(e.split("<")) for e in a.edges.split(",") if e]
    s25 = None
    if a.size25:
        s25 = find_beside(a.uses, "size25_share.csv")
        if s25 is None:
            raise SystemExit("size25_share.csv (from prep_mass.py) not found")
    if a.evidence != "all":
        if len(tags) != 1:
            raise SystemExit("--evidence ba/post is for one taxon at a time")
        D0 = build_multi(a.uses, tags, ed, lag=a.lag, regions=a.regions, omit_mpas=a.omit_mpa, omit_stations=a.omit_station, size25=s25)[0][tags[0]]
        drop = [m for m, f in zip(D0["mpas"], D0["mpa_ba"]) if (f == 1) != (a.evidence == "ba")]
        a.omit_mpa = list(a.omit_mpa) + drop
    data, edges = build_multi(a.uses, tags, ed, lag=a.lag, regions=a.regions, omit_mpas=a.omit_mpa, omit_stations=a.omit_station, size25=s25,
                              placebo_year=a.placebo_year, space_placebo_seed=a.space_placebo_seed, permute_seed=a.permute_seed, station_year=a.station_year,
                              canopy=dict(path=a.canopy, season=a.canopy_season, after=a.canopy_after, depth_band=a.canopy_depth))
    if a.count_holdout is not None:
        data[tags[0]] = partition_count_holdout(data[tags[0]], a.count_holdout)
    mass = {g: (None if data[g].get("canopy") else build_mass(a.uses, data[g], TAXA[g], variant=a.mass_variant, drop=a.mass_drop, holdout_seed=a.mass_holdout, individuals=(a.mass_obs == "skewnorm_ind"))) for g in tags} if a.mass else None
    for D in data.values():
        D.pop("cells")
    config = {g: CONFIG[g] for g in tags}
    opts = dict(curve=a.curve, lag=a.lag, beta_scale=a.beta_scale, paths=not a.no_paths, split=a.split, count_obs=a.count_obs,
                canopy_polygon_detection=a.canopy_polygon_detection, canopy_two_part=("identified" if a.canopy_identified else a.canopy_two_part), warmup=a.warmup, samples=a.samples,
                chains=a.chains, seed=a.seed, depth=a.depth, accept=a.accept, step0=a.step0, thin=a.thin, drift=a.drift, inc_scale=a.inc_scale, cluster_drift=a.cluster_drift, station_trend=a.station_trend, pretrend=a.pretrend)
    if mass is not None:
        opts.update(mass_scale=a.mass_scale, mass_link=a.mass_link, mass_obs=a.mass_obs, mass_cluster=a.mass_cluster)
    meta = dict(mode=a.mode, canopy={g: {k: D[k] for k in ("season", "after", "depth_band", "quarters")} | dict(zero_fraction=float((D["y"] == 0).mean())) for g, D in data.items() if D.get("canopy")}, evidence=a.evidence, permute_seed=a.permute_seed, placebo_year=a.placebo_year, space_placebo_seed=a.space_placebo_seed, relabelled={g: D["relabelled"] for g, D in data.items()},
                mass_holdout_seed=a.mass_holdout, count_holdout_seed=a.count_holdout,
                count_holdout_design={g: D["count_holdout_meta"] for g, D in data.items() if "count_holdout_meta" in D},
                omit_station=a.omit_station, size25=bool(a.size25), stations_removed={g: D["stations_removed"] for g, D in data.items()},
                units_size25_adjusted={g: D.get("units_size25_adjusted", 0) for g, D in data.items()}, chain_processes=(a.chains > 1 and not a.one_process), taxa={g: TAXA[g] for g in tags}, regions=a.regions, omit_mpa=a.omit_mpa, sim_count_obs=a.sim_count_obs,
                links={f"{k}<-{j}": {x: lk[x] for x in ("n_target_station_years", "n_linked", "n_stations_linked")} for k, j, lk in edges},
                n_units={g: int(len(D["y"])) for g, D in data.items()}, stations={g: len(D["stations"]) for g, D in data.items()}, **opts)
    if mass is not None:
        meta["mass_data"] = {g: (None if M is None else {k: M[k] for k in ("n_groups", "animals", "station_years_with_mass", "density_station_years", "kinds", "source", "variant", "dropped", "by_program")}
                                 | dict(stations=len(M["mass_stations"]), mpas_before_after=int(M["mpa_ba"].sum()), n_heldout=M["n_heldout"])) for g, M in mass.items()}
    if a.mode == "simulate":
        name = a.name or f"msim_{a.scenario}_{a.curve}_seed{a.seed}"
        if a.null_source:
            source_file = Path(a.null_source)
            with np.load(source_file, allow_pickle=False) as source:
                g = tags[0]
                assert np.array_equal(source["unit_id"].astype(str), np.asarray(data[g]["unit_id"]).astype(str)), "null-source physical-unit order differs"
                assert 0 <= a.null_index < len(source["counts"]), "null-source replicate index out of range"
                observed = np.asarray(source["counts"][a.null_index])
                assert observed.shape == np.asarray(data[g]["y"]).shape and np.issubdtype(observed.dtype, np.integer)
                assert (observed >= 0).all()
                source_family = str(source["source_family"][0])
            ys = {g: observed}
            source_hash = hashlib.sha256(source_file.read_bytes()).hexdigest()
            truth = {g: dict(inc=[0.0] * 5, E10_direct=0.0, E10_total=0.0,
                             source_family=source_family, strict_null=True),
                     "strict_null": True, "source_index": a.null_index, "source_sha256": source_hash}
            meta.update(null_source_sha256=source_hash, null_index=a.null_index, null_source_family=source_family)
        elif tags == ["can"]:
            yc, tc = simulate_canopy(data["can"], a.seed, null=a.sim_null, pretrend=tuple(a.sim_pretrend),
                                     two_part=a.canopy_two_part)
            ys, truth = {"can": yc}, {"can": tc}
            if a.canopy_two_part:
                truth["canp"] = tc.pop("presence")
        else:
            _hn = None
            if a.sim_hurdle_from:
                _src = json.loads(Path(a.sim_hurdle_from).read_text()); _g = tags[0]
                assert (f"{_g}:count_phi_slope" in _src) == (a.count_obs == "hurdle_varyphi"), "source fit and --count-obs disagree"
                _hn = dict(intercept=_src[f"{_g}:count_zero_intercept"]["mean"], slope=float(_src[f"{_g}:count_zero_slope"]["mean"]),
                           inv_sqrt_phi=_src[f"{_g}:inv_sqrt_phi"]["mean"],
                           phi_slope=_src[f"{_g}:count_phi_slope"]["mean"] if a.count_obs == "hurdle_varyphi" else None)
            ys, truth = simulate(data, edges, a.scenario, a.seed, lag=a.lag, direct=not a.no_direct, common_sd=a.common_sd,
                                 station_trend_sd=a.sim_station_trend, cluster_trend_sd=a.sim_cluster_trend,
                                 pretrend=tuple(a.sim_pretrend), strict_null=a.sim_strict_null,
                                 sim_count_obs=a.sim_count_obs, hurdle_nuis=_hn)
        if mass is not None:
            mass = simulate_mass(mass, truth, a.seed, a.mass_scenario, obs=a.mass_obs)
    else:
        name = a.name or f"mfit_{a.curve}{'_nopaths' if a.no_paths else ''}"
        ys = {g: D["y"] for g, D in data.items()}
    want_mass_checks = mass is not None and (a.mass_ppc > 0 or a.mass_holdout is not None)
    want_checks = want_mass_checks or a.count_ppc > 0 or a.count_holdout is not None or a.canopy_ppc > 0 or a.level_bridge > 0 or a.effect_bridge > 0
    nd = a.mass_ppc or 200
    if a.worker is not None:          # one chain, own seed; hand the kept draws back to the parent process
        opts.update(chains=1, seed=a.seed * 1000 + a.worker)
        mc, secs, data2, kw = fit(data, edges, ys, config, mass=mass, **opts)
        keep, ex = keep_sites(mc)
        np.savez(Path(a.worker_dir) / f"chain{a.worker}.npz", **keep, **{f"__{k}": v for k, v in ex.items()}, __seconds=np.array([secs]))
        if want_checks:
            checks_out = {}
            if want_mass_checks:
                checks_out.update(mass_checks(mc, data2, edges, config, kw, nd, a.seed * 1000 + a.worker))
            if a.count_ppc:
                checks_out.update(count_checks(mc, data2, edges, config, kw, a.count_ppc, a.seed * 1000 + a.worker))
            if a.count_holdout is not None:
                checks_out.update(count_holdout_draws(mc, data2, edges, config, kw, a.count_holdout_draws, a.seed * 1000 + a.worker))
            if a.canopy_ppc:
                checks_out.update(canopy_checks(mc, data2, edges, config, kw, a.canopy_ppc, a.seed * 1000 + a.worker))
            if a.level_bridge:
                checks_out.update(level_bridge_checks(mc, data2, edges, config, kw, a.level_bridge, a.seed * 1000 + a.worker, a.uses, omit_stations=a.omit_station))
            if a.effect_bridge:
                checks_out.update(level_bridge_checks(mc, data2, edges, config, kw, a.effect_bridge, a.seed * 1000 + a.worker, a.uses, counterfactual=True, omit_stations=a.omit_station))
            np.savez(Path(a.worker_dir) / f"checks{a.worker}.npz", **checks_out)
        return
    if a.chains > 1 and not a.one_process:
        keep, ex, secs, checks = run_chains(a, data, edges, ys, config, opts)
    else:
        mc, secs, data2, kw = fit(data, edges, ys, config, mass=mass, **opts)
        keep, ex = keep_sites(mc)
        if want_checks:
            checks_out = {}
            if want_mass_checks:
                checks_out.update(mass_checks(mc, data2, edges, config, kw, nd, a.seed))
            if a.count_ppc:
                checks_out.update(count_checks(mc, data2, edges, config, kw, a.count_ppc, a.seed))
            if a.count_holdout is not None:
                checks_out.update(count_holdout_draws(mc, data2, edges, config, kw, a.count_holdout_draws, a.seed))
            if a.canopy_ppc:
                checks_out.update(canopy_checks(mc, data2, edges, config, kw, a.canopy_ppc, a.seed))
            if a.level_bridge:
                checks_out.update(level_bridge_checks(mc, data2, edges, config, kw, a.level_bridge, a.seed, a.uses, omit_stations=a.omit_station))
            if a.effect_bridge:
                checks_out.update(level_bridge_checks(mc, data2, edges, config, kw, a.effect_bridge, a.seed, a.uses, counterfactual=True, omit_stations=a.omit_station))
            checks = [checks_out]
        else:
            checks = []
    res = summarize(keep, ex, edges, a.depth)
    if checks and any(k.endswith("|names") for k in checks[0]):
        res["mass_ppc"], res["mass_holdout"] = merge_checks(checks, {g: D["programs"] for g, D in data.items()})
    if checks and any(k.endswith("|c_names") for k in checks[0]):
        res["count_ppc"] = merge_count_checks(checks)
        res["count_ppc_extra"] = merge_count_checks_extra(checks)
    if checks and any(k.endswith("|h_logp") for k in checks[0]):
        res["count_holdout"] = summarize_count_holdout(checks, {g: D["programs"] for g, D in data.items()})
    if checks and any(k.endswith("|can_names") for k in checks[0]):
        res["canopy_ppc"] = merge_canopy_checks(checks)
    bridge_evidence = {g: dict(zip([str(m) for m in D["mpas"]], np.asarray(D["mpa_ba"]).astype(int).tolist()))
                       for g, D in data.items() if not D.get("canopy")}
    if checks and any(k.endswith("|lb_names") for k in checks[0]):
        res["level_bridge"] = merge_level_bridge(checks, evidence=bridge_evidence)
    if checks and any(k.endswith("|eb_names") for k in checks[0]):
        res["effect_bridge"] = merge_level_bridge(checks, prefix="eb", evidence=bridge_evidence)
    if a.placebo_year is not None or a.space_placebo_seed is not None or a.permute_seed is not None:
        res["placebo"] = True
    if a.mode == "simulate":
        res["truth"] = truth; res["scenario"] = a.scenario
    else:
        res["mpas"] = {g: D["mpas"] for g, D in data.items()}
        res["mpa_ba"] = {g: np.asarray(D["mpa_ba"]).astype(int).tolist() for g, D in data.items()}   # 7 Dec 2026: per-MPA design flag
        if a.save_draws:
            try:
                np.savez_compressed(Path(a.out) / f"draws_{name}.npz", **{k.replace(":", "__"): v for k, v in keep.items()
                                    if k in ("beta", "beta_prot") or k.split(":")[-1].startswith("E10") or k.split(":")[-1] in ("g_knots", "increments")})
            except OSError as e:
                print(f"draws not saved ({e})", flush=True)
    res.update(meta, seconds=round(secs))
    out = Path(a.out)
    try:
        out.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    write_retry(out / f"{name}.json", json.dumps(res, indent=1))
    print(name, "seconds", round(secs), "div", res["divergences"], "worst_rhat", res["worst_rhat"], res["worst_rhat_site"],
          "min_neff", res["min_neff"], "beta", res.get("beta", {}).get("mean"), "beta_prot", res.get("beta_prot", {}).get("mean"))


if __name__ == "__main__":
    main()
