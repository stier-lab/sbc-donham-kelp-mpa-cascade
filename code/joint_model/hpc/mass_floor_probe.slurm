#!/bin/bash
# Explicit isolated-snapshot runner for the short PISCO urchin mass-floor probe.
# The generic array runner selected the default model path in two failed submissions.
#SBATCH --partition=grit_nodes
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=03:00:00
#SBATCH --output=/home/hpc-scratch/astier/mpa-joint/logs/%x-%A_%a.log
set -euo pipefail
BASE=/home/hpc-scratch/astier/mpa-joint-mass-floor
DATA=/home/hpc-scratch/astier/mpa-joint/data/supported_measurement_uses.parquet
export MPA_JOINT_MASS_GROUPS=/home/hpc-scratch/astier/mpa-joint/data/mass_groups.parquet
JOBLIST="$BASE/jobs/mass_floor_probe.tsv"
OUT="$BASE/out_probe"
source /home/hpc-scratch/astier/mpa-joint/venv/bin/activate
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export MPA_JOINT_FALLBACK=/home/astier/mpa-joint-out
line=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$JOBLIST")
IFS=$'\t' read -r name args <<< "$line"
test -n "$name"
read -r -a tokens <<< "$args"
mkdir -p "$OUT"
echo "RUN $(hostname) $(date -Is) :: $BASE/code/joint_model/run_multi.py :: $name"
python3 "$BASE/code/joint_model/run_multi.py" "${tokens[@]}" --name "${name%.json}" --uses "$DATA" --out "$OUT"
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["mass_obs"] == "gamma_floor" and d["chains"] == 1' "$OUT/$name"
