# One page per MPA: evidence for an effect

5 December 2026. Review only. Built from the integrated review of 3 November (`outputs/integrated_review_20261103/`), not from the paper's frozen pipeline and not from the joint model, which did not save per-MPA effects. No model was fitted here.

- `MPA_one_pagers.pdf`: 22 pages, one per MPA, alphabetical. Each has the annual protected/reference log ratios, a table of every response history with its estimate, 95% interval and evidence grade, and the MPA's setting.
- `mpa_evidence_by_response.csv`: 162 histories, one row each, with both checks.
- `mpa_evidence_summary.csv`: counts per MPA.
- Rebuild: `python3 code/tools/build_mpa_one_pagers.py`. The grading rule is in that file's header.

## Grading rule

Before-after histories (three or more matched years before protection) report the average change after protection against a flat baseline. Post-only histories report the trend per year after protection, which cannot show a change at protection or separate protection from habitat.

A history is **clear** when two checks both exclude zero with the same sign: the review model's 95% interval (main fit and three fixed serial-correlation settings) and a simple Newey-West check on the annual values. **Suggestive** means one of the two. The simple check was added after the first build because the review model puts process variance at zero in 60% of its main groups, which makes those intervals too narrow.

## What it shows

- 14 of 162 histories are clear; 13 of those are in the expected direction. 57 are suggestive, 91 show no clear change.
- Only 3 clear results rest on before-and-after data: lobster density and sheephead density at Scorpion (KFM), and kelp at Naples (LTER). The other 11 are post-protection trends.
- 10 of 22 MPAs have at least one clear result. 12 have none.
- Five MPAs have one history only (satellite kelp), so their page can say little.

## Limits

- Each history is one program at one MPA; programs at the same MPA often disagree, and the page shows them separately.
- Reference-site cautions are printed on the Harris Point and Santa Barbara Island pages.
- 71% of histories carry the double dagger (model process variance at zero). Those model intervals should not be quoted; use the simple-check columns in the CSV.
- These are per-MPA readings of a review build. They are not the pooled joint-model results and should not be mixed with them in one table.
