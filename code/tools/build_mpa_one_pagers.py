#!/usr/bin/env python3
"""One page per MPA: what was measured, what the evidence for an effect is, and how large (5 Dec 2026). Review only.

Source: the integrated review (outputs/integrated_review_20261103/): annual protected/reference log ratios and the
per-history joint-model terms. No new model is fitted. Wording follows one rule, fixed here before any page was read:

  Before-after histories (three or more matched years before protection):
      estimate = average change in the log ratio over the observed post years, relative to a flat baseline.
  Post-only histories: estimate = slope of the log ratio per year after protection. This can show a trend,
      not a change at protection, and cannot separate protection from habitat.
  Model check: 95% interval excludes zero in the main fit (estimated AR1) and at fixed AR 0, 0.3 and 0.6, same sign.
  Simple check, computed here from the annual log ratios: after-minus-before mean difference (before-after) or
      least-squares slope on years since protection (post-only), Newey-West standard error (lag 3), t interval.
  clear       both checks exclude zero with the same sign
  suggestive  exactly one does
  no clear change   neither
  Amended after the first build, before any page was circulated: the integrated review estimates the process
  variance at zero in 60% of its main model groups, which makes those model intervals too narrow (Scorpion KFM
  lobster: 24x to 32x). The simple check was added so that no grade rests on such an interval alone; flagged
  rows carry a double dagger. Effect of the amendment: clear fell from 17 to 14 histories; suggestive rose from
  26 to 57, because a history where only the simple check excludes zero now counts as suggestive.
  "expected" direction: up for lobster, sheephead and kelp; down for urchins.
  A before-after history is flagged when the pre-protection slope's 95% interval excludes zero.
"""
from pathlib import Path
import textwrap
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parents[2]
IR = ROOT / "outputs/integrated_review_20261103"
OUT = ROOT / "outputs/mpa_one_pagers_20261205"; OUT.mkdir(exist_ok=True)
NAME = {"P. interruptus": "Lobster", "S. pulcher": "Sheephead", "M. franciscanus": "Red urchin", "S. purpuratus": "Purple urchin", "M. pyrifera": "Kelp"}
EXPECT = {"Lobster": 1, "Sheephead": 1, "Kelp": 1, "Red urchin": -1, "Purple urchin": -1}
ORDER = ["Lobster", "Sheephead", "Red urchin", "Purple urchin", "Kelp"]
ICONS = Path(__import__("os").environ.get("MPA_ICON_DIR", ROOT / "tmp/icons"))   # EEMB 106 pencil illustrations (3 Dec 2026); pages build without them
COL = {"PISCO": "#1b6ca8", "KFM": "#c8553d", "LTER": "#3a7d44", "Landsat": "#7b6d8d"}


def excl(lo, hi):
    return (lo > 0) | (hi < 0)


def hac(x, y, lag=3):
    """OLS of y on [1, x] with a Newey-West (Bartlett) covariance; returns slope, 95% t interval."""
    from scipy import stats
    n = len(y)
    if n < 4 or np.std(x) == 0:
        return np.nan, np.nan, np.nan
    X = np.c_[np.ones(n), x]; b = np.linalg.lstsq(X, y, rcond=None)[0]; u = y - X @ b
    L = min(lag, n - 2); Xu = X * u[:, None]; S = Xu.T @ Xu
    for l in range(1, L + 1):
        G = Xu[l:].T @ Xu[:-l]; S += (1 - l / (L + 1)) * (G + G.T)
    XtXi = np.linalg.inv(X.T @ X); V = XtXi @ S @ XtXi * n / (n - 2)
    se = np.sqrt(V[1, 1]); t = stats.t.ppf(0.975, n - 2)
    return b[1], b[1] - t * se, b[1] + t * se


def evidence():
    j = pd.read_csv(IR / "joint_model_results.csv")
    an = pd.read_csv(IR / "annual_values.csv"); an = an[an.response_supported & np.isfinite(an.ln_ratio)]
    dg = pd.read_csv(IR / "joint_model_diagnostics.csv"); dg = dg[dg.analysis == "estimated_AR1"].set_index(["Source", "Taxa", "Resp", "model"]).boundary
    rows = []
    for sid, g in j.groupby("series_id"):
        ba = g[(g.model == "flat_before_after") & (g.term == "average_observed_post_change")]
        if len(ba):
            use, design, unit = ba, "before-after", "average change after protection"
        else:
            use, design, unit = g[(g.model == "post_trend") & (g.term == "recovery_slope")], "post-only", "trend per year after protection"
        if not len(use):
            continue
        main = use[use.analysis == "estimated_AR1"]
        fixed = use[(use.analysis == "fixed_AR1") & use.rho.round(2).isin([0.0, 0.3, 0.6])]
        if not len(main):
            main = fixed[fixed.rho.round(2) == 0.0]
        m = main.iloc[0]
        main_ex = bool(excl(m.low, m.high)); fixed_ex = bool(len(fixed) >= 3 and excl(fixed.low, fixed.high).all())
        same_sign = bool((np.sign(fixed.estimate) == np.sign(m.estimate)).all()) if len(fixed) else True
        model_ok = main_ex and fixed_ex and same_sign
        d_ = an[an.series_id == sid].sort_values("year")
        if design == "before-after":
            s_est, s_lo, s_hi = hac((d_.t >= 0).astype(float).values, d_.ln_ratio.values)
        else:
            d_ = d_[d_.t >= 0]; s_est, s_lo, s_hi = hac(d_.t.values.astype(float), d_.ln_ratio.values)
        simple_ok = bool(np.isfinite(s_lo) and excl(s_lo, s_hi) and np.sign(s_est) == np.sign(m.estimate))
        grade = "clear" if (model_ok and simple_ok) else "suggestive" if (model_ok or simple_ok) else "no clear change"
        bkey = (m.Source, m.Taxa, m.Resp, "flat_before_after" if design == "before-after" else "post_trend")
        narrow = bool(dg.get(bkey, False))
        pre = g[(g.model == "pretrend_sensitivity") & (g.term == "pre_slope") & (g.analysis == "estimated_AR1")]
        pre_flag = bool(len(pre) and excl(pre.low.iloc[0], pre.high.iloc[0]))
        ps = g[(g.model == "pretrend_sensitivity") & (g.term == "average_observed_post_change") & (g.analysis == "estimated_AR1")]
        slope = g[(g.model == "post_trend") & (g.term == "recovery_slope") & (g.analysis == "estimated_AR1")]
        taxon = NAME[m.Taxa]; d = int(np.sign(m.estimate))
        rows.append(dict(MPA=m.MPA, taxon=taxon, response={"Den": "density", "Bio": "biomass"}[m.Resp], program=m.Source, series_id=sid,
                         design=design, quantity=unit, before_years=int(m.before_years), after_years=int(m.after_years),
                         estimate=m.estimate, low=m.low, high=m.high, ratio=np.exp(m.estimate), ratio_low=np.exp(m.low), ratio_high=np.exp(m.high),
                         ar_rho=m.rho, model_check=model_ok, simple_estimate=s_est, simple_low=s_lo, simple_high=s_hi, simple_check=simple_ok,
                         model_variance_at_zero=narrow, grade=grade, direction="up" if d > 0 else "down",
                         expected_direction=bool(d == EXPECT[taxon]), pretrend_flag=pre_flag,
                         with_pretrend_estimate=ps.estimate.iloc[0] if len(ps) else np.nan,
                         with_pretrend_low=ps.low.iloc[0] if len(ps) else np.nan, with_pretrend_high=ps.high.iloc[0] if len(ps) else np.nan,
                         post_slope=slope.estimate.iloc[0] if len(slope) else np.nan, post_slope_low=slope.low.iloc[0] if len(slope) else np.nan,
                         post_slope_high=slope.high.iloc[0] if len(slope) else np.nan))
    e = pd.DataFrame(rows)
    e["taxon"] = pd.Categorical(e.taxon, ORDER, ordered=True)
    return e.sort_values(["MPA", "taxon", "response", "program"]).reset_index(drop=True)


def pct(x):
    v = 100 * (np.exp(x) - 1)
    return f"{v:+.0f}%" if abs(v) < 1000 else f"{np.exp(x):.0f}x"


def sentence(r):
    if r.design == "before-after":
        s = f"{pct(r.estimate)} ({pct(r.low)} to {pct(r.high)})"
    else:
        s = f"{pct(r.estimate)}/yr ({pct(r.low)} to {pct(r.high)})"
    return s


def icon(fig, taxon, x, y, h, right=False, maxw=None):
    f = ICONS / f"{taxon.lower().replace(' ', '_')}.png"
    if not f.exists():
        return 0.0
    im = plt.imread(f); w = h * im.shape[1] / im.shape[0] * 11 / 8.5
    if maxw and w > maxw:
        y += (h - h * maxw / w) / 2; h *= maxw / w; w = maxw
    ax = fig.add_axes([x - w if right else x, y, w, h]); ax.imshow(im); ax.axis("off")
    return w


_MAP = {}
DEM_SVC = "https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer/exportImage"
DEM_CACHE = ROOT / "tmp/moderators/map_dem"
# Palette and symbols follow the paper's Figure 1 (code/R/11_figures.R), which is read here, not changed.
OCEAN = ["#D6E8F0", "#8FBDD6", "#5A8DB8", "#1A4A7A"]; LAND = ["#C4B9A0", "#E8DCC8", "#F5F0E1", "#FEFCF7"]
SHAPE = {"KFM": "s", "LTER": "o", "PISCO": "^"}; INSIDE, OUTSIDE = "#2A7B8E", "#8C7B6A"


def dem(tag, x0, x1, y0, y1, nx):
    """Elevation (m, negative below sea level) from NOAA NCEI's DEM mosaic for a lon/lat box; cached GeoTIFF."""
    import rasterio, urllib.parse, urllib.request
    DEM_CACHE.mkdir(parents=True, exist_ok=True)
    f = DEM_CACHE / f"{tag}_{nx}.tif"
    if not f.exists():
        ny = int(round(nx * (y1 - y0) / (x1 - x0) * 1.2))
        q = dict(bbox=f"{x0},{y0},{x1},{y1}", bboxSR=4326, imageSR=4326, size=f"{nx},{ny}", format="tiff", pixelType="F32",
                 interpolation="RSP_BilinearInterpolation", f="image")
        with urllib.request.urlopen(DEM_SVC + "?" + urllib.parse.urlencode(q), timeout=90) as r:
            f.write_bytes(r.read())
    with rasterio.open(f) as r:
        z = r.read(1).astype(float)
    z[np.abs(z) > 1e4] = np.nan
    return z


def basemap(ax, z, ext, zmax):
    from matplotlib.colors import LinearSegmentedColormap, LightSource
    sea = np.where(z < 0, -z, np.nan); land = np.where(z >= 0, z, np.nan)
    ax.imshow(sea, extent=ext, cmap=LinearSegmentedColormap.from_list("o", OCEAN), vmin=0, vmax=zmax, interpolation="nearest", aspect="auto")
    hs = LightSource(azdeg=315, altdeg=35).hillshade(np.nan_to_num(np.where(z >= 0, z, 0)), vert_exag=0.02 if zmax > 500 else 2)
    ax.imshow(np.where(np.isfinite(land), hs, np.nan), extent=ext, cmap=LinearSegmentedColormap.from_list("l", LAND), vmin=0, vmax=1, interpolation="nearest", aspect="auto")
    xs = np.linspace(ext[0], ext[1], z.shape[1]); ys = np.linspace(ext[3], ext[2], z.shape[0])
    lev = [-1000, -200] if zmax > 500 else [-60, -30, -10]
    ax.contour(xs, ys, np.nan_to_num(z, nan=0.0), levels=lev, colors="white", linewidths=0.25, alpha=0.45, linestyles="solid")
    ax.contour(xs, ys, np.nan_to_num(z, nan=0.0), levels=[0], colors="#3D3D3D", linewidths=0.5)


def locator(fig, mpa, lat0, lon0):
    """Regional locator and a close-up with bathymetry, the MPA boundary and the diver stations."""
    if not _MAP:
        m = gpd.read_file(ROOT / "data/external/tom_bell_2026-10-20/02_MPA_CA.shp"); _MAP["mpa"] = m[m.Study_Regi.isin(["SCSR", "CCSR"])]
        _MAP["st"] = pd.read_csv(ROOT / "outputs/env_moderators_20261205/station_env_all.csv")
        _MAP["reg"] = dem("region", -120.75, -116.95, 32.4, 34.75, 520)
    mp, st = _MAP["mpa"], _MAP["st"]
    norm = lambda t: str(t).lower().replace(" 2003", "").replace(" 1978", "").replace(" pt ", " point ").replace(" rk ", " rock ").replace(" (no-take)", "").replace("'", "")
    poly = mp[mp.NAME.map(norm) == norm(mpa)]
    s = st[st.MPA == mpa]
    if len(poly):
        c = poly.geometry.union_all().centroid; lon0, lat0 = c.x, c.y
    a1 = fig.add_axes([0.615, 0.868, 0.185, 0.105])
    basemap(a1, _MAP["reg"], (-120.75, -116.95, 32.4, 34.75), 3000)
    mp.plot(ax=a1, facecolor="#5A6A7A", edgecolor="none", alpha=0.55)
    a1.plot(lon0, lat0, marker="*", ms=10, color="#F2C14E", mec="k", mew=0.5, zorder=5)
    a1.set_xlim(-120.75, -116.95); a1.set_ylim(32.4, 34.75)
    a2 = fig.add_axes([0.805, 0.868, 0.15, 0.105])
    xs = list(s.lon) + ([poly.total_bounds[0], poly.total_bounds[2]] if len(poly) else [lon0 - 0.03, lon0 + 0.03])
    ys = list(s.lat) + ([poly.total_bounds[1], poly.total_bounds[3]] if len(poly) else [lat0 - 0.03, lat0 + 0.03])
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    half = max((max(xs) - min(xs)) / 2 * 1.2, (max(ys) - min(ys)) / 2 * 1.2 * 1.2 * 0.15 / 0.105 * 8.5 / 11, 0.02)
    hy = half / 1.2 * 0.105 / 0.15 * 11 / 8.5
    ext = (cx - half, cx + half, cy - hy, cy + hy)
    try:
        z = dem("zoom_" + norm(mpa).replace(" ", "_"), ext[0], ext[1], ext[2], ext[3], 380)
        basemap(a2, z, ext, max(60.0, float(np.nanpercentile(np.where(z < 0, -z, np.nan), 98))))
    except Exception as err:
        print("no close-up elevation for", mpa, str(err)[:60]); a2.set_facecolor(OCEAN[0])
    if len(poly): poly.plot(ax=a2, facecolor="#5A6A7A55", edgecolor="#2f3b47", lw=0.9)
    for role, col, lab in (("reference", OUTSIDE, "reference"), ("mpa", INSIDE, "protected")):
        for prog, mk in SHAPE.items():
            d = s[(s.role == role) & (s.program == prog)]
            if len(d): a2.scatter(d.lon, d.lat, s=13, c=col, marker=mk, edgecolors="white", linewidths=0.5, zorder=5)
        if (s.role == role).any(): a2.scatter([], [], s=13, c=col, marker="o", edgecolors="white", linewidths=0.5, label=lab)
    a2.set_xlim(ext[0], ext[1]); a2.set_ylim(ext[2], ext[3])
    km = 5 if half * 2 * 92 > 15 else 2 if half * 2 * 92 > 6 else 1
    x0 = cx - half * 0.9; y0 = cy - hy * 0.88; a2.plot([x0, x0 + km / 92.0], [y0, y0], color="k", lw=1.2); a2.text(x0, y0 + hy * 0.07, f"{km} km", fontsize=5)
    if len(s):
        lg = a2.legend(fontsize=4.8, frameon=True, loc="upper right", handletextpad=0.1, borderpad=0.25, framealpha=0.8, edgecolor="none")
    a1.add_patch(plt.Rectangle((cx - half, cy - hy), 2 * half, 2 * hy, fill=False, ec="k", lw=0.5))
    for a in (a1, a2):
        a.set_xticks([]); a.set_yticks([]); a.set_aspect("auto")
        for sp in a.spines.values(): sp.set_linewidth(0.5); sp.set_color("#3D3D3D")


GOOD, BAD, GREY = "#1f7a8c", "#c8553d", "#a9a9a9"


def fold(x):
    """Log ratio to plain words: +35%, 4.2x, or one-fifth style divisor."""
    r = float(np.exp(x))
    if r >= 10: return f"{r:.0f}×" if r < 1000 else ">1000×"
    if r >= 2: return f"{r:.1f}×"
    if r <= 0.1: return f"÷{1 / r:.0f}" if r > 0.001 else "÷>1000"
    if r <= 0.5: return f"÷{1 / r:.1f}"
    return f"{100 * (r - 1):+.0f}%"


def shown(r):
    """Estimate and interval shown on the page, as a change over ten years for post-only rows.
    Where the review model put process variance at zero, the simple-check interval is shown instead."""
    k = 1.0 if r.design == "before-after" else 10.0
    if r.model_variance_at_zero and np.isfinite(r.simple_low):
        return k * r.simple_estimate, k * r.simple_low, k * r.simple_high
    return k * r.estimate, k * r.low, k * r.high


def tone(r):
    if r.grade == "no clear change": return GREY
    return GOOD if r.expected_direction else BAD


def species_verdict(g):
    """One line per species: the strongest grade among its data series; 'mixed' if clear series disagree in direction."""
    cl = g[g.grade == "clear"]; sg = g[g.grade == "suggestive"]
    if len(cl):
        if cl.direction.nunique() > 1: return "Mixed", "↕", BAD, cl.iloc[0]
        r = cl.iloc[0]; return ("Clear increase" if r.direction == "up" else "Clear decrease"), ("▲" if r.direction == "up" else "▼"), tone(r), r
    if len(sg):
        d = sg.direction.mode().iloc[0]; r = sg[sg.direction == d].iloc[0]
        return ("Possible increase" if d == "up" else "Possible decrease"), ("△" if d == "up" else "▽"), tone(r), r
    return "No clear change", "–", GREY, g.iloc[0]


def page(pdf, mpa, e, an, env, meta):
    g = e[e.MPA == mpa]; a = an[(an.MPA == mpa) & an.response_supported & an.series_id.isin(g.series_id)]
    fig = plt.figure(figsize=(8.5, 11)); fig.subplots_adjust(left=0.07, right=0.95)
    T = int(a.MPA_Start.iloc[0]) if len(a) else None
    v = env.loc[mpa] if mpa in env.index else None
    fig.text(0.07, 0.955, mpa, fontsize=17, weight="bold")
    bits = [f"Protected {T}" if T else ""]
    if mpa in meta.index:
        mm = meta.loc[mpa]; bits += ["Channel Islands: " + str(mm.ChannelIsland) if isinstance(mm.ChannelIsland, str) else "Mainland"]
    if v is not None and np.isfinite(v.Hectares):
        bits.append(f"{v.Hectares:,.0f} ha")
    progs = ", ".join(sorted(g.program.unique()))
    fig.text(0.07, 0.938, " · ".join([b for b in bits if b]), fontsize=9, color="#333")
    fig.text(0.07, 0.924, f"Data: {progs}", fontsize=8.5, color="#333")
    # headline: what changed, in words
    cl = g[g.grade == "clear"]; ba = g[g.design == "before-after"]
    if len(cl):
        items = [f"{r.taxon.lower()} {r.response} {'up' if r.direction == 'up' else 'down'}" for r in cl.itertuples()]
        head = "Clear change: " + "; ".join(dict.fromkeys(items)) + "."
    elif (g.grade == "suggestive").any():
        head = "No clear change. Some data series hint at one."
    else:
        head = "No clear change in any data series."
    fig.text(0.07, 0.908, textwrap.fill(head, 44), fontsize=10.5, va="top", weight="bold", color="#111", linespacing=1.15)
    fig.text(0.07, 0.862, f"{len(g)} data series: {len(ba)} with years before and after protection, {len(g) - len(ba)} after only.", fontsize=7.6, color="#555")
    if mpa in meta.index: locator(fig, mpa, meta.loc[mpa].Lat, meta.loc[mpa].Lon)
    # setting
    if v is not None:
        def rk(c):
            x = env[c].rank(pct=True)[mpa]; return "low" if x <= 1 / 3 else "high" if x > 2 / 3 else "middle"
        s = (f"Setting (rank among 17 MPAs): sea-surface temperature {v.sst_c_all:.1f} °C ({rk('sst_c_all')}); wave height {v.wave_hsmax_m_all:.1f} m ({rk('wave_hsmax_m_all')}); "
             f"stations {int(v.n_stations_mpa)} protected, {int(v.n_stations_reference)} reference")
        if np.isfinite(v.relief_index_all):
            s += f"; diver relief {v.relief_index_all:.2f} of 3 ({rk('relief_index_all')}), protected minus reference {v.relief_index_diff:+.2f}"
        fig.text(0.07, 0.855, textwrap.fill(s + ".", 150), fontsize=6.6, color="#555", va="top")
    else:
        fig.text(0.07, 0.852, "Setting: satellite canopy only; no diver stations in the joint model, so no station layers.", fontsize=8.5, color="#333")
    # species tiles: one verdict per species
    present = [t for t in ORDER if (g.taxon == t).any()]
    tw = 0.88 / 5
    for i, t in enumerate(present):
        word, glyph, col, r = species_verdict(g[g.taxon == t]); x = 0.07 + i * tw
        fig.patches.append(plt.Rectangle((x, 0.762), tw - 0.012, 0.058, transform=fig.transFigure, facecolor=col + "18", edgecolor=col, lw=1.0))
        icon(fig, t, x + 0.004, 0.772, 0.038, maxw=0.036)
        fig.text(x + 0.044, 0.802, t, fontsize=7.8, weight="bold", color="#111")
        fig.text(x + 0.044, 0.786, f"{glyph} {word}", fontsize=6.6, weight="bold", color=col if col != GREY else "#666")
        sub = "" if word == "No clear change" else f"{r.response} · {r.program}"
        fig.text(x + 0.044, 0.772, sub, fontsize=5.2, color="#555")
    # time series
    keys = g[["taxon", "response"]].drop_duplicates().values.tolist()
    n = len(keys); ncol = 3; nrow = int(np.ceil(n / ncol))
    top, h = 0.752, 0.30
    for i, (tx, rs) in enumerate(keys):
        ax = fig.add_axes([0.08 + (i % ncol) * 0.30, top - (i // ncol + 1) * (h / max(nrow, 2)) + 0.035, 0.25, h / max(nrow, 2) - 0.065])
        for _, r in g[(g.taxon == tx) & (g.response == rs)].iterrows():
            d = a[a.series_id == r.series_id].sort_values("year")
            ax.plot(d.year, d.ln_ratio, "o-", ms=2.5, lw=0.9, color=COL.get(r.program, "k"), label=r.program)
        ax.axhline(0, color="#999", lw=0.6); ax.axvline(T - 0.5, color="k", lw=0.8, ls="--")
        bb = ax.get_position(); w_ = icon(fig, tx, bb.x0, bb.y1 + 0.004, 0.026)
        fig.text(bb.x0 + w_ + 0.006, bb.y1 + 0.010, f"{tx} {rs}", fontsize=8); ax.tick_params(labelsize=6.5)
        for sp in ("top", "right"): ax.spines[sp].set_visible(False)
        if i == 0: ax.set_ylabel("log(protected / reference)", fontsize=6.5)
        ax.legend(fontsize=5.2, frameon=False, loc="upper left", ncol=3, bbox_to_anchor=(0.0, 1.0), borderpad=0, handlelength=1.2, columnspacing=0.8)
    # evidence chart: every data series on one scale
    y0 = top - h - 0.012
    fig.text(0.07, y0, "What each data series shows", fontsize=10.5, weight="bold")
    fig.text(0.07, y0 - 0.013, "Change in the protected-to-reference ratio: after vs before protection, or per decade for after-only series.", fontsize=6.4, color="#555")
    n_r = len(g); ytop = y0 - 0.036; step = min(0.0175, (ytop - 0.125) / max(n_r, 1)); ybot = ytop - step * n_r
    X0, X1, LIM = 0.385, 0.70, np.log(100.0)
    ax = fig.add_axes([X0, ybot, X1 - X0, ytop - ybot]); ax.set_xlim(-LIM, LIM); ax.set_ylim(n_r, 0); ax.set_zorder(5)
    for xv in np.log([0.01, 0.1, 10, 100]): ax.axvline(xv, color="#e6e6e6", lw=0.6)
    ax.axvline(0, color="#555", lw=0.8)
    last = None
    for i, r in enumerate(g.itertuples()):
        yc = ytop - step * (i + 0.5); col = tone(r); est, lo, hi = shown(r)
        if i % 2 == 0: fig.patches.append(plt.Rectangle((0.07, yc - step / 2), 0.88, step, transform=fig.transFigure, facecolor="#f6f6f4", edgecolor="none", zorder=0))
        if r.taxon != last:
            icon(fig, r.taxon, 0.064, yc - 0.0065, 0.013, right=True); last = r.taxon
        strong = r.grade == "clear"
        fig.text(0.075, yc, f"{r.taxon} {r.response}", fontsize=7.0, va="center", weight="bold" if strong else "normal", color="#111" if r.grade != "no clear change" else "#777")
        fig.text(0.232, yc, r.program, fontsize=6.6, va="center", color="#555")
        # years before and after as a small bar
        bx = 0.275; sc = 0.0018
        fig.patches.append(plt.Rectangle((bx + 0.045 - sc * min(r.before_years, 25), yc - 0.003), sc * min(r.before_years, 25), 0.006, transform=fig.transFigure, facecolor="#bdbdbd", edgecolor="none"))
        fig.patches.append(plt.Rectangle((bx + 0.046, yc - 0.003), sc * min(r.after_years, 25), 0.006, transform=fig.transFigure, facecolor="#555", edgecolor="none"))
        fig.text(bx + 0.046 + sc * min(r.after_years, 25) + 0.004, yc, f"{r.before_years}|{r.after_years}", fontsize=5.4, va="center", color="#777")
        # interval
        l_, h_ = max(lo, -LIM), min(hi, LIM)
        ax.plot([l_, h_], [i + 0.5] * 2, color=col, lw=2.2 if strong else 1.4, alpha=1 if r.grade != "no clear change" else 0.7, solid_capstyle="butt")
        if lo < -LIM: ax.plot(-LIM, i + 0.5, marker="<", ms=3.5, color=col, clip_on=False)
        if hi > LIM: ax.plot(LIM, i + 0.5, marker=">", ms=3.5, color=col, clip_on=False)
        ax.plot(np.clip(est, -LIM, LIM), i + 0.5, marker="o" if r.design == "before-after" else "D", ms=5.5 if strong else 4.2, color=col,
                mfc=col if r.design == "before-after" else "white", mew=1.1)
        word = {"clear": "Clear", "suggestive": "Possible", "no clear change": "No clear change"}[r.grade]
        if r.grade != "no clear change": word += " increase" if r.direction == "up" else " decrease"
        flag = ("†" if r.pretrend_flag else "") + ("‡" if r.model_variance_at_zero else "")
        fig.text(0.715, yc, f"{fold(est)}", fontsize=7.6, va="center", weight="bold" if strong else "normal", color=col if r.grade != "no clear change" else "#777")
        fig.text(0.762, yc, f"{fold(lo)} to {fold(hi)}", fontsize=5.6, va="center", color="#777")
        fig.text(0.845, yc, word + (" " + flag if flag else ""), fontsize=6.6, va="center", weight="bold" if strong else "normal", color=col if r.grade != "no clear change" else "#777")
    ax.set_yticks([]); ax.set_xticks(np.log([0.01, 0.1, 1, 10, 100])); ax.set_xticklabels(["÷100", "÷10", "no change", "×10", "×100"], fontsize=5.8)
    ax.tick_params(length=2, pad=1); ax.patch.set_alpha(0)
    for sp in ax.spines.values(): sp.set_visible(False)
    fig.text(0.232, ytop + 0.004, "Data", fontsize=6.2, color="#555"); fig.text(0.275, ytop + 0.004, "Years before | after", fontsize=6.2, color="#555")
    fig.text(0.715, ytop + 0.004, "Change", fontsize=6.2, color="#555"); fig.text(0.762, ytop + 0.004, "95% interval", fontsize=6.2, color="#555"); fig.text(0.845, ytop + 0.004, "Reading", fontsize=6.2, color="#555")
    ly = ybot - 0.032
    for x, col, t in ((0.07, GOOD, "change in the expected direction"), (0.27, BAD, "change against expectation"), (0.44, GREY, "no clear change")):
        fig.patches.append(plt.Rectangle((x, ly), 0.012, 0.007, transform=fig.transFigure, facecolor=col, edgecolor="none")); fig.text(x + 0.016, ly, t, fontsize=6.2, color="#444")
    fig.text(0.59, ly, "● years before and after     ◇ after only (trend)", fontsize=6.2, color="#444")
    notes = ["Expected: lobster, sheephead and kelp up; urchins down. A series with years before and after shows the average change after protection. An after-only series shows a trend, "
             "given as change per decade; it cannot show a change at protection or rule out habitat differences.",
             "Clear = the review model and a simple check on the yearly values both exclude no change. Possible = one of the two. Dashed line = protection year. Maps: squares KFM, circles LTER, triangles PISCO.",
             "† a trend was already under way before protection. ‡ interval from the simple check, because the model's own interval was too narrow."]
    if mpa == "Harris Point SMR":
        notes.append("Reference caution: the San Miguel reference stations (Wyckoff Ledge, Miracle Mile) were questioned by Scott Gabara; results here are a stated limitation.")
    if mpa == "Santa Barbara Island SMR":
        notes.append("Reference caution: Webster's Arch is excluded as a reference in the joint model; this integrated-review build still includes it for sheephead.")
    fig.text(0.07, 0.085, "\n".join(textwrap.fill(n_, 175) for n_ in notes), fontsize=6.0, color="#555", va="top")
    fig.text(0.07, 0.022, "Review only, 5 Dec 2026. Source: integrated review of 3 Nov 2026 (not the paper's frozen pipeline, not the joint model).", fontsize=6.3, color="#777")
    pdf.savefig(fig); plt.close(fig)


def main():
    e = evidence()
    an = pd.read_csv(IR / "annual_values.csv")
    env = pd.read_csv(ROOT / "outputs/env_moderators_20261205/mpa_env_summary.csv", index_col=0)
    meta = pd.read_csv(ROOT / "data/harmonized/harmonized_site_metadata.csv").drop_duplicates("CA_MPA_Name_Short").set_index("CA_MPA_Name_Short")
    num = e.select_dtypes("number").columns; e[num] = e[num].round(4)
    e.to_csv(OUT / "mpa_evidence_by_response.csv", index=False)
    s = e.groupby("MPA").apply(lambda g: pd.Series(dict(
        histories=len(g), before_after=int((g.design == "before-after").sum()), clear=int((g.grade == "clear").sum()),
        clear_expected=int(((g.grade == "clear") & g.expected_direction).sum()), suggestive=int((g.grade == "suggestive").sum()),
        no_clear_change=int((g.grade == "no clear change").sum()),
        clear_responses="; ".join(f"{r.taxon} {r.response} {r.direction} ({r.program}, {r.design})" for r in g[g.grade == "clear"].itertuples()))), include_groups=False)
    s.to_csv(OUT / "mpa_evidence_summary.csv")
    with PdfPages(OUT / "MPA_one_pagers.pdf") as pdf:
        for mpa in sorted(e.MPA.unique()):
            page(pdf, mpa, e, an, env, meta)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 120)
    print(s.to_string()); print(e.grade.value_counts().to_dict(), e.groupby("design").grade.value_counts().to_dict())
    print(e[e.grade == "clear"].groupby(["taxon", "response"], observed=True).expected_direction.agg(["size", "sum"]).to_string())


if __name__ == "__main__":
    main()
