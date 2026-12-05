"""R30 (docs/FIXES_PLAN_20261117.md, 4 Dec 2026): share of measured spiny lobsters at or above legal size.

Standalone supporting response. Same stations, size groups and animals as the lobster mass layer (data_mass.build_mass),
so relabellings (--permute-seed, --space-placebo-seed) and omissions (--omit-mpa) follow the density/mass builders.
Legal count per size group ~ beta-binomial(n, p, kappa); the mean structure mirrors the mass layer on the logit scale.
Review only: nothing here is read by the paper pipeline.

  python3 joint_model/legal_share.py fit --curve rw --seed 1 --name ls_mm_rw_s1 --uses <parquet> --out <dir>
  python3 joint_model/legal_share.py simulate --sim-from <main fit json> --sim-effect fitted --seed 101 ...
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
LEGAL_MM = 82.55                      # lobster: 3.25 in carapace length
A_LOB, B_LOB = .001352821, 2.913963113   # the mass layer's lobster coefficients (prep_mass.COEF), used only to recover length
# R32 (5 Dec): sheephead, 12 in total length; W(g) = 0.0144 TL(cm)^3.04 (Hamilton & Caselle 2015, prep_mass.COEF)
SPEC = {"lob": dict(a=A_LOB, b=B_LOB, legal=LEGAL_MM, unit="mm carapace length"),
        "shp": dict(a=.0144, b=3.04, legal=30.48, unit="cm total length")}
KNOTS = np.array([0, 4, 8, 12, 16, 20], dtype=float)


def basis_row(age):
    return np.clip((age - KNOTS[:-1]) / np.diff(KNOTS), 0.0, 1.0)


def build(uses, omit_mpa=(), permute_seed=None, space_placebo_seed=None, taxon="lob"):
    from data_multi import build_multi, TAXA
    from data_mass import build_mass
    data, _ = build_multi(uses, [taxon], None, lag=1, regions="three", omit_mpas=list(omit_mpa), omit_stations=[], size25=None,
                          permute_seed=permute_seed, space_placebo_seed=space_placebo_seed)
    sp = SPEC[taxon]
    D = data[taxon]; M = build_mass(uses, D, TAXA[taxon], individuals=True)
    cl = (np.exp(M["i_lm"]) / sp["a"]) ** (1.0 / sp["b"])
    G = int(M["n_groups"])
    n = np.bincount(M["i_g"], weights=M["i_w"], minlength=G); k = np.bincount(M["i_g"], weights=M["i_w"] * (cl >= sp["legal"] - 1e-6), minlength=G)
    assert np.allclose(n, np.round(n)) and np.allclose(k, np.round(k)) and (n > 0).all() and (k <= n).all()
    X = dict(n=np.round(n).astype(int), k=np.round(k).astype(int), g_s=np.asarray(M["g_s"]), g_t=np.asarray(M["g_t"]),
             g_prot=np.asarray(M["g_prot"]), g_post=np.asarray(M["g_post"]),
             st_prog=np.asarray(M["st_prog"]), st_mpa=np.asarray(M["st_mpa"]), st_prot=np.asarray(M["st_prot"], dtype=float),
             st_region=np.asarray(M["st_region"]), W=np.asarray(M["st_cluster_weights"], dtype=float),
             grid_after=np.asarray(M["grid_after"], dtype=float), grid_B=np.asarray(M["grid_B"], dtype=float),
             grid_age=np.asarray(M["grid_age"], dtype=float), mpa_ba=np.asarray(M["mpa_ba"]),
             programs=list(D["programs"]), mpas=list(D["mpas"]), relabelled=D.get("relabelled"))
    assert X["grid_B"].shape[-1] == len(KNOTS) - 1
    return X


def model(X, curve="rw", obs=True):
    import jax.numpy as jnp, numpyro, numpyro.distributions as dist
    from jax.scipy.special import expit
    HN = dist.HalfNormal
    S, Mn = X["W"].shape; T = X["grid_after"].shape[0]; J = X["grid_B"].shape[-1]
    P = int(X["st_prog"].max()) + 1; R = int(X["st_region"].max()) + 1
    mu = numpyro.sample("mu", dist.Normal(-1.0, 2.0).expand([P]))
    c = mu[X["st_prog"]] + numpyro.sample("sigma_station", HN(1.5)) * numpyro.sample("z_station", dist.Normal(0, 1).expand([S]))
    mu_lam = numpyro.sample("mu_lambda", dist.Normal(0, 1.0)); s_lam = numpyro.sample("sigma_lambda", HN(1.0))
    z_lam = numpyro.sample("z_lambda", dist.Normal(0, 1).expand([Mn]))
    lam = jnp.where(jnp.asarray(X["mpa_ba"]) == 1, mu_lam + s_lam * z_lam, 3.0 * z_lam)   # free offset without a baseline, as the mass layer
    numpyro.deterministic("lam", lam)
    c = c + X["st_prot"] * lam[X["st_mpa"]]
    gam = numpyro.sample("sigma_region_year", HN(1.0)) * numpyro.sample("z_region_year", dist.Normal(0, 1).expand([R, T]))
    e = numpyro.sample("sigma_station_year", HN(1.0)) * numpyro.sample("z_station_year", dist.Normal(0, 1).expand([T, S]))
    chi = jnp.cumsum(numpyro.sample("sigma_cluster", HN(0.3)) * numpyro.sample("z_cluster", dist.Normal(0, 1).expand([Mn, T])), axis=1)
    chi = (chi - chi.mean(1, keepdims=True)).T @ X["W"].T
    if curve == "piecewise":
        inc = numpyro.sample("sigma_curve", HN(0.7)) * numpyro.sample("z_curve", dist.Normal(0, 1).expand([J]))
    else:
        first = numpyro.sample("inc_first", dist.Normal(0, 1.0))
        s_inc = numpyro.sample("sigma_curve", HN(0.5))
        inc = first + jnp.concatenate([jnp.zeros(1), jnp.cumsum(s_inc * numpyro.sample("z_curve", dist.Normal(0, 1).expand([J - 1])))])
    numpyro.deterministic("inc", inc)
    Dm = numpyro.sample("tau_D", HN(1.0)) * numpyro.sample("z_D", dist.Normal(0, 1).expand([Mn]))
    eta = c[None, :] + gam[X["st_region"]].T + e + chi + X["grid_after"] * (X["grid_B"] @ inc + Dm[X["st_mpa"]][None, :] * X["grid_age"] / 10.0)
    p = jnp.clip(expit(eta[X["g_t"], X["g_s"]]), 1e-6, 1 - 1e-6)
    kappa = numpyro.sample("kappa", dist.LogNormal(np.log(20.0), 1.5))
    e10 = jnp.asarray(basis_row(10.0)) @ inc
    numpyro.deterministic("E10", e10)
    base = mu[np.unique(X["st_prog"])].mean()        # programs with stations in this response
    numpyro.deterministic("share_ref", expit(base)); numpyro.deterministic("share_prot10", expit(base + e10))
    numpyro.sample("y", dist.BetaBinomial(p * kappa, (1 - p) * kappa, total_count=X["n"]), obs=X["k"] if obs else None)


def shares(X, k):
    """Legal share by program x role x period, and the after-period protected-minus-reference contrast. k: (..., G)."""
    k = np.atleast_2d(k).astype(float); out = {}
    prog = X["st_prog"][X["g_s"]]
    for pi, pn in enumerate(X["programs"]):
        for r, rn in ((1, "protected"), (0, "reference")):
            for q, qn in ((0, "before"), (1, "after")):
                m = (prog == pi) & (X["g_prot"] == r) & (X["g_post"] == q)
                if X["n"][m].sum() >= 20:
                    out[f"share|{pn}|{rn}|{qn}"] = k[:, m].sum(1) / X["n"][m].sum()
    a = X["g_post"] == 1; pr = a & (X["g_prot"] == 1); rf = a & (X["g_prot"] == 0)
    out["contrast_after_protected_minus_reference"] = k[:, pr].sum(1) / X["n"][pr].sum() - k[:, rf].sum(1) / X["n"][rf].sum()
    return out


def simulate(X, src, effect, seed):
    """Fresh random effects and counts on the real design at the fitted variance levels (posterior means in src)."""
    rng = np.random.default_rng(seed); pm = src["post_mean"]; S, Mn = X["W"].shape; T = X["grid_after"].shape[0]
    inc = np.asarray(pm["inc"]) if effect == "fitted" else np.zeros(len(pm["inc"]))
    c = np.asarray(pm["mu"])[X["st_prog"]] + pm["sigma_station"] * rng.normal(size=S)
    lam = np.asarray(pm["lam"])                      # the fitted protected offsets (no baseline to redraw them from)
    assert len(lam) == Mn
    c = c + X["st_prot"] * lam[X["st_mpa"]]
    R = int(X["st_region"].max()) + 1
    gam = pm["sigma_region_year"] * rng.normal(size=(R, T)); e = pm["sigma_station_year"] * rng.normal(size=(T, S))
    chi = np.cumsum(pm["sigma_cluster"] * rng.normal(size=(Mn, T)), axis=1); chi = (chi - chi.mean(1, keepdims=True)).T @ X["W"].T
    Dm = pm["tau_D"] * rng.normal(size=Mn)
    eta = c[None, :] + gam[X["st_region"]].T + e + chi + X["grid_after"] * (X["grid_B"] @ inc + Dm[X["st_mpa"]][None, :] * X["grid_age"] / 10.0)
    p = np.clip(1 / (1 + np.exp(-eta[X["g_t"], X["g_s"]])), 1e-6, 1 - 1e-6)
    k = rng.binomial(X["n"], rng.beta(p * pm["kappa"], (1 - p) * pm["kappa"]))
    return dict(X, k=k), dict(E10=float(basis_row(10.0) @ inc), effect=effect, source=src.get("name"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["fit", "simulate"])
    ap.add_argument("--curve", default="rw", choices=["rw", "piecewise"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--chains", type=int, default=4); ap.add_argument("--cpus", type=int, default=4)
    ap.add_argument("--warmup", type=int, default=2000); ap.add_argument("--samples", type=int, default=2000)
    ap.add_argument("--accept", type=float, default=0.95); ap.add_argument("--depth", type=int, default=10)
    ap.add_argument("--omit-mpa", action="append", default=[])
    ap.add_argument("--permute-seed", type=int, default=None); ap.add_argument("--space-placebo-seed", type=int, default=None)
    ap.add_argument("--ppc", type=int, default=0, help="posterior draws for the predictive check")
    ap.add_argument("--sim-from", default=None); ap.add_argument("--sim-effect", default="fitted", choices=["fitted", "null"])
    ap.add_argument("--taxon", default="lob", choices=["lob", "shp"])
    ap.add_argument("--name", required=True); ap.add_argument("--uses", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import numpyro
    numpyro.set_host_device_count(a.cpus)
    import jax
    from numpyro.infer import MCMC, NUTS, Predictive, init_to_uniform
    from numpyro.diagnostics import summary
    t0 = time.time()
    X = build(a.uses, omit_mpa=a.omit_mpa, permute_seed=a.permute_seed, space_placebo_seed=a.space_placebo_seed, taxon=a.taxon)
    truth = None
    if a.mode == "simulate":
        src = json.loads(Path(a.sim_from).read_text())
        assert src["curve"] == a.curve and src["mpas"] == X["mpas"]
        X, truth = simulate(X, src, a.sim_effect, a.seed)
    mc = MCMC(NUTS(model, init_strategy=init_to_uniform(radius=0.5), target_accept_prob=a.accept, max_tree_depth=a.depth),
              num_warmup=a.warmup, num_samples=a.samples, num_chains=a.chains, chain_method="parallel", progress_bar=False)
    mc.run(jax.random.PRNGKey(a.seed), X, a.curve)
    by = mc.get_samples(group_by_chain=True); ex = mc.get_extra_fields(group_by_chain=True)
    skip = {"y"}
    sm = summary({k: np.asarray(v) for k, v in by.items() if k not in skip and not k.startswith("z_")}, prob=0.9, group_by_chain=True)
    zs = summary({k: np.asarray(v) for k, v in by.items() if k.startswith("z_")}, prob=0.9, group_by_chain=True)
    rh = {k: float(np.nanmax(np.atleast_1d(v["r_hat"]))) for k, v in {**sm, **zs}.items() if k not in ("share_ref", "share_prot10", "lam")}
    ne = {k: float(np.nanmin(np.atleast_1d(v["n_eff"]))) for k, v in {**sm, **zs}.items() if k not in ("share_ref", "share_prot10", "lam")}
    worst = max(rh, key=rh.get)
    div = int(np.asarray(mc.get_extra_fields()["diverging"]).sum()) if "diverging" in mc.get_extra_fields() else 0
    flat = mc.get_samples()
    def q(name):
        v = np.asarray(flat[name]); return {"mean": float(v.mean()), "std": float(v.std()), "5.0%": float(np.quantile(v, .05)),
                                            "95.0%": float(np.quantile(v, .95)), "q025": float(np.quantile(v, .025)), "q975": float(np.quantile(v, .975)),
                                            "prob_positive": float((v > 0).mean()), "n_eff": float(sm[name]["n_eff"]), "r_hat": float(sm[name]["r_hat"])}
    scal = ["sigma_station", "sigma_lambda", "mu_lambda", "sigma_region_year", "sigma_station_year", "sigma_cluster", "sigma_curve", "tau_D", "kappa"]
    r = dict(name=a.name, mode=a.mode, curve=a.curve, seed=a.seed, chains=a.chains, samples=a.samples, warmup=a.warmup, thin=1,
             worst_rhat=rh[worst], worst_rhat_site=worst, min_neff=min(ne.values()), divergences=div,
             E10=q("E10"), share_ref=q("share_ref"), share_prot10=q("share_prot10"),
             inc_mean=np.asarray(flat["inc"]).mean(0).tolist(),
             scalars={k: q(k) for k in scal},
             post_mean=dict({k: float(np.asarray(flat[k]).mean()) for k in scal}, mu=np.asarray(flat["mu"]).mean(0).tolist(),
                            inc=np.asarray(flat["inc"]).mean(0).tolist(), lam=np.asarray(flat["lam"]).mean(0).tolist()),
             n_groups=int(len(X["n"])), n_animals=int(X["n"].sum()), n_legal=int(X["k"].sum()), stations=int(X["W"].shape[0]),
             mpas=X["mpas"], omit_mpa=a.omit_mpa, permute_seed=a.permute_seed, space_placebo_seed=a.space_placebo_seed,
             relabelled=X.get("relabelled"), taxon=a.taxon, legal_size=SPEC[a.taxon]["legal"], legal_unit=SPEC[a.taxon]["unit"], seconds=round(time.time() - t0))
    if truth is not None:
        r["truth"] = truth; r["covered90"] = bool(r["E10"]["5.0%"] <= truth["E10"] <= r["E10"]["95.0%"])
        r["excludes_zero90"] = bool(r["E10"]["5.0%"] > 0 or r["E10"]["95.0%"] < 0)
    if a.ppc:
        n_all = a.chains * a.samples; idx = np.linspace(0, n_all - 1, min(a.ppc, n_all)).astype(int)
        sub = {k: v[idx] for k, v in flat.items() if k not in ("E10", "inc", "lam", "share_ref", "share_prot10")}
        rep = np.asarray(Predictive(model, posterior_samples=sub, return_sites=["y"])(jax.random.PRNGKey(a.seed + 11), X, a.curve, False)["y"])
        o = shares(X, X["k"]); rp = shares(X, rep); pc = {}
        for kk in o:
            lo, hi = np.quantile(rp[kk], [.05, .95]); pc[kk] = dict(observed=float(o[kk][0]), lo=float(lo), hi=float(hi), median=float(np.median(rp[kk])),
                                                                    outside=bool(o[kk][0] < lo or o[kk][0] > hi))
        r["ppc"] = pc
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"{a.name}.json").write_text(json.dumps(r))
    print(a.name, "seconds", r["seconds"], "div", div, "worst_rhat", round(r["worst_rhat"], 4), worst, "min_neff", round(r["min_neff"]),
          "E10", round(r["E10"]["mean"], 3), [round(r["E10"]["5.0%"], 3), round(r["E10"]["95.0%"], 3)])


if __name__ == "__main__":
    main()
