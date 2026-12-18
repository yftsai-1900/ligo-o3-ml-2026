#!/usr/bin/env bash
# Reproduce everything in report_v3 from the raw data:
#   1. 5 methods x 3 seeds              -> fp/results/results_seed{0,1,2}.json, recon_err_seed*.npz, log_seed*.txt
#   2. report tables / figures           -> fp/results/tables.md, fp/figures/*.png
#   3. patch-size sweep (appendix)       -> fp/patch_sweep/out/
#   4. slide figures                     -> figs/*.png
#   5. slides                            -> slides.pdf, slides.html   (needs marp-cli; skipped if missing)
#
# Usage:  ./run_all.sh                 (all steps)
#         STEPS="4 5" ./run_all.sh     (only re-draw figures and slides from the committed results)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python}
export DATA=${DATA:-$PWD/Dataset}
STEPS=${STEPS:-"1 2 3 4 5"}
has() { [[ " $STEPS " == *" $1 "* ]]; }

for f in background.npz bbh_for_challenge.npy sglf_for_challenge.npy; do
  [[ -f "$DATA/$f" ]] || { echo "missing $DATA/$f -- see README (Data)"; exit 1; }
done

if has 1; then
  for s in 0 1 2; do
    $PY fp/src/run_experiment.py --data-dir "$DATA" --seed $s   # writes fp/results/log_seed$s.txt itself
  done
fi
has 2 && $PY fp/src/make_figures.py --data-dir "$DATA"
if has 3; then
  (cd fp && $PY patch_sweep/sweep.py --data-dir "$DATA" --grid 20:32,50:32,50:16,50:8 --seeds 0,1,2,3 \
     2>&1 | tee patch_sweep/sweep.log)
fi
has 4 && $PY make_slide_figures.py
if has 5; then
  if command -v marp >/dev/null; then
    marp slides.md --pdf  --allow-local-files -o slides.pdf
    marp slides.md --html --allow-local-files -o slides.html
  else
    echo "marp not found: npm install -g @marp-team/marp-cli   (skipping slides)"
  fi
fi
