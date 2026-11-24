"""Checks of the multi-taxon model code.
1. With no links, each taxon's part of the multi-taxon log density equals the single-taxon model's (model.py)
   at the same parameter values, for both sampler parameterisations.
2. The link maps point at the same station, `lag` years earlier, inside the source's surveyed span.
Run: python3 code/joint_model/test_multi.py [path to supported_measurement_uses.parquet]
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import run as single
from run import attach_counts, USES
import jax
from numpyro.infer.util import initialize_model
from numpyro.infer import init_to_uniform
from data import age_basis
from data_multi import build_multi, CONFIG, TAXA
import model as m1
import model_multi as mm

uses = sys.argv[1] if len(sys.argv) > 1 else USES
tags = ["lob", "shp", "pur", "red", "kelp"]
data, edges = build_multi(uses, tags)
worst = 0.0
for g in tags:
    D = attach_counts(dict(data[g]), data[g]["y"]); D.pop("cells")
    B = age_basis(D["age"])
    for curve in ("rw", "piecewise"):
        kw1 = dict(curve=curve, shock=True, centered=CONFIG[g]["centered"], level_dev=CONFIG[g]["level_dev"], marg_b=True,
                   drift="regional", inc_scale=2.0)
        i1 = initialize_model(jax.random.PRNGKey(3), m1.model, init_strategy=init_to_uniform(radius=0.5),
                              model_args=(D, B), model_kwargs=dict(y=D["y"], **kw1))
        i2 = initialize_model(jax.random.PRNGKey(3), mm.model, init_strategy=init_to_uniform(radius=0.5),
                              model_args=({g: D}, [], {g: CONFIG[g]}), model_kwargs=dict(curve=curve, paths=False, drift="regional", inc_scale=2.0))
        rng = np.random.default_rng(7)
        z1 = {k: 0.5 * rng.normal(size=np.shape(v)) for k, v in i1.param_info.z.items()}
        z2 = {f"{g}:{k}": v for k, v in z1.items()}
        assert set(z2) == set(i2.param_info.z), (set(z2) ^ set(i2.param_info.z))
        p1, p2 = float(i1.potential_fn(z1)), float(i2.potential_fn(z2))
        worst = max(worst, abs(p1 - p2) / abs(p1))
        print(f"{g:5s} {curve:9s} potential single {p1:.6f} multi {p2:.6f} diff {p1 - p2:.2e}")
        assert abs(p1 - p2) < 1e-6 * abs(p1)
print("1. log density matches the single-taxon model; worst relative difference", worst)

for k, j, lk in edges:
    Dk, Dj = data[k], data[j]
    rng = np.random.default_rng(1); n = 0
    for _ in range(4000):
        t, s = rng.integers(len(Dk["years"])), rng.integers(len(Dk["stations"]))
        if lk["valid"][t, s]:
            assert Dj["stations"][lk["src_s"][s]] == Dk["stations"][s]
            assert Dj["years"][lk["src_t"][t]] == Dk["years"][t] - 1
            assert Dj["span"][lk["src_t"][t], lk["src_s"][s]] == 1
            n += 1
    print(f"2. {k}<-{j}: {lk['n_linked']} of {lk['n_target_station_years']} target station-years linked, "
          f"{lk['n_stations_linked']} stations; {n} sampled links checked")
print("ALL CHECKS PASSED")

# 3. Mass layer: its contribution to the joint log density (priors + likelihood) equals an independent
#    NumPy / SciPy calculation at the same parameter values, for both curve priors.
from scipy import stats as st
from numpyro.infer.util import log_density, constrain_fn
from data_mass import build_mass
from model_multi import basis_row


def mass_logp(M, P_, curve, mass_scale=1.0, obs="gamma"):
    v = lambda k: np.asarray(P_[k], dtype=float)
    S, T = len(M["mass_stations"]), M["span"].shape[0]
    lp = st.norm(M["log_mean_mass"], 2.0).logpdf(v("m_mu")).sum() + st.halfnorm(scale=1.0).logpdf(v("m_sigma_station")).sum()
    lp += st.norm.logpdf(v("m_z_station")).sum() + st.norm(0, 0.5).logpdf(v("m_mu_lambda")) + st.halfnorm(scale=0.5).logpdf(v("m_sigma_lambda"))
    lp += st.norm.logpdf(v("m_z_lambda")).sum() + st.halfnorm(scale=0.5).logpdf(v("m_sigma_region_year")) + st.norm.logpdf(v("m_z_region_year")).sum()
    lp += st.halfnorm(scale=0.15).logpdf(v("m_sigma_drift")) + st.norm.logpdf(v("m_z_drift")).sum()
    lp += st.halfnorm(scale=0.15).logpdf(v("m_sigma_drift_region")) + st.norm.logpdf(v("m_z_drift_region")).sum()
    lp += st.beta(2, 2).logpdf(v("m_rho_raw")) + st.halfnorm(scale=0.5).logpdf(v("m_sigma_process")) + st.norm.logpdf(v("m_delta")).sum()
    if curve == "piecewise":
        lp += st.halfnorm(scale=0.2 * mass_scale).logpdf(v("m_sigma_curve")) + st.norm.logpdf(v("m_z_curve")).sum()
        inc = v("m_sigma_curve") * v("m_z_curve")
    else:
        lp += st.norm(0, 0.3 * mass_scale).logpdf(v("m_inc_first")) + st.halfnorm(scale=0.15 * mass_scale).logpdf(v("m_sigma_curve")) + st.norm.logpdf(v("m_z_curve")).sum()
        inc = v("m_inc_first") + np.concatenate([[0.0], np.cumsum(v("m_sigma_curve") * v("m_z_curve"))])
    lp += st.halfnorm(scale=0.5).logpdf(v("m_tau_D")) + st.norm.logpdf(v("m_z_D")).sum() + st.norm(0, 0.5).logpdf(v("m_zone")).sum()
    chi_m = None
    if "m_z_cluster" in P_:               # plan 24 Nov R11: mass-layer local trend per MPA cluster, loop form
        lp += st.halfnorm(scale=0.15).logpdf(v("m_sigma_cluster")) + st.norm.logpdf(v("m_z_cluster")).sum()
        chi_m = np.zeros_like(v("m_z_cluster"))
        for mi in range(chi_m.shape[0]):
            acc = 0.0
            for t_ in range(chi_m.shape[1]):
                acc += v("m_sigma_cluster") * v("m_z_cluster")[mi, t_]; chi_m[mi, t_] = acc
            chi_m[mi] -= chi_m[mi].mean()
    lp += (st.halfnorm(scale=1.0).logpdf(v("m_sd_log")).sum() if obs in ("lognormal", "lognormal_ind", "lognormal_trc", "skewnorm_ind") else st.lognorm(s=1.0, scale=1.0).logpdf(v("m_shape")).sum())
    if obs in ("lognormal_ind", "lognormal_trc", "skewnorm_ind"):
        lp += st.halfnorm(scale=0.5).logpdf(v("m_sigma_group")).sum() + st.norm.logpdf(v("m_z_group")).sum()
    if obs == "skewnorm_ind":
        lp += st.norm(0, 3.0).logpdf(v("m_skew")).sum()
        ind_rows = {}                          # group -> (unique log masses, frequencies)
        for gi_, x_, w_ in zip(M["i_g"], M["i_lm"], M["i_w"]):
            ind_rows.setdefault(int(gi_), []).append((x_, w_))
    if obs in ("lognormal_trc", "skewnorm_ind"):            # group effects centred (animal-weighted) within station x period cells, loop form
        raw = v("m_sigma_group")[M["g_prog"]] * v("m_z_group"); eps_c = raw.copy()
        for cc in np.unique(M["g_cell"]):
            k_ = M["g_cell"] == cc
            eps_c[k_] = raw[k_] - np.sum(M["g_n"][k_] * raw[k_]) / np.sum(M["g_n"][k_])
    c = v("m_mu")[M["st_prog"]] + v("m_sigma_station")[M["st_prog"]] * v("m_z_station")
    lam = np.where(M["mpa_ba"] == 1, v("m_mu_lambda") + v("m_sigma_lambda") * v("m_z_lambda"), 1.5 * v("m_z_lambda"))
    c = c + M["st_prot"] * lam[M["st_mpa"]]
    al = np.cumsum(v("m_sigma_drift") * v("m_z_drift")); br = np.cumsum(v("m_sigma_drift_region") * v("m_z_drift_region"), axis=1)
    gam = v("m_sigma_region_year") * v("m_z_region_year") + (al - al.mean())[None, :] + br - br.mean(1, keepdims=True)
    rho, sig, z = 0.95 * v("m_rho_raw"), v("m_sigma_process"), v("m_delta")
    e = np.zeros((T, S))
    for s_ in range(S):                       # AR(1) over each station's own span, written out as a loop
        prev = 0.0
        for t_ in range(T):
            if M["span_first"][t_, s_]:
                prev = sig * z[t_, s_] / np.sqrt(1 - rho ** 2)
            elif M["span_inside"][t_, s_]:
                prev = rho * prev + sig * z[t_, s_]
            else:
                prev = 0.0
            e[t_, s_] = prev
    Dm = v("m_tau_D") * v("m_z_D")
    zeta = np.concatenate([[0.0], v("m_zone")])
    lik = 0.0
    for i in range(len(M["g_n"])):            # one group at a time
        t_, s_ = M["g_t"][i], M["g_s"][i]
        age = M["grid_age"][t_, s_]
        logM = c[s_] + gam[M["st_region"][s_], t_] + e[t_, s_] + M["grid_after"][t_, s_] * (basis_row(age) @ inc + Dm[M["st_mpa"][s_]] * age / 10.0)
        if chi_m is not None:
            logM += sum(M["st_cluster_weights"][s_, mi] * chi_m[mi, t_] for mi in range(chi_m.shape[0]))
        mean = np.exp(logM + zeta[M["g_zone"][i]])
        if obs == "lognormal_ind":
            sd_ = v("m_sd_log")[M["g_prog"][i]]; n_ = M["g_n"][i]
            lm = np.log(mean) + v("m_sigma_group")[M["g_prog"][i]] * v("m_z_group")[i]
            if M["g_ind"][i] > 0:             # individual log masses ~ Normal(lm - sd^2/2, sd), from the group's sums
                mu_ = lm - sd_ ** 2 / 2
                lik += -n_ * np.log(sd_) - (M["g_slog2"][i] - 2 * mu_ * M["g_slog"][i] + n_ * mu_ ** 2) / (2 * sd_ ** 2)
            else:
                s2 = np.log(1.0 + (np.exp(sd_ ** 2) - 1.0) / n_)
                lik += st.lognorm(s=np.sqrt(s2), scale=np.exp(lm - 0.5 * s2)).logpdf(M["g_mean"][i])
        elif obs == "lognormal_trc":            # truncated normal on log mass; location by root finding (brentq)
            from scipy.optimize import brentq
            sd_ = v("m_sd_log")[M["g_prog"]][i]; n_ = M["g_n"][i]; U_ = M["trunc_U"][M["g_prog"][i]]
            lm = min(np.log(mean) + eps_c[i], U_ - 0.05)
            fm = lambda m_: m_ + sd_ ** 2 / 2 + st.norm.logcdf((U_ - m_) / sd_ - sd_) - st.norm.logcdf((U_ - m_) / sd_) - lm
            mu_ = brentq(fm, lm - sd_ ** 2 / 2 - 1e-9, lm + 40 * sd_, xtol=1e-14, rtol=1e-15)
            a_ = (U_ - mu_) / sd_
            if M["g_ind"][i] > 0:
                lik += -n_ * np.log(sd_) - (M["g_slog2"][i] - 2 * mu_ * M["g_slog"][i] + n_ * mu_ ** 2) / (2 * sd_ ** 2) - n_ * st.norm.logcdf(a_)
            else:
                m2 = np.exp(2 * mu_ + 2 * sd_ ** 2 + st.norm.logcdf(a_ - 2 * sd_) - st.norm.logcdf(a_))
                rv = max(m2 / np.exp(2 * lm) - 1.0, 1e-12)
                s2 = np.log1p(rv / n_)
                lik += st.lognorm(s=np.sqrt(s2), scale=np.exp(lm - 0.5 * s2)).logpdf(M["g_mean"][i])
        elif obs == "skewnorm_ind":             # skew-normal on log mass (SciPy density), location from the group mean
            pg = M["g_prog"][i]; om = v("m_sd_log")[pg]; a_ = v("m_skew")[pg]; n_ = M["g_n"][i]
            lm = np.log(mean) + eps_c[i]; dl = a_ / np.sqrt(1 + a_ ** 2)
            xi = lm - om ** 2 / 2 - np.log(2.0) - st.norm.logcdf(dl * om)
            if M["g_ind"][i] > 0:              # SciPy skew-normal log density; the model drops the -log(2 pi)/2 constant
                xw = np.array(ind_rows[i]); lik += float(xw[:, 1] @ st.skewnorm.logpdf(xw[:, 0], a_, loc=xi, scale=om)) + n_ * 0.5 * np.log(2 * np.pi)
            else:                              # mean of n individuals, lognormal matched on mean and variance
                m1 = 2 * np.exp(xi + om ** 2 / 2) * st.norm.cdf(dl * om); m2 = 2 * np.exp(2 * xi + 2 * om ** 2) * st.norm.cdf(2 * dl * om)
                s2 = np.log1p(max(m2 / m1 ** 2 - 1.0, 1e-12) / n_)
                lik += st.lognorm(s=np.sqrt(s2), scale=np.exp(lm - 0.5 * s2)).logpdf(M["g_mean"][i])
        elif obs == "lognormal":                # mean of n lognormal animals, matched on mean and variance
            var_one = np.exp(v("m_sd_log")[M["g_prog"][i]] ** 2) - 1.0
            s2 = np.log(1.0 + var_one / M["g_n"][i])
            lik += st.lognorm(s=np.sqrt(s2), scale=mean * np.exp(-0.5 * s2)).logpdf(M["g_mean"][i])
        else:
            k = M["g_n"][i] * v("m_shape")[M["g_prog"][i]]
            lik += st.gamma(a=k, scale=mean / k).logpdf(M["g_mean"][i])
    return float(lp + lik)


worst = 0.0
for g in ("lob", "pur", "shp"):
    D = attach_counts(dict(data[g]), data[g]["y"]); D.pop("cells")
    M = build_mass(uses, data[g], TAXA[g], individuals=True)
    for curve, obs in (("rw", "gamma"), ("piecewise", "gamma"), ("rw", "lognormal"), ("piecewise", "lognormal_ind"), ("rw", "lognormal_trc"),
                       ("piecewise", "skewnorm_ind"), ("rw", "skewnorm_ind+cluster")):
        mcl = obs.endswith("+cluster"); obs = obs.replace("+cluster", "")
        args = ({g: D}, [], {g: CONFIG[g]}); kw = dict(curve=curve, paths=False, drift="regional", inc_scale=2.0)
        mk = dict(mass={g: M}, mass_obs=obs, mass_cluster=mcl, **kw)
        i2 = initialize_model(jax.random.PRNGKey(5), mm.model, init_strategy=init_to_uniform(radius=0.5), model_args=args, model_kwargs=mk)
        rng = np.random.default_rng(11)
        z = {k: 0.3 * rng.normal(size=np.shape(v_)) for k, v_ in sorted(i2.param_info.z.items())}
        con = constrain_fn(mm.model, args, mk, z)
        with_mass = float(log_density(mm.model, args, mk, con)[0])
        without = float(log_density(mm.model, args, kw, {k: v_ for k, v_ in con.items() if ":m_" not in k})[0])
        ind = mass_logp(M, {k.split(":")[1]: v_ for k, v_ in con.items() if ":m_" in k}, curve, obs=obs)
        d = abs((with_mass - without) - ind) / abs(ind); worst = max(worst, d)
        print(f"3. {g:4s} {curve:9s} {obs:9s} mass layer log density: model {with_mass - without:.6f}  independent {ind:.6f}  ({M['n_groups']} groups)")
        assert d < 1e-9, d
print("3. mass layer matches the independent calculation; worst relative difference", worst)

# 4. Canopy (Landsat) likelihood: the model's observation term at random parameter values equals a separate SciPy
#    calculation, one polygon-quarter at a time. Skipped with a note when the canopy table is not available.
from data_canopy import build_canopy, find_canopy, attach_canopy
from numpyro.handlers import substitute, trace
cpath = find_canopy(uses)
if cpath is None:
    print("4. canopy table not found: canopy check SKIPPED")
    print("ALL CHECKS PASSED (1-3)")
else:
    from data_multi import grid
    for season in ("spring", "all", "max"):
        Dc = grid(build_canopy(cpath, season=season)); Dc.pop("cells"); Dc = attach_canopy(Dc, Dc["y"])
        args = ({"can": Dc}, [], {"can": CONFIG["can"]}); kw = dict(curve="rw", paths=False, drift="regional", inc_scale=2.0)
        i4 = initialize_model(jax.random.PRNGKey(7), mm.model, init_strategy=init_to_uniform(radius=0.5), model_args=args, model_kwargs=kw)
        rng = np.random.default_rng(13)
        con = constrain_fn(mm.model, args, kw, {k: 0.3 * rng.normal(size=np.shape(v_)) for k, v_ in sorted(i4.param_info.z.items())})
        full = float(log_density(mm.model, args, kw, con)[0])
        empty = dict(Dc, c_s=Dc["c_s"][:0], c_t=Dc["c_t"][:0], c_q=Dc["c_q"][:0], c_logpix=Dc["c_logpix"][:0], c_pos=Dc["c_pos"][:0], c_logy=Dc["c_logy"][:0])
        none = float(log_density(mm.model, ({"can": empty}, [], {"can": CONFIG["can"]}), kw, con)[0])
        mu = np.asarray(trace(substitute(mm.model, data=con)).get_trace(*args, **dict(kw, expose=True))["can:c_mu"]["value"], dtype=float)
        a_, b_, sd_ = float(con["can:c_det0"]), float(con["can:c_det_slope"]), float(con["can:c_sd"])
        ind = 0.0
        for i in range(len(mu)):
            p_det = 1.0 / (1.0 + np.exp(-(a_ + b_ * (mu[i] + Dc["c_logpix"][i] - Dc["c_centre"]))))
            ind += (np.log(p_det) + st.t(df=5, loc=mu[i], scale=sd_).logpdf(Dc["c_logy"][i])) if Dc["c_pos"][i] else np.log1p(-p_det)
        d = abs((full - none) - ind) / abs(ind)
        print(f"4. canopy {season:6s} observation term: model {full - none:.6f}  independent {ind:.6f}  ({len(mu)} polygon-quarters, {int((1 - Dc['c_pos']).sum())} without canopy)")
        assert d < 1e-9, d
    # 4b/4c. Two-part canopy; 4c is the identified second attempt (presence field is the logit) (fix plan 2026-11-17 F4): detection uses the presence field's own logit, amount uses c_mu.
    Dc = grid(build_canopy(cpath, season="spring")); Dc.pop("cells"); Dc = attach_canopy(Dc, Dc["y"])
    for tp in (True, "identified"):
        args = ({"can": Dc}, [], {"can": CONFIG["can"]}); kw = dict(curve="piecewise", paths=False, drift="regional", inc_scale=2.0, canopy_two_part=tp)
        i5 = initialize_model(jax.random.PRNGKey(9), mm.model, init_strategy=init_to_uniform(radius=0.5), model_args=args, model_kwargs=kw)
        rng = np.random.default_rng(17)
        con = constrain_fn(mm.model, args, kw, {k: 0.3 * rng.normal(size=np.shape(v_)) for k, v_ in sorted(i5.param_info.z.items())})
        assert any(k.startswith("can:canp:") for k in con), "two-part model has no presence field"
        full = float(log_density(mm.model, args, kw, con)[0])
        empty = dict(Dc, c_s=Dc["c_s"][:0], c_t=Dc["c_t"][:0], c_q=Dc["c_q"][:0], c_logpix=Dc["c_logpix"][:0], c_pos=Dc["c_pos"][:0], c_logy=Dc["c_logy"][:0])
        none = float(log_density(mm.model, ({"can": empty}, [], {"can": CONFIG["can"]}), kw, con)[0])
        tr5 = trace(substitute(mm.model, data=con)).get_trace(*args, **dict(kw, expose=True))
        mu = np.asarray(tr5["can:c_mu"]["value"], dtype=float); lg = np.asarray(tr5["can:c_logit"]["value"], dtype=float)
        sd_ = float(con["can:c_sd"]); ind = 0.0
        for i in range(len(mu)):
            ind += (-np.log1p(np.exp(-lg[i])) + st.t(df=5, loc=mu[i], scale=sd_).logpdf(Dc["c_logy"][i])) if Dc["c_pos"][i] else -np.log1p(np.exp(lg[i]))
        d = abs((full - none) - ind) / abs(ind)
        print(f"4b/c. two-part canopy ({tp}) observation term: model {full - none:.6f}  independent {ind:.6f}")
        assert d < 1e-9, d

        if tp == "identified":
            assert "can:c_det0" not in con and "can:c_det_pix" in con
    print("ALL CHECKS PASSED (1-4)")

# 5. Station-year totals (plan 24 Nov R10): every station-year's total equals the sum of its unit counts, areas add up,
#    and the totals model's count likelihood equals a separate SciPy negative-binomial calculation.
from data import build as build1
for tx in ("S. purpuratus", "M. franciscanus"):
    A = build1(uses, tx, regions="three"); B_ = build1(uses, tx, regions="three", station_year=True)
    ca, cb = A["cells"], B_["cells"]
    sa = ca.groupby(["station", "year"]).agg(y=("y", "sum"), area=("area", lambda x: float((x * ca.loc[x.index, "n"]).sum())))
    sb = cb.set_index(["station", "year"])[["y", "area"]]
    assert len(sb) == len(sa) and (sb.y.sort_index().values == sa.y.sort_index().values).all()
    assert np.allclose(sb.area.sort_index().values, sa.area.sort_index().values)
    assert B_["station_year"] and len(B_["y"]) == len(sb) and int(B_["y"].sum()) == int(A["y"].sum())
    print(f"5. {tx}: {len(A['y'])} units -> {len(sb)} station-years; totals and areas match")
from scipy.stats import nbinom
for g in ("pur", "red"):
    dS, _ = build_multi(uses, (g,), edges=[], station_year=True)
    D = attach_counts(dict(dS[g]), dS[g]["y"]); D.pop("cells")
    args = ({g: D}, [], {g: CONFIG[g]}); kw = dict(curve="rw", paths=False, drift="regional", inc_scale=2.0, count_obs="nb", cluster_drift=True)
    i2 = initialize_model(jax.random.PRNGKey(9), mm.model, init_strategy=init_to_uniform(radius=0.5), model_args=args, model_kwargs=kw)
    rng = np.random.default_rng(21); z = {k: 0.3 * rng.normal(size=np.shape(v_)) for k, v_ in sorted(i2.param_info.z.items())}
    con = constrain_fn(mm.model, args, kw, z)
    from numpyro.handlers import substitute, trace
    tr_ = trace(substitute(mm.model, con)).get_trace(*args, **{**kw, "expose": True})
    mu = np.asarray(tr_[f"{g}:count_expected"]["value"])[np.asarray(D["unit_cell"])]
    phi = 1.0 / np.clip(np.asarray(con[f"{g}:inv_sqrt_phi"]), 1e-4, None) ** 2
    ph = phi[np.asarray(D["unit_prog"])]
    ind = float(nbinom.logpmf(np.asarray(D["y"]), ph, ph / (ph + mu)).sum())
    from jax.scipy.special import gammaln as jg
    # the model drops log(y!) and is written per cell; restore it for the comparison
    site = tr_[f"{g}:y"]; model_ll = float(np.asarray(site["fn"].log_prob(site["value"])).sum())
    model_ll += float(-np.sum(np.asarray(jg(np.asarray(D["y"]) + 1.0))))
    d = abs(model_ll - ind) / abs(ind)
    print(f"5. {g} station-year nb count likelihood: model {model_ll:.6f}  independent {ind:.6f}")
    assert d < 1e-9, d
print("ALL CHECKS PASSED (1-5)")
