#!/bin/bash
#SBATCH --partition=grit_nodes
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=00:30:00
#SBATCH --output=/home/hpc-scratch/astier/mpa-joint-varyphi/logs/parity-%j.log
set -euo pipefail
source /home/hpc-scratch/astier/mpa-joint/venv/bin/activate
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/hpc-scratch/astier/mpa-joint-varyphi/code
python3 -u joint_model/test_multi.py /home/hpc-scratch/astier/mpa-joint/data/supported_measurement_uses.parquet
