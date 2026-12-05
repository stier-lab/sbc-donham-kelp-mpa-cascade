#!/usr/bin/env python3
"""Hard-bottom share around each joint-model station from CDFW's Predicted Nearshore Benthic Substrates (5 Dec 2026).

Review-only. Source: CDFW BIOS ds3091 (R7), public: a statewide 10-m raster (1 = Hard, 2 = Soft, 0 = unmapped)
built from the California Seafloor Mapping Program's rugosity analysis of 2-m to 10-m bathymetry.
Download https://filelib.wildlife.ca.gov/Public/BDB/GIS/BIOS/Public_Datasets/3000_3099/ds3091.zip and unzip
under tmp/moderators/ds3091/ (or set CDFW_DS3091_TIF). For each station, cells within 200 m and 500 m:
hard_share = Hard / (Hard + Soft); mapped_share = (Hard + Soft) / all cells in the circle (land and the
unmapped shallow zone both lower it). CDFW notes the raster is for display and should not be used for exact
areas, and that shallow gaps were interpolated; shares are used here as an index, with mapped_share as support.
The raster has no depth field, so circles are not limited to diving depths.
"""
import os
from pathlib import Path
import numpy as np, pandas as pd, rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/env_moderators_20261205"
TIF = Path(os.environ.get("CDFW_DS3091_TIF", ROOT / "tmp/moderators/ds3091/v1_final/tiff/ds3091.tif"))
RADII = (200, 500)


def main():
    s = pd.read_csv(OUT / "station_env_covariates.csv").drop_duplicates("site_id")
    tf = Transformer.from_crs(4326, 3310, always_xy=True)
    rows = []
    with rasterio.open(TIF) as r:
        for site, lon, lat in zip(s.site_id, s.lon, s.lat):
            x, y = tf.transform(lon, lat)
            R = max(RADII)
            w = from_bounds(x - R, y - R, x + R, y + R, r.transform).round_offsets().round_lengths()
            a = r.read(1, window=w, boundless=True, fill_value=0)
            t = r.window_transform(w)
            rr, cc = np.indices(a.shape)
            cx = t.c + (cc + 0.5) * t.a; cy = t.f + (rr + 0.5) * t.e
            d = np.hypot(cx - x, cy - y)
            row = dict(site_id=site)
            for rad in RADII:
                m = d <= rad
                hard = int((a[m] == 1).sum()); soft = int((a[m] == 2).sum())
                row[f"hard_share_{rad}m"] = hard / (hard + soft) if hard + soft else np.nan
                row[f"mapped_share_{rad}m"] = (hard + soft) / int(m.sum())
                row[f"hard_area_ha_{rad}m"] = hard * 100 / 1e4
            rows.append(row)
    d = pd.DataFrame(rows).round(4)
    d.to_csv(OUT / "station_substrate_cdfw.csv", index=False)
    print(d.describe().T.to_string())
    print("stations with no mapped cells within 200 m:", int(d.hard_share_200m.isna().sum()))


if __name__ == "__main__":
    main()
