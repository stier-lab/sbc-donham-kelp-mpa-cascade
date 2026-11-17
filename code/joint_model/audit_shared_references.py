"""Audit physical reference stations assigned to more than one MPA.

The review table legitimately repeats a source unit when that unit is a reference
for two comparisons. The joint likelihood keeps each physical unit once. This
audit records the memberships that are lost when a single home MPA is assigned
for model indexing; it does not change the cohort or the fitted model.
"""
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
USES = ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"
OUT = ROOT / "outputs/joint_model_20261109/validation/shared_reference_memberships.csv"
REPORT = ROOT / "outputs/joint_model_20261109/REPORT_shared_references.md"
TAXA = ["P. interruptus", "S. pulcher", "S. purpuratus", "M. franciscanus", "M. pyrifera"]

u = pd.read_parquet(USES)
u = u[u.Taxa.isin(TAXA) & u.Source.ne("Landsat")].copy()
u = u[u.Resp.eq(u.Taxa.map(lambda t: "Bio" if t == "M. pyrifera" else "Den")) & u.density.notna()]
u["MPA"] = u.series_id.str.split("|").str[0]
u["station"] = u.Source + "|" + u.site

rows = []
for (taxon, station), d in u.groupby(["Taxa", "station"]):
    mpas = sorted(d.MPA.unique())
    if len(mpas) < 2:
        continue
    assert set(d.status) == {"reference"}, (taxon, station, "shared protected station")
    for mpa in mpas:
        s = d[d.MPA.eq(mpa)]
        other = d[~d.MPA.eq(mpa)]
        ids = set(s.unit_id)
        rows.append(dict(taxon=taxon, station=station, MPA=mpa,
                         designation_year=int(s.MPA_Start.iloc[0]),
                         source_units=len(ids), units_shared_with_other_mpas=len(ids & set(other.unit_id)),
                         units_unique_to_this_membership=len(ids - set(other.unit_id)),
                         first_year=int(s.year.min()), last_year=int(s.year.max()),
                         zones=";".join(sorted(s.zone.dropna().unique()))))

out = pd.DataFrame(rows).sort_values(["taxon", "station", "MPA"])
assert not out.empty
assert (out.groupby(["taxon", "station"]).designation_year.nunique() == 1).all()
OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
stations = out.station.unique()
lines = ["# Shared PISCO reference stations in the joint model", "",
         "The source table uses each physical Arroyo Quemado station as a reference for both Campus Point and Naples. "
         "The model counts each physical survey unit once, but stores one home MPA for that station. "
         "Both MPAs have a 2012 designation year and the same proposed model region. With the current default "
         "model, the reference station's home MPA does not enter its protection term, so changing only that label "
         "would not repair or change the current fit. The records still contribute to the regional and station "
         "time series. The second membership is lost from comparison-specific coverage reporting. The optional "
         "MPA-cluster drift now assigns half of each shared station's local trend to each comparison, while keeping "
         "its observations unique. Earlier local-drift sensitivity results used one home MPA and are superseded for "
         "this detail. The old station-label shuffle does not preserve these shared memberships.", "",
         f"Physical shared stations: {len(stations)}. Taxon–station–MPA membership rows: {len(out)}.", "",
         "| Physical station | MPAs | Distinct zone sets |",
         "|---|---|---|"]
for st in stations:
    d = out[out.station.eq(st)]
    m = ", ".join(sorted(d.MPA.unique()))
    zs = "; ".join(f"{r.MPA}: {r.zones}" for r in d[d.taxon.eq(TAXA[0])].itertuples())
    lines.append(f"| {st} | {m} | {zs} |")
lines += ["", "The two comparisons retain different depth-zone subsets in the source table. "
          "A future comparison-level prediction must honor those subsets while treating a repeated physical survey "
          "unit as one observation. The existing label-shuffle check does not preserve this graph and is not a "
          "valid known-zero calibration test. Keep its result as a diagnostic, not a causal randomization p-value.", "",
          f"Detail: `{OUT.relative_to(ROOT)}`. Rebuild: `python3 code/joint_model/audit_shared_references.py`. "
          "No paper input or researcher exclusion was changed.", ""]
REPORT.write_text("\n".join(lines))
print(f"{len(out)} membership rows; {len(stations)} shared physical stations")
