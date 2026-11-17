"""Check fitted observed count summaries against retained source survey units.

Usage: python3 code/joint_model/check_single_taxon_count_ppc.py RESULT.json [...]
"""
import json
import sys
from pathlib import Path

import pandas as pd

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
src = pd.read_csv("outputs/joint_model_20261109/validation/single_taxon_count_source.csv")
taxa = {"lob": "P. interruptus", "shp": "S. pulcher", "pur": "S. purpuratus",
        "red": "M. franciscanus", "kelp": "M. pyrifera"}
columns = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
n = 0
for name in sys.argv[1:]:
    result = json.loads(Path(name).read_text())
    stats_by_taxon = result.get("count_ppc", {})
    assert stats_by_taxon, (name, "missing count_ppc")
    for tag, stats in stats_by_taxon.items():
        assert tag in taxa, (name, tag)
        for label, values in stats.items():
            metric, program = label.split("|", 1)
            target = src[(src.taxon == taxa[tag]) & (src.source == program)]
            assert len(target) == 1, (name, tag, program)
            actual = float(target[columns[metric]].iloc[0])
            observed = float(values["observed"])
            assert abs(observed - actual) <= 0.000051, (name, label, observed, actual)
            n += 1
print(f"PASS: {n} observed count summaries match retained survey units")
