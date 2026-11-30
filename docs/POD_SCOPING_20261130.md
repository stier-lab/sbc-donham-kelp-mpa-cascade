# CSC Pod as a second cluster for the joint-model checks — scoping, 30 Nov 2026

Adrian, 09:32 on 30 Nov: the restricted KFM survey data file may go to Pod as well as GRIT scratch. This replaces the earlier GRIT-only rule. Nothing has been moved yet.

## What Pod is (from CSC's public pages; not verified on the machine)
- It is a free cluster that anyone on campus can use. Publications must acknowledge it.
- Account: CSC's user account form (csc.cnsi.ucsb.edu/forms/user-account; it blocks automated reading, so the fields are unknown). Contact: csc@grit.ucsb.edu.
- Size: about 64 regular nodes, each with 40 cores and 192 GB RAM, plus 4 large-memory nodes and GPU nodes. The size comes from a 2023 third-party guide. CSC says the cluster is "usually pretty busy".
- Scheduler: Slurm. The default partition is standard compute; `-p short` gives 1-hour test jobs; there are also `gpu` and `largemem` partitions.
- Per-user core limits, the walltime maximum and scratch quotas are not published. Ask CSC or read them from `sacctmgr`/`scontrol show partition` once logged in.
- Login: pod-login1.cnsi.ucsb.edu, from campus or over the VPN (same as GRIT). On 30 Nov the Mac's keys were refused (publickey/password), so there is either no account yet or key login is not set up.

## Fit for our work
- Our fits are independent 2–4-core CPU jobs with Slurm arrays, so they need no MPI, no GPU and no shared state.
- The inputs are small: data about 2.2 MB, code about 0.8 MB.
- Environment: Python 3.12 venv; jax/jaxlib 0.12.0.1, numpyro 0.22.0, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, pyarrow 26.0.1.
  - Unknown: Pod's Python version and CPU generation. NumPy 2 wheels refused GRIT's old hpc-13 node; Pod (2018, likely Xeon Skylake) should be fine, but this needs checking.
- **Best candidates to move:** simulations, which are many independent runs and the longest tail:
  - F5 mass simulations still queued (about 150, 2 cores each).
  - The proposed urchin M3/M4 simulations on the cleared count models (about 240).
- **Keep on GRIT:** runs that read other runs' outputs (null refits read null-source .npz files), so file paths stay in one place.

## Ready in the repo (untested until there is an account)
- `code/joint_model/hpc/pod/setup_env_pod.slurm`: builds the venv with the GRIT versions pinned and prints the CPU model.
- `code/joint_model/hpc/pod/array_pod.slurm`: GRIT's array.slurm with the GRIT partition, node exclusion and paths removed. Base, venv and fallback sit under $MPA_JOINT_BASE. Task lists and the result-validity test are unchanged, so results are directly comparable.
- Not yet written: staging script (sftp of code, data and job lists) and a pull script. These need Pod's scratch path.

## Steps once there is an account
1. Read the partition limits, per-user limits and scratch path.
2. Stage the code, data and a small job list.
3. Run setup_env_pod.slurm.
4. Run the fast unit tests (test_hurdle.py, test_multi.py) and one short smoke fit under `-p short`.
5. Before moving any gate's runs, check one fit against GRIT: same arguments and seed, so the effect summaries should agree within Monte Carlo error.
6. Then submit simulation arrays at a throttle that respects Pod's per-user limit. Pull results into the same validation folders. The report reads them as it reads GRIT's.

## Rules carried over
- No CDFW data on Pod.
- The KFM file stays in scratch: never in a repository, never printed as raw records.
- No sends without Adrian's request. The account request is Adrian's to submit; a draft is below.

## Draft account request (for Adrian to submit)
Name: Adrian Stier (Associate Professor, EEMB). Faculty sponsor: self.
Purpose: Bayesian state-space models (NumPyro/JAX, CPU only) of kelp-forest monitoring data inside and outside California MPAs. Many independent 2–4-core Slurm array jobs (simulation-based calibration and placebo refits), each a few hours to a day. No GPU, no MPI. Small inputs (<5 MB) and outputs (<1 GB).
Data: includes National Park Service Kelp Forest Monitoring survey data held under a data-use arrangement. It would be kept in scratch only and not shared.
Questions for CSC: per-user core or job limits on Pod, maximum walltime, scratch location and quota, available Python versions.
