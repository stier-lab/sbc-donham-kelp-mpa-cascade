# Joint hierarchical density model (stage 1)

**Current review status (16 November 2026):** [joint-model readiness workplan](../../docs/JOINT_MODEL_READINESS_20261113.md). It tracks the density, size, canopy, links and Table 2 checks before any decision to change the manuscript. The material below describes the stage-1 and stage-2 implementation and is not a current validation verdict.
The single-species review is being closed out under the [completion plan](../../docs/SINGLE_SPECIES_COMPLETION_PLAN_20261116.md) (adopted 16 November 2026): `report_single_species_robustness.py` then `report_single_species_decision.py` write the design-null report and the decision table from results on disk, and `fig_single_species_decision.R` draws the decision figure. Options added on 16–17 November for the audit-driven checks, all off by default: `pilot_posterior_null_source.py --retained-signal` measures the protection-shaped signal a known-zero source kept and `--keep-protection` writes a known-effect source instead; `run_multi.py --count-obs hurdle_visit` is a sensitivity family with a visit effect on the chance of an empty unit; `--count-ppc` now also returns an extended set of count summaries (`count_ppc_extra`). Evidence record: [single-species readiness review](../../docs/SINGLE_SPECIES_READINESS_20261115.md); five-taxon link validation is deferred. `audit_single_taxon_counts.py` and `check_single_taxon_count_ppc.py` independently check the retained source counts against species-specific posterior predictive summaries. The first lobster, sheephead and diver-kelp count-check jobs are in `jobs/single_species_count_{smoke,full}.tsv`.

Current diagnostic additions are review-only: `diagnose_urchin_counts.py` and `check_count_ppc_source.py` verify count units and posterior checks; `audit_shared_references.py` records the two physical references used by both Campus Point and Naples; `diagnose_canopy_source.py` checks spring absence and positive tails by season and coverage; `level_bridge.py` reproduces the observed Table 2 survey-level arithmetic while retaining both memberships of shared references. The optional `--sim-strict-null` removes every protection response term in a known-zero simulation, and `--level-bridge N` computes model expected inside/outside levels on the retained survey roster during a main fit. Neither option changes the default fit. See [known-zero plan](../../docs/JOINT_MODEL_NULL_CALIBRATION_20261113.md) before interpreting a siting test.

Current review reports: `REPORT_varyphi_trial.md` and `REPORT_count_holdout.md` compare urchin count models; `REPORT_mass_no_lter.md` and `REPORT_mass_floor.md` check size support; `REPORT_null_repair.md` and `REPORT_null_siting.md` track known-zero simulations; `REPORT_canopy.md` and `REPORT_level_bridge.md` cover canopy and Table 2. All are under `outputs/joint_model_20261109/`. A report marked pending must not be read as a completed model comparison. The manuscript still uses the frozen R pipeline.

Design: `docs/JOINT_MODEL_DESIGN.md`. Validation report: `outputs/joint_model_20261109/REPORT.md`. Review-only; not used by the paper.

**Status, 2026-11-10.** The stage-1 model (the default in `model.py`) converges and reproduces, but it fails its placebos:
a regional trend shared by protected and reference stations leaks into the protection estimate (`REPORT.md`, gate 6).
Experimental options that fix or probe this are behind flags (`--drift`, `--regions`, `--inc-scale`, `--zi`); results and
a recommendation are in `outputs/joint_model_20261109/REPORT_structure_experiments.md`. Nothing is adopted: the
structural choices are Adrian's.

- `data.py` builds model inputs from the integrated review's survey-unit table (private, not in git). Options: time placebo
  (`placebo_year`), space placebo (`space_placebo_seed`), leaving out MPAs or stations, and a cap on PISCO counts.
- `model.py` NumPyro model: negative-binomial unit counts; station baseline, region-year effect, station AR(1);
  protection = siting difference + response curve by years since designation + MPA rate deviation + optional MPA level shift
  + shared protected-year shock.
- `run.py simulate` simulates data on the real design at known values (independent NumPy simulator) and refits.
- `run.py fit` fits real data. Sampler settings that met the convergence gate:
  - urchins: `--marg-b --step0 0.01 --accept 0.99 --warmup 3000 --samples 6000` (station baselines integrated out);
  - lobster, sheephead: `--noncentered --level-dev --step0 0.01 --accept 0.99 --warmup 3000 --samples 6000`.
  `--ppc 200` adds posterior predictive checks. `--cpus 4` runs the four chains in parallel.
- `report_x.py` writes the structure-experiment report from `validation/x?/`.
- `report.py` writes the validation report from `outputs/joint_model_20261109/validation/<gate>/*.json`
  (unpack `validation/simulation_replicates.tar.gz` there first).
- `hpc/` runs everything on the UCSB GRIT cluster: `setup_env.slurm` (virtual environment on scratch), `stage.sh` (code and
  the one data file), `make_jobs.py` (task lists), `array.slurm` (task-list array, skip-existing with validation),
  `fetch.sh` (results back over sftp), `pull.sh` (results back over rsync), `put.sh` (single files up, safe on a full
  file system), `g.sh` (ssh with a hard timeout). `hpc/GRIT_NOTES.md` lists what went wrong.
  Batches that need an isolated code copy get their own dated scratch snapshot with its own `code/ jobs/ out/`, so
  `pull.sh` takes `SNAP=<snapshot>` and `<gate>[:<local directory>]`; without `SNAP` it reads the shared `mpa-joint`
  tree, finds nothing and still prints a count. Submit from the snapshot whose code you mean to run, because `sbatch`
  copies `array.slurm` from the submit path and that copy, not an exported base, decides which code the tasks run.
  Task lists are immutable so that an array index always means the same fit; a rerun under different sampler settings
  gets its own list and output directory instead of editing one in place, as in
  `jobs/single_species_null_refit_kelp_depth13.tsv`, which repeats five depth-limited kelp known-zero refits at
  `--depth 13` without touching `jobs/single_species_null_refit_full.tsv` or its results.

## Stage 2: all five taxa in one model (experimental, started 2026-11-11)

- `data_multi.py` builds the single-taxon inputs for lobster, sheephead, purple urchin, red urchin and kelp, plus index
  maps from each target station-year to the same station in a source taxon one year earlier.
- `model_multi.py` keeps each taxon's single-taxon model (recommended structure) and adds six lagged links between
  latent states at the same station: predators -> urchins, urchins -> kelp. Reports direct, link-carried and total
  protection effects at ten years.
- `run_multi.py fit|simulate` fits or simulates-and-refits. Each chain runs as its own process: NumPyro's parallel
  chains in one process leak memory with five taxa (20 GB in 25 minutes).
- `--split` gives each link two coefficients (station-level fluctuation; protection function). Added after the first
  real-data fit showed one coefficient forces the two kinds of evidence to agree and distorts the lobster estimate.
- **Mean mass and biomass (design 4.2):** `data_mass.py` builds mass groups from the source-rebuilt
  `mass_groups.parquet` (same-site size pools and same-record unit means; only animals measured at the station).
  `--mass` adds a mean-mass layer per taxon to the same fit: group mean ~ Gamma(n k, mean M), log M with station,
  region-year, AR(1) and its own response curve. Reported: `E10_mass` and `E10_biomass` = density effect + mass effect.
  `--taxa pur --mass` runs one taxon with density and mass together. The optional `--mass-obs gamma_floor`
  is an experimental PISCO urchin size-floor trial; it is not part of the default fit.
- `test_multi.py` checks that, with links off, each taxon's log density equals `model.py`'s, and checks the link maps.
- `report_m.py` writes `outputs/joint_model_20261109/REPORT_multi_taxon.md` from `validation/{m_sim,m_fit}`.
- On GRIT: `--export=ALL,SCRIPT=run_multi.py,...` with `array.slurm`; 4 cores and 24G per fit; task lists `jobs/m_*.tsv`.

Requires Python with `numpyro`, `jax`, `pandas`, `pyarrow`, `scipy`. Fit time depends strongly on the taxa and model: the two full five-taxon link fits took about 29 hours each on GRIT, while one-taxon checks are shorter.
Set `XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"` to keep each chain on one core.
