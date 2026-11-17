"""Compare kelp count prediction on fixed source rosters without comparing latent E10 across likelihoods."""
import json
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[2]
val = root / "outputs/joint_model_20261109/validation"
source = pd.read_csv(val / "single_taxon_count_source.csv")
source = source[source.taxon.eq("M. pyrifera")].set_index("source")
metric_col = {"zero_share": "zero_share", "q99_count": "q99_count", "mixed_visit_share": "share_mixed"}
omit = ["LTER|ABUR", "LTER|GOLB", "LTER|IVEE", "LTER|MOHK", "LTER|AQUE", "LTER|NAPL"]
rows = []
detail = []


def add(path, family, curve, programs, units, stations):
    if not path.exists():
        return
    d = json.loads(path.read_text())
    assert d["taxa"] == {"kelp": "M. pyrifera"} and d["n_units"] == {"kelp": units}, path
    assert d["stations"] == {"kelp": stations} and d["count_obs"] == family, path
    assert d["curve"] == curve and d["chains"] == 4 and not d["pretrend"] and not d["paths"], path
    assert d["omit_station"] == (omit if stations == 101 else []), path
    stats = d["count_ppc"]["kelp"]
    assert len(stats) == 3 * len(programs), path
    assert set(label.split("|", 1)[1] for label in stats) == set(programs), path
    missed = []
    for label, v in stats.items():
        metric, program = label.split("|", 1)
        target = float(source.loc[program, metric_col[metric]])
        assert abs(v["observed"] - target) <= .000051, (path, label, target, v["observed"])
        below = max(v["rep_q05"] - v["observed"], 0)
        above = max(v["observed"] - v["rep_q95"], 0)
        if below or above:
            missed.append(label)
        detail.append(dict(roster="plants only" if stations == 101 else "all programs",
                           family=family, curve=curve, statistic=label, observed=v["observed"],
                           rep_q05=v["rep_q05"], rep_q95=v["rep_q95"], below_by=below, above_by=above))
    depth = d.get("per_chain", {}).get("fraction_at_tree_depth_ceiling", [])
    rows.append(dict(roster="plants only" if stations == 101 else "all programs", family=family,
                     curve=curve, units=units, rhat=d["worst_rhat"], divergences=d["divergences"],
                     max_depth_fraction=max(depth) if depth else float("nan"),
                     missed=len(missed), out_of=len(stats), missed_labels=", ".join(missed)))


for curve, short in (("rw", "rw"), ("piecewise", "pw")):
    add(val / "single_species_count_full" / f"sscount_kelp_{short}.json", "nb", curve,
        ("KFM", "LTER", "PISCO"), 13940, 107)
    for family, label in (("hurdle", "hurdle"), ("hurdle_varyphi", "varyphi")):
        add(val / "single_species_kelp_count_alt_full" / f"sskelp_{label}_{short}.json",
            family, curve, ("KFM", "LTER", "PISCO"), 13940, 107)
    add(val / "single_species_kelp_units_ppc_full" / f"sskelp_nolter_ppc_{short}.json",
        "nb", curve, ("KFM", "PISCO"), 11660, 101)

df = pd.DataFrame(rows, columns=["roster", "family", "curve", "units", "rhat", "divergences",
                                 "max_depth_fraction", "missed", "out_of", "missed_labels"])
dd = pd.DataFrame(detail, columns=["roster", "family", "curve", "statistic", "observed", "rep_q05",
                                   "rep_q95", "below_by", "above_by"])
df.to_csv(val / "single_species_kelp_count_candidates.csv", index=False)
dd.to_csv(val / "single_species_kelp_count_candidates_detail.csv", index=False)
lines = ["# Kelp count prediction across source and observation-model checks", "",
         f"{len(df)} of 8 four-chain fits retrieved and checked against retained source summaries. "
         "Every fit uses the same researcher exclusions. The plants-only rows also remove six LTER stipe stations.", "",
         "| Roster | Count family | Curve | R-hat | Divergences | Depth ceiling | Missed observed statistics |",
         "|---|---|---|---:|---:|---:|---|"]
for x in rows:
    lines.append(f"| {x['roster']} | {x['family']} | {x['curve']} | {x['rhat']:.3f} | "
                 f"{x['divergences']} | {x['max_depth_fraction']:.3f} | "
                 f"{x['missed']}/{x['out_of']}: {x['missed_labels'].replace('|', ' / ') or 'none'} |")
lines.extend(["", "The detailed CSV gives each observed value, its replicated 90% range and the amount outside it. "
              "Prediction on fitted surveys alone does not establish a valid protection effect. "
              "The hurdle families' latent E10 is on a different scale from the negative-binomial expected-count effect; "
              "no cross-family effect comparison is made here. Plants-only fits change station and year support.", ""])
(root / "outputs/joint_model_20261109/REPORT_single_species_kelp_count_candidates.md").write_text("\n".join(lines))
print(f"Checked {len(df)}/8 kelp count fits and {len(dd)} observed statistics")
