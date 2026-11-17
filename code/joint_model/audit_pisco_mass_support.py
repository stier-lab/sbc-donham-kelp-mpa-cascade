"""Coverage cost of retaining only well-sampled PISCO urchin size groups."""
from pathlib import Path
import pandas as pd

from data_multi import build_multi, TAXA
from data_mass import mass_groups


ROOT = Path(__file__).resolve().parents[2]
USES = ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"
OUT = ROOT / "outputs/joint_model_20261109/validation/pisco_mass_group_coverage.csv"
rows = []
for tag in ("pur", "red"):
    data, _ = build_multi(str(USES), [tag], [], regions="three")
    D = data[tag]
    groups, source = mass_groups(str(USES), TAXA[tag], None, "main", drop=["LTER"])
    groups = groups[groups.station.isin(D["stations"]) &
                    groups.year.between(D["years"][0], D["years"][-1]) &
                    groups.station.str.startswith("PISCO|")].copy()
    assert source == "mass_groups.parquet" and groups.n.gt(0).all()
    key = lambda x: set(zip(x.station, x.year))
    all_years = key(groups)
    large = groups[groups.n >= 10]
    for label, x in (("all", groups), ("n_under_10", groups[groups.n < 10]),
                     ("n_at_least_10", large)):
        rows.append(dict(taxon=TAXA[tag], group_size=label, groups=len(x),
                         measured_animals=int(x.n.sum()), physical_stations=x.station.nunique(),
                         station_years=len(key(x)), station_years_without_large_group=len(all_years - key(large)),
                         retained_density_units=len(D["y"])))
pd.DataFrame(rows).to_csv(OUT, index=False)
print(OUT)
