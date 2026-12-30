#!/bin/zsh
# renders the VW Mk1 and Mk2 dials and the needles they share: render_vw.sh <outdir>
cd "${0:h}"; export TUNE=pg; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1
go() { $B -b -P gauge_scene_cars.py -- $c $m $1 "$O" $2 1 $3 2>&1 | grep -E "Error|Traceback" }
for m in day night; do
  for c in $(python3 -c "from vw import VW;print(*VW)"); do go dial 1200; done; echo "dials $m $(date +%T)"
  c=mk2_t7v; go sub 128; c=mk2_clock; go hour 128; go minute 128
  for c in mk2_t7v mk1_t7v mk1b_tm mk1b_tv rab_t; do go needle 128; echo "needle $c $m $(date +%T)"; done
done
