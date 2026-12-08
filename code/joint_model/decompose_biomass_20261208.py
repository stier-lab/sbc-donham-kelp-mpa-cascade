"""Decompose paper vs Bayesian disagreements (8 Dec 2026): pooling, corrected inputs, and the effect definition.
Reads tables/table_02_meta_analysis.csv, data/sumstats_final.csv and the integrated review's annual_values.csv and
model_eligibility.csv; writes outputs/joint_model_20261109/decomposition_20261208/. Review only. See that folder's README.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
IR = ROOT / "outputs" / "integrated_review_20261103"
OUT = ROOT / "outputs" / "joint_model_20261109" / "decomposition_20261208"


def dl_pool(y, se, cl):
    y = np.asarray(y, float); v = np.asarray(se, float) ** 2; k = len(y)
    w = 1 / v; mu_fe = np.sum(w * y) / w.sum(); Q = np.sum(w * (y - mu_fe) ** 2)
    c = w.sum() - np.sum(w ** 2) / w.sum(); tau2 = max(0.0, (Q - (k - 1)) / c) if k > 1 else 0.0
    ws = 1 / (v + tau2); mu = np.sum(ws * y) / ws.sum(); se_mu = np.sqrt(1 / ws.sum())
    g = pd.Series(ws * (y - mu)).groupby(np.asarray(cl)).sum().values; m = len(g)
    se_r = np.sqrt(np.sum(g ** 2)) / ws.sum() * np.sqrt(m / (m - 1)) if m > 1 else np.nan
    tq = stats.t.ppf(0.975, m - 1) if m > 1 else np.nan
    return dict(k=k, mpas=m, est=mu, lo=mu - 1.96 * se_mu, hi=mu + 1.96 * se_mu, lo_cr=mu - tq * se_r, hi_cr=mu + tq * se_r, tau2=tau2)


def history_effects(av, el):
    d = av[av.survey_eligible & av.response_supported & av.ln_ratio.notna()].copy()
    d["after"] = d.year >= d.MPA_Start; d["age"] = d.year - d.MPA_Start
    ba = set(el.loc[el.eligible_model == "before_after_and_post_trend", "series_id"])
    ok = set(el.loc[el.eligible_model != "insufficient_post_years", "series_id"])
    rows = []
    for sid, g in d[d.series_id.isin(ok)].groupby("series_id"):
        po, be = g[g.after], g[~g.after]
        if len(po) < 3:
            continue
        isba = sid in ba
        mb = be.ln_ratio.mean() if isba else 0.0
        vb = be.ln_ratio.var(ddof=1) / len(be) if isba else 0.0
        lev = po.ln_ratio.mean() - mb; se_lev = np.sqrt(po.ln_ratio.var(ddof=1) / len(po) + vb)
        X = np.c_[np.ones(len(po)), po.age.values]; yv = po.ln_ratio.values
        b = np.linalg.lstsq(X, yv, rcond=None)[0]; dfr = len(po) - 2
        s2 = np.sum((yv - X @ b) ** 2) / dfr if dfr > 0 else np.nan
        cov = s2 * np.linalg.inv(X.T @ X)
        if isba:
            x10 = np.array([1, 10.0]); gr = x10 @ b - mb; se_gr = np.sqrt(x10 @ cov @ x10 + vb)
        else:
            gr = 10 * b[1]; se_gr = 10 * np.sqrt(cov[1, 1])
        rows.append(dict(series_id=sid, MPA=g.MPA.iloc[0], Taxa=g.Taxa.iloc[0], Resp=g.Resp.iloc[0], Source=g.Source.iloc[0],
                         ba=isba, n_post=len(po), n_before=len(be), level=lev, se_level=se_lev, growth=gr, se_growth=se_gr))
    H = pd.DataFrame(rows)
    return H[np.isfinite(H.se_level) & (H.se_level > 0) & np.isfinite(H.se_growth) & (H.se_growth > 0)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    av = pd.read_csv(IR / "annual_values.csv"); el = pd.read_csv(IR / "model_eligibility.csv")
    fz = pd.read_csv(ROOT / "data" / "sumstats_final.csv")
    res = []
    for (tx, r), g in fz.groupby(["Taxa", "Resp"]):
        res.append(dict(dl_pool(g.Mean, g.SE, g.MPA), Taxa=tx, Resp=r, col="A_frozen_repooled"))
    H = history_effects(av, el)
    for (tx, r), g in H.groupby(["Taxa", "Resp"]):
        res.append(dict(dl_pool(g.level, g.se_level, g.MPA), Taxa=tx, Resp=r, col="B_corrected_level"))
        res.append(dict(dl_pool(g.growth, g.se_growth, g.MPA), Taxa=tx, Resp=r, col="C_corrected_growth"))
    pd.DataFrame(res).round(4).to_csv(OUT / "pooled_numbers_rerun.csv", index=False)
    H.round(4).to_csv(OUT / "corrected_history_effects_rerun.csv", index=False)
    print(pd.DataFrame(res).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
