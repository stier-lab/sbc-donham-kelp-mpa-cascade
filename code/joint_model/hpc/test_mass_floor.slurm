#!/bin/bash
# Independent arithmetic/source-support check for the isolated PISCO size-floor trial.
#SBATCH --partition=grit_nodes
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:10:00
#SBATCH --output=/home/hpc-scratch/astier/mpa-joint/logs/mass-floor-test-%j.log
set -euo pipefail
source /home/hpc-scratch/astier/mpa-joint/venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export MPA_JOINT_MASS_GROUPS=/home/hpc-scratch/astier/mpa-joint/data/mass_groups.parquet
python3 /home/hpc-scratch/astier/mpa-joint-mass-floor/code/joint_model/test_mass_floor.py
