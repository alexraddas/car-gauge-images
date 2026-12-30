#!/bin/zsh
# Tall images for a wallpaper that an app draws, such as on Android: render_live.sh <outdir> [car ...]
# Then: make_live.py <outdir> [car ...]. Skips what is already there, so it can be run again after a stop.
cd "${0:h}"; export WALL=1 LIVE=1 TUNE=pg; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1; shift; mkdir -p "$O"
typeset -A last=(e30 46 mk2 51 delta 56 p911 52 f40 50 r32 50 saab 52 countach 50 bmw2002 55 tr250 62 alfa 54 miata 55 rx7 51)
cars=($@); (( $#cars )) || cars=(volvo e30 mk2 delta p911 f40 r32 saab countach bmw2002 tr250 alfa miata rx7 digifiz audi z31 orca tundra monza incas vector)
bl() { $B -b -P "$@" 2>&1 | grep -E "Error|Traceback" }
for c in $cars; do for m in day night; do
  case $c in
    volvo) [[ -s $O/${m}_dial.png ]] || bl gauge_scene.py -- $m dial "$O" 700 1
           [[ -s $O/${m}_needle_54.png ]] || bl gauge_scene.py -- $m needle "$O" 32 1;;
    digifiz|audi|z31|orca|tundra|monza|incas|vector) ./render_wall_digital.sh "$O" $c >/dev/null;;
    *) n=${last[$c]:-60}
       [[ -s $O/${c}_${m}_dial.png ]] || bl gauge_scene_cars.py -- $c $m dial "$O" 700 1
       [[ -s $O/${c}_${m}_needle_$((n-1)).png ]] || bl gauge_scene_cars.py -- $c $m needle "$O" 32 1 $n
       [[ $c == mk2 || $c == rx7 ]] && { [[ -s $O/${c}_${m}_sub_20.png ]] || bl gauge_scene_cars.py -- $c $m sub "$O" 32 1 }
       [[ $c == saab ]] && for h in hour minute; do [[ -s $O/${c}_${m}_${h}_35.png ]] || bl gauge_scene_cars.py -- $c $m $h "$O" 32 1; done;;
  esac
  echo "$c $m done $(date +%T)"
done; done
