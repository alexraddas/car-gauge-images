#!/bin/zsh
# renders every dial of one make in sets/, with needles, clock hands and counter digits: render_set.sh <make> <outdir>
cd "${0:h}"; export SETS=$1 TUNE=pg; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$2; mkdir -p "$O"
python3 set_jobs.py | while read c m what n; do $B -b -P gauge_scene_cars.py -- $c $m $what "$O" $n 1 2>&1 < /dev/null | grep -E "Error|Traceback"; echo "$c $m $what $(date +%T)"; done
