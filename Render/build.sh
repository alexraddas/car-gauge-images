#!/bin/zsh
# One gauge from artwork to finished files.
#   build.sh preview <car>   quick look, day and night, in Render/out/preview
#   build.sh all <car>       everything: watch images, Lock Screen wallpapers, thumbnails
set -e; cd "${0:h}"; WHAT=$1; CAR=$2; PY=${PYTHON:-python3}; B=/Applications/Blender.app/Contents/MacOS/Blender
[[ ( $WHAT == preview || $WHAT == all ) && -n $CAR ]] || { sed -n 2,4p "$0"; exit 1 }
[[ $CAR == volvo || $CAR == digifiz ]] && { echo "$CAR has its own older scripts, see docs/ADDING_A_GAUGE.md"; exit 1 }
[[ -x $B ]] || { echo "Blender is not in /Applications"; exit 1 }
$PY -c "import PIL, numpy" || { echo "Run: pip install -r Render/requirements.txt"; exit 1 }
if $PY -c "from cars import CARS; import sys; sys.exit('$CAR' not in CARS)"; then KIND=needle
elif $PY -c "from make_digital import CARS; import sys; sys.exit('$CAR' not in CARS)"; then KIND=digital
else echo "$CAR is not in cars.py or make_digital.py yet"; exit 1; fi
O=$PWD/out; mkdir -p $O/preview $O/watch $O/wall
bl() { local log; log=$($B -b -P "$@" 2>&1) || true; if grep -qE "Traceback|^Error" <<< "$log"; then echo "$log" | tail -20; exit 1; fi }
echo "artwork"; if [[ $KIND == needle ]]; then $PY make_print_cars.py $CAR; else $PY make_digital.py $CAR; fi
if [[ $WHAT == preview ]]; then
  for m in day night; do
    if [[ $KIND == needle ]]; then bl gauge_scene_cars.py -- $CAR $m beauty $O/preview 64 1 35; else bl gauge_scene_digital.py -- $CAR $m on $O/preview 64; fi
  done
  echo "look at:"; ls $O/preview/${CAR}_*; exit
fi
rm -f $O/watch/${CAR}_*(N) $O/wall/${CAR}_*(N)
echo "watch images"; if [[ $KIND == needle ]]; then ./render_all.sh $O/watch $CAR; else ./render_digital.sh $O/watch $CAR; fi
$PY export.py $O/watch $CAR
echo "Lock Screen images"; if [[ $KIND == needle ]]; then ./render_wall_cars.sh $O/wall $CAR; else ./render_wall_digital.sh $O/wall $CAR; fi
[[ $O/livephoto -nt livephoto/main.swift ]] || swiftc -suppress-warnings -O -o $O/livephoto livephoto/*.swift
$PY make_wallpaper.py $CAR $O/wall $O/work $O/livephoto; rm -rf "${O:?}/work"
$PY make_thumb.py $CAR; $PY check.py $CAR
