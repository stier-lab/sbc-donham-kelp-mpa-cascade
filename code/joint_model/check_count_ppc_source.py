"""Verify fitted count-PPC observed statistics against the retained source-unit audit.

Usage: python3 code/joint_model/check_count_ppc_source.py RESULT.json [RESULT.json ...]
"""
import json
import sys
from pathlib import Path

import pandas as pd

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
src = pd.read_csv("outputs/joint_model_20261109/validation/urchin_count_source_diagnostic.csv")
taxa = {"pur": "S. purpuratus", "red": "M. franciscanus"}
columns = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
n = 0
for name in sys.argv[1:]:
    result = json.loads(Path(name).read_text())
    for g, stats in result.get("count_ppc", {}).items():
        for label, values in stats.items():
            metric, program = label.split("|", 1)
            target = src[(src.taxon == taxa[g]) & (src.source == program)]
            assert len(target) == 1, (g, program)
            actual = float(target[columns[metric]].iloc[0])
            observed = float(values["observed"])
            # Result JSON rounds the statistic to four decimal places.
            assert abs(observed - actual) <= 0.000051, (name, label, observed, actual)
            n += 1
print(f"PASS: {n} observed PPC statistics match the source-unit audit")
