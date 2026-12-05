#!/bin/bash
# Pull every 17 Nov fix batch into validation/fix_20261117/<batch>/ (JSON only) and rebuild the scorecard.
# Run from the repository root on the Mac. See docs/FIXES_PLAN_20261117.md.
set -u
cd "$(dirname "$0")/../../.."
V=outputs/joint_model_20261109/validation/fix_20261117
SSH="ssh -i $HOME/.ssh/grit -o BatchMode=yes -o ConnectTimeout=12"
pull() {   # snapshot batch
  mkdir -p "$V/$2"
  perl -e 'alarm 170; exec @ARGV' rsync -a --include='*.json' --exclude='*' -e "$SSH" \
    "astier@hpc.grit.ucsb.edu:/home/hpc-scratch/astier/$1/out/$2/" "$V/$2/" 2>&1 | grep -v -E "dyld|^srun"
  find "$V/$2" -name '*.json' -size 0 -delete
  echo "$1/$2: $(ls "$V/$2" | wc -l | tr -d ' ') files"
}
for b in fix_hc_ppc fix_hc_holdout fix_hc_permute fix_hc_placebo fix_hc_null_source fix_hc_known_source fix_hc_null_refit fix_hc_known_refit; do pull mpa-fix-20261117 $b; done
for b in fix_hh_main fix_hh_permute fix_hh_placebo fix_hh_null_source fix_hh_null_refit; do pull mpa-fix-hh-20261117 $b; done
for b in fix_ln_real fix_ln_sim; do pull mpa-fix-ln-20261117 $b; done
for b in fix_tp_real fix_tp_sim; do pull mpa-fix-tp-20261117 $b; done
for b in fix_ho_ppc fix_ho_permute fix_ho_placebo fix_ho_null_source fix_ho_null_refit fix_tp2_real fix_tp2_sim; do pull mpa-fix2-20261117 $b; done
for b in fix_tp2_long; do pull mpa-fix2-20261117 $b; done
for b in fix_hv_ppc fix_hv_permute fix_hv_placebo fix_hv_null_source fix_hv_null_refit fix_hv_known_source fix_hv_known_refit; do pull mpa-fix3-20261117 $b; done
pull mpa-fix-hh-20261117 fix_hh_main_backup
for b in fix_oh_ppc fix_oh_permute fix_oh_placebo fix_oh_null_source fix_oh_null_refit; do pull mpa-fix4-20261118 $b; done
for b in fix_tr_real fix_tr_sim; do pull mpa-fix5-20261120 $b; done
for b in fix_hw_ppc fix_hw_holdout fix_hw_permute fix_hw_placebo fix_hw_null_source fix_hw_null_refit fix_sw_real fix_sw_sim; do pull mpa-fix7-20261121 $b; done
for b in fix_sk_real fix_sk_sim fix_sk_smoke fix_kd_real; do pull mpa-fix8-20261123 $b; done   # plan 23 Nov R6-R7
for b in fix_fd_ppc fix_fd_holdout fix_fd_permute fix_fd_placebo fix_fd_null_source fix_fd_null_refit fix_fm_real fix_fm_sim fix_fk_real fix_fc_real fix_fc_sim fix_fc_long fix_f5_smoke; do pull mpa-fix9-20261124 $b; done   # final round 24 Nov
for b in fix_fh_ppc fix_fh_permute fix_fh_placebo fix_fh_null_source fix_fh_null_refit; do pull mpa-fix10-20261125 $b; done   # R14 25 Nov
for b in fix_fb_ppc fix_fb_permute fix_fb_placebo fix_fb_null_source fix_fb_null_refit; do pull mpa-fix10-20261125 $b; done   # R14b 26 Nov
for b in fix_fv_ppc fix_fv_permute fix_fv_placebo fix_fv_null_source fix_fv_null_refit fix_fg_ppc fix_fp_perm fix_fs_real fix_fl_real fix_fz_sim; do pull mpa-fix11-20261126 $b; done   # R15-R20 26 Nov
for b in fix_fw_ppc fix_fw_permute fix_fw_placebo fix_fw_null_source fix_fw_null_refit; do pull mpa-fix11-20261126 $b; done   # R21 26 Nov
for b in fix_fy_ppc fix_fy_permute fix_fy_placebo fix_fy_null_source fix_fy_null_refit; do pull mpa-fix11-20261126 $b; done   # R22 27 Nov
pull mpa-fix11-20261126 fix_fy_ppc_d13   # R22 rw at depth 13
for b in fix_fq_real fix_fr_real; do pull mpa-fix11-20261126 $b; done   # R23 28 Nov
pull mpa-fix9-20261124 fix_r24_kelp; pull mpa-fix9-20261124 fix_r24_can; pull mpa-fix10-20261125 fix_r24_red   # R24 28 Nov
pull mpa-fix11-20261126 fix_r25_pur   # R25 30 Nov
pull mpa-fix11-20261126 fix_r26_pur; pull mpa-fix11-20261126 fix_r27_pur   # R26/R27 2 Dec
pull mpa-fix9-20261124 fix_r28_shp; pull mpa-fix11-20261126 fix_r28_red   # R28 3 Dec
pull mpa-fix11-20261126 fix_fx_real; pull mpa-fix11-20261126 fix_fxp_perm   # R29 4 Dec
pull mpa-fix11-20261126 fix_ls_real; pull mpa-fix11-20261126 fix_ls_sim   # R30 4 Dec
for b in fix_fu_sim fix_lsh_real fix_lsh_sim fix_fh_real; do pull mpa-fix12-20261205 $b; done   # R31-R33 5 Dec
python3 code/joint_model/report_fixes_20261117.py
python3 code/joint_model/report_legal_share.py
python3 code/joint_model/report_legal_share.py shp
