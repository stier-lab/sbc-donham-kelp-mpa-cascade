#!/bin/bash
# Pull result JSON for the named gates with rsync (only new files travel; use when ssh works). Also collects any
# results that went to the home-directory fallback.
#
# Each argument is a gate, optionally with the local directory it lands in:
#     <remote gate>[:<local directory under validation/>]
# The default local directory is the gate name, which is right for the shared mpa-joint tree.
#
# SNAP names the scratch snapshot directory (default mpa-joint). Isolated batches get their own snapshot with their
# own code/ jobs/ out/, so a pull from one of those MUST set SNAP or it silently finds nothing:
#     bash code/joint_model/hpc/pull.sh xA xC xE
#     SNAP=mpa-null-refit-20261116 bash code/joint_model/hpc/pull.sh full:posterior_null_refits
#
# Usage: run from the repository root.
V=outputs/joint_model_20261109/validation
SNAP="${SNAP:-mpa-joint}"
SSH="ssh -i $HOME/.ssh/grit -o BatchMode=yes -o ConnectTimeout=12"
for spec in "$@"; do
  g="${spec%%:*}"; d="${spec#*:}"; [ "$d" = "$spec" ] && d="$g"
  mkdir -p "$V/$d"
  perl -e 'alarm 150; exec @ARGV' rsync -a --include='*.json' --exclude='*' -e "$SSH" astier@hpc.grit.ucsb.edu:/home/hpc-scratch/astier/$SNAP/out/$g/ "$V/$d/" 2>&1 | grep -v -E "dyld|^srun"
  perl -e 'alarm 60; exec @ARGV' rsync -a --include="${g}_*.json" --exclude='*' -e "$SSH" astier@hpc.grit.ucsb.edu:/home/astier/mpa-joint-out/ "$V/$d/" 2>/dev/null
  find "$V/$d" -name '*.json' -size 0 -delete
  echo "$SNAP/$g -> $d: $(ls "$V/$d" | wc -l | tr -d ' ') files"
done
