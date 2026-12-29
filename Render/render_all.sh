#!/bin/zsh
# renders every sprite: render_all.sh <outdir> [car ...]   (default: all cars in cars.py)
cd "${0:h}"; export TUNE=pg; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1; shift
cars=($@); (( $#cars )) || cars=(e30 mk2 delta p911 f40 r32 saab countach bmw2002 tr250 alfa miata rx7)
go() { $B -b -P gauge_scene_cars.py -- $c $m $1 "$O" $2 1 $3 2>&1 | grep -E "Error|Traceback" }
for c in $cars; do for m in day night; do
  [[ $c == mk2 || $c == rx7 ]] && go sub 128
  [[ $c == saab ]] && { go hour 128; go minute 128 }
  go beauty 400 35; go dial 1200; go needle 128
  echo "$c $m done $(date +%T)"
done; done
