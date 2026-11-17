# Fixes plan, 17 November 2026 (written before any fit of these fixes)

Adrian, 17 Nov 11:47 and 11:53 PST: every model must pass its gates before paper work; make the proposed fixes and run
them on GRIT, except the five-species links model.

Rules carried over unchanged:
- The gates are the ones already written down: D1–D9 (`docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md`),
  M1–M11 (`outputs/joint_model_20261109/MASS_VALIDATION_PLAN.md`), C1–C8 (`CANOPY_PLAN.md`). No gate, threshold or
  summary is changed, added after seeing results, or dropped.
- Both curve priors (`rw`, `piecewise`) are run and reported for every fix. No specification, prior, station or cohort is
  chosen by the direction or significance of an effect.
- A gate that still fails after two serious attempts is written down as failed, with what was tried, and the model is
  reported as not passing. It is not loosened.
- The paper, its figures and `code/R/` are untouched. Nothing is sent, pushed or published.

## F1. Count model for lobster, sheephead and kelp plants (new family `hurdle_cell`)

Diagnosis from the 16–17 Nov checks: replicated surveys have too few all-empty visit-zones, too many mixed ones and (PISCO)
too few singleton counts. The site-date visit effect (and the visit-level zero effect, `hurdle_visit`) does not fix this,
so counts cluster at the visit x depth-zone level.

Change: the simple hurdle (D5) plus one non-centred effect per visit x zone on the log mean, and one on the logit of an
empty unit, each with a half-normal(1) scale per program. Nothing else in the model changes.

Checks that keep the gates honest:
- Predictive checks (D1, extended summaries) redraw the visit x zone effects from their fitted scales for every
  replicate (mixed replication). Reusing the fitted effects would reproduce the observed clustering by construction.
- Known-zero and known-effect sources (D2, D3, D8) are drawn from `hurdle_cell` fits, also with fresh visit x zone
  effects, so a source cannot carry protection signal through fitted cell effects. Refits use `hurdle_cell`.
- Holdout scoring (D9 support) uses the fitted cell effects because held-out units share a cell with training units;
  it is labelled a conditional score.
- An independent SciPy check of the likelihood, means and zero logit is in `test_hurdle.py`.

Batches, both curves, same seeds, draws and sampler settings as the 16 Nov batches: PPC (100 draws per chain), known-zero
source + 120 refits, known-effect source + refits (lobster), 20 label permutations per taxon and curve, 10
reference-only placebos per taxon and curve, holdout seeds 101–104, kelp KFM+PISCO plants only (D4).

## F2. Urchins (purple, red)
1. Test whether PISCO counts need a latent searched-area (expansion) factor; build that likelihood only if the test
   supports it.
2. Declared now, before fitting: a KFM+LTER-only urchin density response is reported alongside, whatever it shows.
3. The PISCO segment-record request stays a draft; it is not sent.

## F3. Size model rebuilt by source
Individual lengths where they exist (KFM, PISCO) enter as individual observations; LTER group means enter as means of the
same size distribution, not as individuals. Then M3, M7, M8 are rerun unchanged.

## F4. Canopy two-part model
Separate latents for presence and for amount, each with its own protection effect; spring main season as before.
Rerun C1–C8 including the absence checks.

## Not in scope
The five-species links model (excluded by Adrian).
