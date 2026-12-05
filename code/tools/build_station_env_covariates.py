#!/usr/bin/env python3
"""Station-level environmental covariates for the joint model's stations (5 Dec 2026).

Review-only. Builds one row per station x MPA assignment from layers already held locally:
  coordinates   PISCO site table 1.11 (public); SBC MBON geolocation file (KFM, LTER)
  relief        PISCO/MLPA UPC relief and substrate classes (public, DataONE MLPA_kelpforest_upc.10); SBC LTER transect relief index
  environment   Bell et al. kelp environment NetCDF (EDI knb-lter-sbc.162): wave, nitrate, SST, NPP, depth
  design        distance to the nearest MPA boundary (CDFW MPA polygons as supplied by Tom Bell)
No response data are read; the measurement-use file supplies station names only.
Paths to sources outside this repository come from environment variables with local defaults.
"""
import json, os, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.parquet as pq
import geopandas as gpd, xarray as xr
from shapely.geometry import Point
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
HOME = Path.home()
SRC = {
    "uses": ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet",
    "site_decisions": ROOT / "outputs/methods_results_reference_20261104/site_decisions.csv",
    "pisco_dir": Path(os.environ.get("PISCO_PUBLIC_1_11", HOME / "Documents/ChatGPT/SBC-Data-Catalogue/pisco-data-catalogue/data/raw/PISCO_kelpforest.1.11")),
    "upc": Path(os.environ.get("PISCO_MLPA_UPC", ROOT / "tmp/moderators/pisco_mlpa/MLPA_kelpforest_upc.10.csv")),   # DataONE doi:10.25494/P6/MLPA_kelpforest_upc.10 (all campuses incl. VRG)
    "pisco_master": Path(os.environ.get("PISCO_MASTER_SITES", HOME / "sbc-donham-kelp-mpa-data/data/PISCO/master_site_table_Emilyedit.csv")),
    "mbon_geo": Path(os.environ.get("MBON_GEOLOCATION", HOME / "sbc-donham-kelp-mpa-data/data/MBON/SBCMBON_kelp_forest_site_geolocation_20210120_KFM_LTER.csv")),
    "lter_relief": Path(os.environ.get("LTER_RELIEF_INDEX", HOME / "sbc-kelp-fish/data/processed/transect_relief_index.csv")),
    "bell_nc": Path(os.environ.get("SBC_KELP_ENV_NETCDF", HOME / "sbc-kelp-env/CAkelpCanopyEnv_sbc162.nc")),
    "mpa_shp": ROOT / "data/external/tom_bell_2026-10-20/02_MPA_CA.shp",
}
OUT = ROOT / "outputs/env_moderators_20261205"
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_KM = 1.0      # station-scale window for the Bell pixels
RELIEF_SCORE = {"FLATREL": 0, "SLTREL": 1, "MODREL": 2, "HIREL": 3}   # 0-10 cm, 10 cm-1 m, 1-2 m, >2 m


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def stations():
    u = pq.read_table(SRC["uses"], columns=["Source", "site"]).to_pandas().drop_duplicates()
    u = u[u.Source != "Landsat"].rename(columns={"Source": "program", "site": "site_id"})
    d = pd.read_csv(SRC["site_decisions"])
    d = d[d.role.isin(["mpa", "reference"]) & (d.roster_status == "included_for_some_responses")]
    d = d[["program", "MPA", "site_id", "site_name", "role", "depth_min_m", "depth_max_m"]]
    s = u.merge(d, on=["program", "site_id"], how="left")
    return s


def coordinates(s):
    p = pd.read_csv(SRC["pisco_dir"] / "PISCO_kelpforest_site_table.1.11.csv", encoding="latin1", low_memory=False)
    pc = p.groupby("site")[["latitude", "longitude"]].median().reset_index()
    pc.columns = ["site_id", "lat", "lon"]; pc["coord_source"] = "PISCO site table 1.11"
    m = pd.read_csv(SRC["mbon_geo"])[["site_id", "Lat", "Lon"]].drop_duplicates("site_id")
    m.columns = ["site_id", "lat", "lon"]; m["coord_source"] = "SBC MBON geolocation 2021"
    ms = pd.read_csv(SRC["pisco_master"], encoding="utf-8-sig")[["site", "latitude", "longitude"]].dropna().drop_duplicates("site")
    ms.columns = ["site_id", "lat", "lon"]; ms["coord_source"] = "PISCO master site table (project copy)"
    c = pd.concat([pc, m, ms], ignore_index=True).drop_duplicates("site_id")
    return s.merge(c, on="site_id", how="left")


def upc_relief(s):
    u = pd.read_csv(SRC["upc"], encoding="latin1", low_memory=False,
                    usecols=["campus", "year", "month", "day", "site", "zone", "transect", "category", "classcode", "count"])
    u = u[u.site.isin(s.site_id) & u.category.isin(["RELIEF", "SUBSTRATE"])]
    ev = u.drop_duplicates(["site", "year", "month", "day", "zone", "transect"]).groupby("site").size().rename("upc_transect_surveys")
    yr = u.groupby("site").year.agg(upc_first_year="min", upc_last_year="max")
    w = u.groupby(["site", "category", "classcode"])["count"].sum().unstack(["category", "classcode"]).fillna(0)
    rel = w["RELIEF"]; sub = w["SUBSTRATE"]
    relp = rel.div(rel.sum(axis=1), axis=0); subp = sub.div(sub.sum(axis=1), axis=0)
    out = pd.DataFrame({
        "relief_index": sum(relp.get(k, 0) * v for k, v in RELIEF_SCORE.items()),
        "relief_pct_flat": 100 * relp.get("FLATREL", 0), "relief_pct_slight": 100 * relp.get("SLTREL", 0),
        "relief_pct_moderate": 100 * relp.get("MODREL", 0), "relief_pct_high": 100 * relp.get("HIREL", 0),
        "substrate_pct_bedrock": 100 * subp.get("BEDRK", 0), "substrate_pct_boulder": 100 * subp.get("BOULD", 0),
        "substrate_pct_cobble": 100 * subp.get("COB", 0), "substrate_pct_sand": 100 * subp.get("SAND", 0),
        "upc_campus": u.groupby("site").campus.first(),
    }).join(ev).join(yr).reset_index().rename(columns={"site": "site_id"})
    return s.merge(out, on="site_id", how="left")


def lter_relief(s):
    r = pd.read_csv(SRC["lter_relief"]).groupby("SITE")[["relief_sd", "relief_absdiff"]].mean().reset_index()
    r.columns = ["site_id", "lter_relief_sd_m", "lter_relief_absdiff_m"]
    return s.merge(r, on="site_id", how="left")


def bell_env(s):
    ds = xr.open_dataset(SRC["bell_nc"])
    lat = ds["lat"].values; lon = ds["lon"].values
    keep = (lat > 32.3) & (lat < 34.7) & (lon > -121.0) & (lon < -117.0)
    idx = np.where(keep)[0]
    kx = np.cos(np.deg2rad(33.8)) * 111.32
    xy = np.c_[lon[idx] * kx, lat[idx] * 110.57]
    tree = cKDTree(xy)
    clim = {}
    for out, v in dict(wave_hsmax_m="hsmax", nitrate_umol="nitrate", sst_c="temperature", npp_mgc="npp").items():
        a = ds[v].values[:, idx].astype(float)   # read whole, then subset: point selection on the compressed file is slow
        a[a < 0] = np.nan
        clim[out] = np.nanmean(a, axis=0)
        if v == "temperature":
            q = ds["quarter"].values
            clim["sst_q3_c"] = np.nanmean(a[q == 3], axis=0)      # Jul-Sep, the warm quarter
        if v == "hsmax":
            clim["wave_hsmax_q1_m"] = np.nanmean(a[ds["quarter"].values == 1], axis=0)   # Jan-Mar, winter storms
    depth = ds["depth"].values[idx].astype(float)
    rows = []
    for la, lo in zip(s.lat, s.lon):
        if np.isnan(la):
            rows.append({}); continue
        p = [lo * kx, la * 110.57]
        near = tree.query_ball_point(p, RADIUS_KM)
        d0, i0 = tree.query(p)
        if not near:
            near = [i0]
        r = dict(bell_nearest_km=round(float(d0), 3), bell_n_pixels=len(near))
        for k, a in clim.items():
            r[k] = float(np.nanmean(a[near]))
        r["bell_depth_m"] = float(np.nanmean(depth[near])); r["bell_depth_sd_m"] = float(np.nanstd(depth[near])) if len(near) > 4 else np.nan
        rows.append(r)
    return pd.concat([s.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def boundary(s):
    g = gpd.read_file(SRC["mpa_shp"]).to_crs(32611)
    g = g[g.Study_Regi.isin(["SCSR", "CCSR"])]
    pts = gpd.GeoSeries([Point(lo, la) if not np.isnan(la) else None for la, lo in zip(s.lat, s.lon)], crs=4326).to_crs(32611)
    names, inside, dist, own = [], [], [], []
    for pt, mpa in zip(pts, s.MPA):
        if pt is None:
            names.append(None); inside.append(None); dist.append(np.nan); own.append(np.nan); continue
        d = g.geometry.boundary.distance(pt)
        j = d.idxmin(); names.append(g.loc[j, "NAME"]); dist.append(float(d.loc[j]))
        hit = g[g.geometry.contains(pt)]
        inside.append(hit.NAME.iloc[0] if len(hit) else None)
        key = str(mpa).replace(" 2003", "").replace(" 1978", "").replace("Pt", "Point").replace("Rk", "Rock") if mpa is not None else ""
        norm = lambda t: t.lower().replace(" (no-take)", "").replace("'", "")
        m = g[g.NAME.map(norm).eq(norm(key))]
        own.append(float(m.geometry.boundary.distance(pt).min()) if len(m) else np.nan)
    s = s.copy()
    s["nearest_mpa_polygon"] = names; s["inside_mpa_polygon"] = inside
    s["dist_nearest_mpa_boundary_m"] = np.round(dist, 0); s["dist_own_mpa_boundary_m"] = np.round(own, 0)
    return s


def main():
    s = stations()
    s = coordinates(s); s = upc_relief(s); s = lter_relief(s); s = bell_env(s); s = boundary(s)
    num = s.select_dtypes("number").columns
    s[num] = s[num].round(4)
    s = s.sort_values(["MPA", "role", "program", "site_id"]).reset_index(drop=True)
    s.to_csv(OUT / "station_env_covariates.csv", index=False)
    cov = pd.DataFrame({"n": s.notna().sum(), "of": len(s)})
    cov.to_csv(OUT / "station_env_coverage.csv")
    (OUT / "input_hashes.json").write_text(json.dumps({k: dict(path=str(v).replace(str(HOME), "~"), sha256=sha(v) if Path(v).is_file() else None) for k, v in SRC.items()}, indent=1))
    print(len(s), "rows;", s.site_id.nunique(), "stations;", s.MPA.nunique(), "MPAs")
    print(cov.to_string())


if __name__ == "__main__":
    main()
