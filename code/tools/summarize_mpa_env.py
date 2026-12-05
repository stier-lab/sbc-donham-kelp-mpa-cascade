#!/usr/bin/env python3
"""Merge the station covariate layers and summarize by MPA and role (5 Dec 2026). Review-only.

Reads the three station tables in outputs/env_moderators_20261205/ plus the tracked per-MPA tables, and writes
  station_env_all.csv        one row per station x MPA assignment, all layers
  mpa_env_summary.csv        per MPA: protected mean, reference mean and protected-minus-reference for each covariate,
                             plus MPA-level design and exposure values
  covariate_correlations.csv Spearman correlations among MPA-level candidates (collinearity check)
No response data or effect sizes are read here, on purpose: the moderator plan is to be declared before any
covariate is set beside a result.
"""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/env_moderators_20261205"
VARS = ["relief_index", "relief_pct_high", "substrate_pct_bedrock", "substrate_pct_sand", "hard_share_200m", "hard_share_500m",
        "dem_slope_mean_deg", "dem_depth_resid_sd_m", "bell_depth_m", "wave_hsmax_m", "wave_hsmax_q1_m", "sst_c", "sst_q3_c",
        "nitrate_umol", "npp_mgc", "dist_own_mpa_boundary_m"]


def main():
    s = pd.read_csv(OUT / "station_env_covariates.csv")
    for f in ("station_bathymetry_relief.csv", "station_substrate_cdfw.csv"):
        if (OUT / f).exists():
            s = s.merge(pd.read_csv(OUT / f), on="site_id", how="left")
    s.to_csv(OUT / "station_env_all.csv", index=False)
    have = [v for v in VARS if v in s]
    g = s.groupby(["MPA", "role"])[have].mean().unstack("role")
    n = s.groupby(["MPA", "role"]).site_id.nunique().unstack("role").add_prefix("n_stations_")
    rows = {}
    for v in have:
        rows[v + "_mpa"] = g[(v, "mpa")]; rows[v + "_ref"] = g[(v, "reference")]
        rows[v + "_diff"] = g[(v, "mpa")] - g[(v, "reference")]
        rows[v + "_all"] = s.groupby("MPA")[v].mean()
    m = n.join(pd.DataFrame(rows))
    meta = pd.read_csv(ROOT / "data/harmonized/harmonized_site_metadata.csv").rename(columns={"CA_MPA_Name_Short": "MPA"})
    env = pd.read_csv(ROOT / "data/per_mpa_kelp_env.csv")[["MPA", "gravity", "island"]]
    feat = pd.read_csv(ROOT / "data/MPAfeatures_subset.csv")[["NAME", "Hectares", "Type"]].rename(columns={"NAME": "MPA"})
    mhw = pd.read_csv(ROOT / "data/per_mpa_mhw_exposure.csv").rename(columns={"CA_MPA_Name_Short": "MPA"})
    mh = mhw[mhw.year.between(2014, 2016)].groupby("MPA").mhw_icum_mpa.sum(min_count=3).rename("mhw_cum_intensity_2014_2016")   # missing stays missing (Point Dume)
    norm = lambda t: str(t).replace(" 2003", "").replace(" 1978", "").replace("Pt", "Point").replace("Rk", "Rock").replace(" (No-Take)", "").replace("'", "")
    feat["key"] = feat.MPA.map(norm); feat = feat.drop_duplicates("key").set_index("key")[["Hectares", "Type"]]
    m = m.join(meta.drop_duplicates("MPA").set_index("MPA")[["Lat", "Lon", "MPA_Start", "type", "ChannelIsland"]])
    m = m.join(env.set_index("MPA")).join(mh)
    m["Hectares"] = [feat.Hectares.get(norm(k), np.nan) for k in m.index]
    m["mpa_age_2023"] = 2023 - m.MPA_Start
    m = m.round(4)
    m.to_csv(OUT / "mpa_env_summary.csv")
    cand = [c for c in ["relief_index_all", "hard_share_200m_all", "dem_slope_mean_deg_all", "wave_hsmax_m_all", "sst_c_all", "nitrate_umol_all",
                        "npp_mgc_all", "dist_own_mpa_boundary_m_mpa", "gravity", "Hectares", "mpa_age_2023", "mhw_cum_intensity_2014_2016", "Lat", "Lon"] if c in m]
    c = m[cand].corr(method="spearman").round(2)
    c.to_csv(OUT / "covariate_correlations.csv")
    pd.set_option("display.width", 250)
    print(m[[x for x in ["n_stations_mpa", "n_stations_reference", "relief_index_mpa", "relief_index_ref", "hard_share_200m_mpa", "hard_share_200m_ref",
                         "wave_hsmax_m_all", "sst_c_all", "nitrate_umol_all", "dist_own_mpa_boundary_m_mpa", "Hectares", "mpa_age_2023"] if x in m]].to_string())
    print(c.to_string())


if __name__ == "__main__":
    main()
