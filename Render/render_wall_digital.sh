#!/bin/zsh
# iPhone Lock Screen renders of the digital dashes: render_wall_digital.sh <outdir> [car ...]
cd "${0:h}"; export WALL=1; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1; shift; mkdir -p "$O"
cars=($@); (( $#cars )) || cars=(digifiz vector audi z31 orca tundra monza incas)
for c in $cars; do for m in day night; do for s in off on; do
  [[ -s "$O/${c}_${m}_$s.png" ]] && continue
  if [[ $c == digifiz ]]; then $B -b -P gauge_scene_digifiz.py -- $m $s "$O" 400 2>&1 | grep -E "Error|Traceback"
  else $B -b -P gauge_scene_digital.py -- $c $m $s "$O" 400 2>&1 | grep -E "Error|Traceback"; fi
done; echo "$c $m done $(date +%T)"; done; done
