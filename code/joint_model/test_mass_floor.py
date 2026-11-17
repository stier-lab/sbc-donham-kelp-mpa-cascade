"""Independent arithmetic and source-support check for the PISCO urchin floor trial."""

from pathlib import Path
import os

import numpy as np
import pandas as pd
from numpyro.distributions import Gamma
from scipy.stats import gamma as scipy_gamma

from data_mass import pisco_size_floor


ROOT = Path(__file__).resolve().parents[2]
GROUPS = Path(os.environ.get("MPA_JOINT_MASS_GROUPS", ROOT / "outputs/joint_model_20261109/private/mass_groups.parquet"))
groups = pd.read_parquet(GROUPS)
for taxon in ("S. purpuratus", "M. franciscanus"):
    sub = groups[groups.Taxa == taxon].copy()
    sub["station"] = sub.Source + "|" + sub.site
    floor = pisco_size_floor(sub, taxon)
    assert np.all(floor[sub.Source != "PISCO"] == 0)
    assert np.all(floor[sub.Source == "PISCO"] > 0)
    assert np.all(sub["mean"].to_numpy() > floor)

for n in (1, 2, 10):
    for floor in (0.0, 5.8):
        mean, shape = 40.0, 0.7
        concentration = n * shape
        excess = mean - floor
        observed = floor + excess * 0.7
        ours = float(Gamma(concentration, concentration / excess).log_prob(observed - floor))
        independent = float(scipy_gamma.logpdf(observed - floor, a=concentration,
                                               scale=excess / concentration))
        assert abs(ours - independent) < 1e-5
        assert abs(floor + concentration / (concentration / excess) - mean) < 1e-10

print("shifted Gamma source support, independent log density and expected mean agree")
