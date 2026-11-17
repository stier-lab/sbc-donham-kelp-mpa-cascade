"""Regression gate for the shared Arroyo Quemado reference membership."""
import numpy as np
import pandas as pd

from data import build
from level_bridge import TAXA, USES, design, levels


source = pd.read_parquet(USES)
for tag, taxon in TAXA.items():
    d = build(USES, taxon)
    b = design(source, taxon)
    assert np.array_equal(b["units"].unit_id.astype(str).to_numpy(), d["unit_id"])
    assert np.allclose(b["units"].area, d["unit_area"])
    assert len(d["unit_id"]) == len(set(d["unit_id"])), "physical unit repeated in likelihood"
    for station in ("PISCO|ARROYO_QUEMADO_E", "PISCO|ARROYO_QUEMADO_W"):
        i = d["stations"].index(station)
        memberships = {d["mpas"][j]: float(d["st_cluster_weights"][i, j])
                       for j in np.flatnonzero(d["st_cluster_weights"][i])}
        assert memberships == {"Campus Point SMCA": .5, "Naples SMCA": .5}, (tag, memberships)
    observed = np.round(b["units"].density.to_numpy() * b["units"].area.to_numpy())
    histories, _ = levels(b, observed)
    assert ("Naples SMCA", "PISCO") in {(mpa, src) for mpa, src, _ in histories}
    assert {"Campus Point SMCA", "Naples SMCA"} <= set(d["mpas"])
print("PASS shared physical references and both comparison memberships for all five taxa")
