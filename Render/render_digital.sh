#!/bin/zsh
# renders the digital dashes: render_digital.sh <outdir> [car ...]
cd "${0:h}"; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1; shift
cars=($@); (( $#cars )) || cars=(audi z31 orca tundra monza incas vector)
for c in $cars; do for m in day night; do for s in off on; do
  $B -b -P gauge_scene_digital.py -- $c $m $s "$O" 400 2>&1 | grep -E "Error|Traceback"
done; echo "$c $m done $(date +%T)"; done; done
