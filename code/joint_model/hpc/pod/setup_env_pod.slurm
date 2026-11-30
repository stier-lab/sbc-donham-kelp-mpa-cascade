#!/bin/bash
# One-time Python environment on CSC Pod, matching the GRIT venv versions (requirements.lock pinned below).
# Submit from the Pod scratch base: sbatch code/joint_model/hpc/pod/setup_env_pod.slurm
#SBATCH --job-name=mpa-setup
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.log
set -uo pipefail
B=${MPA_JOINT_BASE:?set MPA_JOINT_BASE to the Pod scratch folder}
export PIP_CACHE_DIR=$B/pip-cache XDG_CACHE_HOME=$B/cache TMPDIR=$B/tmp
mkdir -p "$PIP_CACHE_DIR" "$XDG_CACHE_HOME" "$TMPDIR"
hostname; lscpu | grep 'Model name'; python3 --version || module load python 2>/dev/null
[ -x $B/venv/bin/python ] || python3 -m venv $B/venv || { echo "FATAL: venv creation failed (need Python >= 3.11; try module avail python or a conda install)"; exit 1; }
$B/venv/bin/python -m pip install --upgrade pip >/dev/null
$B/venv/bin/python -m pip install jax==0.12.0.1 jaxlib==0.12.0.1 numpyro==0.22.0 numpy==2.5.4 scipy==1.18.1 pandas==3.1.1 pyarrow==26.0.1 \
  || { echo "FATAL: pip install failed"; exit 1; }
$B/venv/bin/python - <<'PY' || { echo "FATAL: import check failed"; exit 1; }
import numpyro, jax, numpy, jax.numpy as jnp
print("VERSIONS numpyro", numpyro.__version__, "jax", jax.__version__, "numpy", numpy.__version__, "JAX_OK", float(jnp.arange(4.0).sum()))
PY
$B/venv/bin/python -m pip freeze > $B/requirements.lock
echo SETUP_DONE
