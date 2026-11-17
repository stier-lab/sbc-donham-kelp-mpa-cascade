"""Inside/outside levels on the retained comparison roster.

The matrix maps each physical survey unit to every comparison in which it is a
reference, while counting the unit only once in a model likelihood. Given one
or more draws of expected counts per physical unit, it returns the same annual
protected/reference level used in the descriptive Table 2 bridge. Posterior
draws can later be passed without changing site or year membership.

Run without arguments to verify observed-count arithmetic against bridge.py.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse


ROOT = Path(__file__).resolve().parents[2]
USES = ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"
BRIDGE = ROOT / "outputs/joint_model_20261109/validation/bridge_steps.csv"
OUT = ROOT / "outputs/joint_model_20261109/validation/level_bridge_observed_check.csv"
TAXA = {"lob": "P. interruptus", "shp": "S. pulcher", "pur": "S. purpuratus",
        "red": "M. franciscanus", "kelp": "M. pyrifera"}


def design(uses, taxon, omit_stations=()):
    """Return physical-unit order, membership matrices and matched annual roles.

    omit_stations uses the same "Source|site" names as data.build, so a bridge can run on a
    station-restricted roster (for example kelp plant counts without the LTER stipe stations).
    """
    resp = "Bio" if taxon == "M. pyrifera" else "Den"
    u = uses[uses.Taxa.eq(taxon) & uses.Resp.eq(resp) & uses.Source.ne("Landsat") & uses.density.notna()].copy()
    u["MPA"] = u.series_id.str.split("|").str[0]
    u["station"] = u.Source + "|" + u.site
    if len(omit_stations):
        assert set(omit_stations) <= set(u.station), "omitted station not in this response's roster"
        u = u[~u.station.isin(list(omit_stations))].copy()
    u["T"] = u.MPA_Start.astype(int)
    assert not u.duplicated(["MPA", "unit_id"]).any()
    assert u.area.gt(0).all()
    units = u.drop_duplicates("unit_id")[["unit_id", "station", "year", "area", "density"]].reset_index(drop=True)
    unit_index = pd.Series(np.arange(len(units)), index=units.unit_id)
    u["unit_i"] = u.unit_id.map(unit_index).astype(int)
    sy_keys = ["MPA", "Source", "station", "status", "year", "T"]
    sy_index, sy_unique = pd.factorize(pd.MultiIndex.from_frame(u[sy_keys]), sort=False)
    sy = sy_unique.to_frame(index=False)
    sy.columns = sy_keys
    sy["sy_i"] = np.arange(len(sy))
    unit_to_sy = sparse.csr_matrix((np.ones(len(u)), (u.unit_i, sy_index)), shape=(len(units), len(sy)))
    area_sy = np.asarray(unit_to_sy.T @ units.area.to_numpy()).ravel()
    assert (area_sy > 0).all()
    yr_keys = ["MPA", "Source", "status", "year", "T"]
    yr_index, yr_unique = pd.factorize(pd.MultiIndex.from_frame(sy[yr_keys]), sort=False)
    yr = yr_unique.to_frame(index=False)
    yr.columns = yr_keys
    yr["yr_i"] = np.arange(len(yr))
    nstations = np.bincount(yr_index, minlength=len(yr))
    sy_to_yr = sparse.csr_matrix((1 / nstations[yr_index], (np.arange(len(sy)), yr_index)), shape=(len(sy), len(yr)))
    assert set(yr.status) <= {"mpa", "reference"}
    pair = yr.pivot_table(index=["MPA", "Source", "year", "T"], columns="status", values="yr_i", aggfunc="first")
    pair = pair.dropna(subset=["mpa", "reference"]).reset_index()
    pair[["mpa", "reference"]] = pair[["mpa", "reference"]].astype(int)
    return dict(units=units, unit_to_sy=unit_to_sy, area_sy=area_sy, sy_to_yr=sy_to_yr,
                station_years=sy, year_roles=yr, pairs=pair)


def levels(d, counts):
    """Counts: draws x physical units. Return history x draws after-level ratios."""
    counts = np.atleast_2d(np.asarray(counts, dtype=float))
    assert counts.shape[1] == len(d["units"]) and np.isfinite(counts).all() and (counts >= 0).all()
    sy_counts = np.asarray(d["unit_to_sy"].T @ counts.T).T
    sy_density = sy_counts / d["area_sy"]
    yr_density = np.asarray(d["sy_to_yr"].T @ sy_density.T).T
    observed_counts = np.round(d["units"].density.to_numpy() * d["units"].area.to_numpy())
    obs_sy = np.asarray(d["unit_to_sy"].T @ observed_counts).ravel() / d["area_sy"]
    positive = obs_sy[obs_sy > 0]
    assert len(positive)
    offset = 0.5 * positive.min()
    p = d["pairs"].copy()
    lr = np.log((yr_density[:, p.mpa.to_numpy()] + offset) /
                (yr_density[:, p.reference.to_numpy()] + offset))
    p["after"] = p.year >= p["T"]
    histories = []
    for (mpa, src), idx in p[p.after].groupby(["MPA", "Source"]).groups.items():
        if len(idx) >= 3:
            histories.append((mpa, src, lr[:, p.index.get_indexer(idx)].mean(1)))
    return histories, offset


def check_observed():
    uses = pd.read_parquet(USES)
    bridge = pd.read_csv(BRIDGE)
    rows = []
    for tag, taxon in TAXA.items():
        d = design(uses, taxon)
        observed = np.round(d["units"].density.to_numpy() * d["units"].area.to_numpy())
        histories, offset = levels(d, observed)
        got = float(np.mean([x[2][0] for x in histories]))
        row = bridge[(bridge.taxon == tag) & bridge.step.eq("3a") & ~bridge.what.str.contains("offset")]
        assert len(row) == 1
        want = float(row.iloc[0]["mean"])
        assert len(histories) == int(row.iloc[0].histories)
        assert abs(got - want) < 1e-10, (tag, got, want)
        rows.append(dict(taxon=tag, histories=len(histories), observed_plain_mean=got,
                         bridge_plain_mean=want, difference=got-want, offset=offset,
                         physical_units=len(d["units"]), membership_rows=int(d["unit_to_sy"].sum())))
    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(out[["taxon", "histories", "difference", "physical_units", "membership_rows"]].to_string(index=False))


if __name__ == "__main__":
    check_observed()
