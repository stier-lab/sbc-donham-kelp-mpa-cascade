#!/usr/bin/env python3
"""Seafloor relief around each joint-model station from NOAA NCEI's best-available DEM mosaic (5 Dec 2026).

Review-only. Reads outputs/env_moderators_20261205/station_env_covariates.csv (coordinates), asks the NCEI
DEM_all ImageServer which source DEM covers each station and at what cell size, downloads a 600 m window at
that cell size (cached in tmp/moderators/dem/), and summarizes subtidal cells (2-30 m deep) within 200 m:
mean slope, surface-to-planar area ratio (rugosity), and SD of depth after removing a fitted plane.
Cell size differs among source DEMs, and slope/rugosity depend on it, so cell size is written beside every
value and comparisons should be made within a cell-size class or with cell size as a covariate.
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np, pandas as pd, rasterio
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/env_moderators_20261205"
CACHE = ROOT / "tmp/moderators/dem"; CACHE.mkdir(parents=True, exist_ok=True)
SVC = "https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer"
HALF = 300.0; RADIUS = 200.0; ZMIN, ZMAX = -30.0, -2.0
tf = Transformer.from_crs(4326, 32611, always_xy=True)


def get(url, binary=False, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                b = r.read()
            return b if binary else json.loads(b)
        except Exception as e:
            err = e; time.sleep(2 + 3 * k)
    raise err


def source(lon, lat):
    q = dict(geometry=f"{lon},{lat}", geometryType="esriGeometryPoint", inSR=4326, spatialRel="esriSpatialRelIntersects",
             outFields="Name,CellsizeArcseconds,DateCompleted,DEM_ID", returnGeometry="false", f="json")
    f = get(SVC + "/query?" + urllib.parse.urlencode(q)).get("features", [])
    f = sorted([x["attributes"] for x in f], key=lambda a: a.get("CellsizeArcseconds") or 99)
    return f[0] if f else {}


def window(site, x, y, cell):
    p = CACHE / f"{site}_{cell:.1f}m.tif"
    if not p.exists():
        n = int(round(2 * HALF / cell))
        q = dict(bbox=f"{x-HALF},{y-HALF},{x+HALF},{y+HALF}", bboxSR=32611, imageSR=32611, size=f"{n},{n}", format="tiff",
                 pixelType="F32", interpolation="RSP_BilinearInterpolation", f="image")
        p.write_bytes(get(SVC + "/exportImage?" + urllib.parse.urlencode(q), binary=True))
    return p


def summarize(p, x, y):
    with rasterio.open(p) as r:
        z = r.read(1).astype(float); cs = r.res[0]
        rows, cols = np.indices(z.shape)
        xs, ys = rasterio.transform.xy(r.transform, rows.ravel(), cols.ravel())
    xs = np.asarray(xs).reshape(z.shape); ys = np.asarray(ys).reshape(z.shape)
    z[(z < -1e4) | (z > 1e4)] = np.nan
    gy, gx = np.gradient(z, cs)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    rug = np.sqrt(1 + gx ** 2 + gy ** 2)
    ok = (np.hypot(xs - x, ys - y) <= RADIUS) & (z >= ZMIN) & (z <= ZMAX) & np.isfinite(slope)
    out = dict(dem_n_cells=int(ok.sum()), dem_cell_m=round(cs, 2))
    if ok.sum() >= 25:
        A = np.c_[xs[ok], ys[ok], np.ones(ok.sum())]
        res = z[ok] - A @ np.linalg.lstsq(A, z[ok], rcond=None)[0]
        out.update(dem_depth_mean_m=-z[ok].mean(), dem_slope_mean_deg=slope[ok].mean(), dem_slope_p90_deg=np.percentile(slope[ok], 90),
                   dem_rugosity=rug[ok].mean(), dem_depth_resid_sd_m=res.std(), dem_distinct_values=int(np.unique(np.round(z[ok], 2)).size))
    return out


def main():
    s = pd.read_csv(OUT / "station_env_covariates.csv").drop_duplicates("site_id")
    rows = []
    for i, r in enumerate(s.itertuples()):
        x, y = tf.transform(r.lon, r.lat)
        src = source(r.lon, r.lat)
        cell = max(1.0, round((src.get("CellsizeArcseconds") or 1.0) * 30.87 * np.cos(np.radians(r.lat)), 1)) if src else 10.0
        cell = max(cell, 2.0)
        row = dict(site_id=r.site_id, dem_source=src.get("Name"), dem_cell_arcsec=src.get("CellsizeArcseconds"), dem_completed=src.get("DateCompleted"))
        try:
            row.update(summarize(window(r.site_id, x, y, cell), x, y))
        except Exception as e:
            row["dem_error"] = str(e)[:80]
        rows.append(row)
        if i % 20 == 0:
            print(i, row, flush=True)
    d = pd.DataFrame(rows)
    num = d.select_dtypes("number").columns; d[num] = d[num].round(4)
    d.to_csv(OUT / "station_bathymetry_relief.csv", index=False)
    print(d.dem_source.value_counts(dropna=False).to_string()); print(d.describe().T.to_string())


if __name__ == "__main__":
    main()
