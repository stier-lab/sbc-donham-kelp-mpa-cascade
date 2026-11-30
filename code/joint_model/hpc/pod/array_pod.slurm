#!/bin/bash
# Pod copy of hpc/array.slurm (30 Nov). Differences: no GRIT partition or node exclusion, base/venv/fallback under
# $MPA_JOINT_BASE. Everything else (task lists, validity test, PACK) is identical.
# Generic task-list array for the joint model. One line of $JOBLIST per fit:
#   <result file name><TAB><run.py arguments>
# Submit from /home/hpc-scratch/astier/mpa-joint, for example:
#   sbatch --exclude=hpc-13.grit.ucsb.edu --job-name=g9 --cpus-per-task=4 --mem=12G --array=0-55%40 \
#       --export=ALL,JOBLIST=$PWD/jobs/g9.tsv,OUT=$PWD/out/g9 code/joint_model/hpc/array.slurm
# PACK=n runs n consecutive lines per array task side by side (array task i takes lines i*n .. i*n+n-1); ask for
# n * (cores per fit) with --cpus-per-task. GRIT caps RUNNING JOBS per user (150, and the ssh gateway counts as one),
# so pack single-core fits instead of running one job each, and keep the total of all array throttles under about 130.
# A fit whose result exists and validates is skipped; the task exits non-zero if any of its results is missing or invalid.
# SCRIPT=run_multi.py (in --export) runs the multi-taxon model instead of run.py.
# hpc-13 has an older CPU on which NumPy 2.x wheels refuse to load: always exclude it.
# (Pod: default partition; add -p short for <1 h tests)
#SBATCH --cpus-per-task=1
#SBATCH --mem=6G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x-%A_%a.log
set -uo pipefail
B=${MPA_JOINT_BASE:?set MPA_JOINT_BASE to the Pod scratch folder}
DATA_FILE=${MPA_JOINT_USES:-$B/data/supported_measurement_uses.parquet}
source "${MPA_JOINT_VENV:-$B/venv}/bin/activate"
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PACK=${PACK:-1}
mkdir -p "$OUT"
# Fallback for result JSON when scratch refuses writes (scratch was 100% full on 2026-11-10). Adrian approved up to
# 30 MB of JSON under his home directory; run.py enforces the cap. Results found there count as done.
export MPA_JOINT_FALLBACK=${MPA_JOINT_FALLBACK:-$B/fallback}
valid() { [ -s "$1" ] && python3 -c "import json,os,sys; r=json.load(open(sys.argv[1])); has=('E10' in r or 'worst_rhat' in r or r.get('ok')); strict=os.getenv('STRICT_RESULT','0')=='1'; converged=(r.get('worst_rhat',float('inf'))<=1.05 and r.get('divergences',float('inf'))<=0.01*r.get('chains',0)*r.get('samples',0)); sys.exit(0 if has and (not strict or converged) else 1)" "$1" 2>/dev/null; }
one() {
  local LINE NAME ARGS
  LINE=$(sed -n "$(($1 + 1))p" "$JOBLIST")
  NAME=$(printf '%s' "$LINE" | cut -f1); ARGS=$(printf '%s' "$LINE" | cut -f2-)
  [ -n "$NAME" ] || return 0
  if valid "$OUT/$NAME" || valid "$MPA_JOINT_FALLBACK/$NAME"; then echo "SKIP $NAME (valid result exists)"; return 0; fi
  echo "RUN $(hostname) $(date -Is) :: $NAME :: $ARGS"
  ( cd "$B/code" && eval "python3 joint_model/${SCRIPT:-run.py} $ARGS --name ${NAME%.json} --uses $DATA_FILE --out $OUT" )
  if valid "$OUT/$NAME" || valid "$MPA_JOINT_FALLBACK/$NAME"; then echo "DONE $NAME $(date -Is)"; return 0; fi
  echo "FAILED $NAME: result missing or invalid"; return 1
}
FAIL=0; PIDS=()
for k in $(seq 0 $((PACK - 1))); do one $((SLURM_ARRAY_TASK_ID * PACK + k)) & PIDS+=($!); done
for p in "${PIDS[@]}"; do wait "$p" || FAIL=1; done
exit $FAIL
