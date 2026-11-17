"""Distinguish PISCO adult-swath size records from retained count rows."""
from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT.parent / "sbc-donham-kelp-mpa-data/data/processed/source_build/pisco_swath_reconciled.csv"
USES = ROOT / "outputs/integrated_review_20261103/private/supported_measurement_uses.parquet"
OUT = ROOT / "outputs/joint_model_20261109/validation/pisco_count_size_scope.csv"

r = pd.read_csv(SOURCE, usecols=["source_row", "source_id", "classcode", "size", "count"],
                encoding="latin1", low_memory=False)
u = pd.read_parquet(USES)
u = u[u.Source.eq("PISCO") & u.Resp.eq("Den") &
      u.Taxa.isin(("S. purpuratus", "M. franciscanus"))].drop_duplicates(["Taxa", "unit_id"])
assert u.source_id.eq("pisco_swath_reconciled").all()
codes = {"S. purpuratus": "STRPURAD", "M. franciscanus": "MESFRAAD"}
rows = []
for taxon, code in codes.items():
    ids = {int(part) for s in u[u.Taxa.eq(taxon)].source_rows.dropna().astype(str)
           for part in s.split(";")}
    retained = r[r.source_row.isin(ids)]
    assert len(retained) == len(ids) and retained.classcode.eq(code).all()
    assert retained.source_id.eq("pisco_swath").all()
    for scope, z in (("all adult source rows", r[r.classcode.eq(code)]),
                     ("retained count source rows", retained)):
        rows.append(dict(taxon=taxon, scope=scope, source_rows=len(z),
                         rows_with_size=int(z["size"].notna().sum()),
                         minimum_recorded_size_cm=float(z["size"].min()) if z["size"].notna().any() else None,
                         rows_with_size_below_2_5cm=int(z["size"].lt(2.5).sum())))
pd.DataFrame(rows).to_csv(OUT, index=False)
print(OUT)
