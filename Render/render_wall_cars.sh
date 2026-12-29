#!/bin/zsh
# iPhone Lock Screen renders of the needle cars: render_wall_cars.sh <outdir> [car ...]
# Needle every 5 degrees, up to the end of each scale. Skips what is already there, so it can be run again after a stop.
cd "${0:h}"; export WALL=1 TUNE=pg; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1; shift; mkdir -p "$O"
typeset -A last=(e30 45 mk2 51 delta 56 p911 52 f40 50 r32 50 saab 52 countach 50 bmw2002 55 tr250 62 alfa 54 miata 55 rx7 51)
cars=($@); (( $#cars )) || cars=(delta tr250 e30 mk2 p911 f40 r32 saab countach bmw2002 alfa miata rx7)
for c in $cars; do for m in day night; do
  [[ -s "$O/${c}_${m}_dial.png" ]] || $B -b -P gauge_scene_cars.py -- $c $m dial "$O" 700 1 2>&1 | grep -E "Error|Traceback"
  [[ -s "$O/${c}_${m}_needle_$(( ${last[$c]:-60}-1 )).png" ]] || $B -b -P gauge_scene_cars.py -- $c $m needle "$O" 32 1 ${last[$c]:-60} 2>&1 | grep -E "Error|Traceback"
  echo "$c $m done $(date +%T)"
done; done
