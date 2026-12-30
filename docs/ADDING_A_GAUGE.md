# Adding a gauge: the full guide

Do the [quick start](../QUICKSTART.md) first. This page explains what each part does and how to get a close match.

- [How the pictures work](#how-the-pictures-work)
- [Measuring the real gauge](#measuring-the-real-gauge)
- [Fields in cars.py](#fields-in-carspy)
- [Drawing the print](#drawing-the-print)
- [Unusual gauges](#unusual-gauges)
- [Digital dashes](#digital-dashes)
- [Lock Screen wallpapers](#lock-screen-wallpapers)
- [Android live wallpapers](#android-live-wallpapers)
- [Checklist](#checklist)
- [Problems and fixes](#problems-and-fixes)

## How the pictures work

Each gauge is a 3D model, lit and rendered in Blender. Nothing is drawn by the app except the needle's angle.

1. `make_print_cars.py` draws the dial's print as flat artwork.
2. `gauge_scene_cars.py` puts it on a textured plastic dial with a hub, screws, a needle and lights.
3. It renders the empty dial once, then the needle with its shadow at every 5°. The lights stay still while the needle turns, so highlights and shadows are right at every angle.
4. The app shows the dial and blends the two nearest needle pictures.

`build.sh` runs all of this. The scripts can also be run one at a time; each explains itself in its first lines.

## Measuring the real gauge

This matters more than anything else. Judging angles by eye was off by up to 28° on the first gauge.

- **All lengths are in dial radii.** 1 is the distance from the needle's pivot to the middle of the scale marks. `x` goes right, `y` goes **down**, and the pivot is `0,0`.
- **All angles are clockwise from 12 o'clock.** 3 o'clock is 90, 9 o'clock is 270.
- **To get an angle:** read the pixel position of the pivot (`px,py`) and of a mark (`mx,my`) in any image editor. The angle is `degrees(atan2(mx-px, py-my))`, plus 360 if it's negative.
- **`step`:** measure the first and last numbers and divide by the number of steps between them. Check one in the middle. If it doesn't fit, the scale is uneven or the photo is tilted.
- **Tilted photos** squash the dial. Look for a straight-on one, or measure many marks and fit the camera angle along with the scale.
- **Check that the pivot is really in the middle.** On the Saab 900 it isn't.
- **Night colour:** use a photo with the original bulbs. Many cars online have been converted to LED.
- **Check that a photo isn't mirrored.** The lettering should read the right way round.

## Fields in cars.py

| Field | Meaning |
|---|---|
| `a0`, `step` | Angle of 0, and degrees per printed number |
| `per` | Seconds per printed number on the watch, where the needle shows seconds. Leave at 10 |
| `view` | Width of the picture in dial radii. Smaller makes the dial bigger. About 2.28 fills the screen |
| `dial` | Plastic: `base` brightness, `rough` (higher is more matt), `spec` shine, `grain` (scale, strength) |
| `needle` | `tip` and `tail` length, `w0` width at the hub, `w1` at the tip, `point` length of a pointed end, `color`, `glow` at night. `round=True` for round ends |
| `hub` | `r` radius, `h` height, `color`, `rough`. `over=True` if the hub covers the needle |
| `screws`, `screw` | Positions, and the type: `slot`, `cross` or `hole` |
| `filter` | Night colour of white print, as red, green, blue from 0 to 1 |
| `cfilter` | What the night light does to coloured print, such as the red zone |
| `emit` | How brightly the print glows at night |
| `bulbs` | Bulbs behind the dial: `x, y, size, brightness`. Two at the top and a weak one below looks right |
| `base` | Night glow away from the bulbs |
| `lamp` | Light falling on the dial from above at night: colour, strength |

Colours are linear, not the 0 to 255 values from an image editor. To convert one value: `(v/255) ** 2.2`.

Keep `window=None` and `sub=None` if your gauge has neither. Optional fields that the starter doesn't have can stay out.

## Drawing the print

Each car has its own block in `make_print_cars.py`. `ang(3)` is the angle of the number 3, and `P(r, angle)` gives the `x,y` of a point.

| Helper | Draws |
|---|---|
| `tick(angle, r0, r1, width, colour)` | A scale mark from radius `r0` to `r1` |
| `band(r0, r1, angle0, angle1, colour)` | A coloured arc, such as a red zone |
| `helv(text, x, y, height, width, colour)` | Text in a Mac font. `width=None` keeps its natural width |
| `text(text, x, y, width, height, sv, sh, colour, style)` | Squared-off lettering, for VW and Veglia style digits |
| `line(x0, y0, x1, y1, colour, width)` | A straight line |
| `path(d, stroke, width, fill)` | Any SVG path, for logos and symbols |

`lin(r, g, b)` turns linear values into a colour.

- Place each number at its measured position. Few dials have them on a perfect circle.
- Trace logos from a close-up photo. Drawing them from memory doesn't work.
- Make sure marks are the right shape: bars, dots and blocks differ between makers.

## Unusual gauges

Copy from a car that already has what you need.

| Feature | Field | Example |
|---|---|---|
| Pivot not in the middle | `pivot` | `saab` |
| Cut-out window with a small gauge | `window`, `sub` | `e30`, `mk2` |
| Small gauge that shows the battery | `sub` | `mk2`, `rx7` |
| Clock with hands | `clock` | `saab` |
| Uneven scale | `stops` | `miata` |
| Extra needle that never moves | `bars` | `tr250`, `alfa` |
| Trim ring | `ring` | `miata` |
| Metal hub | `hub` with `metal=True` | `alfa` |

A small gauge or a clock needs extra needle pictures, so add the car to the `sub` or `hour` / `minute` line in `render_all.sh`.

If the first numbers are squeezed together, or the scale is uneven, also add the car to `needle_angle()` in `cars.py`, next to `bmw2002` or `miata`. Otherwise the needle will miss the marks in the wallpaper.

## Many dials from one cluster

The VW Golf dials are described in `vw.py`, one line each: the look, the scale and what is printed on it. `print_vw.py` draws them all, and dials from the same cluster share one set of needles (the `family`), so another variant only adds two dial pictures.

1. Add a line to `VW` in `vw.py`. Copy the closest one.
2. Draw it with `make_print_cars.py <id>` and look at `print_<id>.png`.
3. Render with `render_vw.sh <outdir>`, copy with `export.py <outdir> <id>`, then run `make_dial_thumbs.py`.

Other makes live in `Render/sets/`, one pair of files each: `<make>.py` says what each dial is and `<make>_print.py` draws it. This is the easiest place to add a dial, because nothing else needs changing.

| Field | Meaning |
|---|---|
| `label` | Name of the dial |
| `needles` | Name of the needle set. Dials with the same needle and hub can share one |
| `kind` | `tach`, `speedo` or `clock` |
| `scale` | Measured `(value, angle)` points. Two are enough for an even scale; list every number if it is uneven, as on many old Japanese dials |
| `shown` | The values the needle points to at 0, 10 ... 60 seconds |
| `look` | The same fields as in `cars.py` |

- `measure.py` works out the camera angle from marks read off a photo, so a tilted photo still gives true positions. It explains itself in its first lines.
- `SETS=<make>` in front of a command loads only that make.
- `render_set.sh <make> <outdir>` renders everything a make needs. Then run `export.py <outdir> <first part of the ids> fam_<needles>`, `make_digits.py <outdir>` if there are odometers, `make_dial_thumbs.py` and `check.py <id>`.

Small needles must turn about the point that their own marks point to. Extend two of the marks on a photo: they cross at the pivot.

## Digital dashes

A digital dash is rendered twice, once with every segment dark and once with all of them lit. The app then shows the lit picture only where a segment should be on.

1. **`make_digital.py`:** write a function for the car and add it to `CARS` near the bottom. `audi()` is a good one to copy.
2. **`gauge_scene_digital.py`:** add a line to the table at the top: panel colour, shine and light strength.
3. **`cars.py`:** add the car to `LOOK`.

Then `build.sh preview` and `build.sh all` work the same way.

- **Canvas:** 600 × 780, `y` down. Keep `x` 435 to 547, `y` 90 to 120 empty, because the watch shows its own clock there.
- **Colours come in pairs:** what the surface looks like, and what it emits.
- **Real dashes are far wider than a watch.** Measure the graphs and digit shapes, then rearrange them to fit.

| Helper | Use it for |
|---|---|
| `digits(source, cells, ink)` | Seven-segment numbers |
| `bars(source, at, shapes, ink)` | A bar graph, lit up to a value. `pick=True` lights only the highest one reached |
| `when("night", shape, ink)` | A lamp that's on at night |
| `drums(...)` | Rolling odometer digits |
| `text`, `path`, `poly`, `icon` | Anything that's always visible |

`source` is what the part shows: `seconds`, `minutes`, `revs`, `time`, `date` or `battery`.

The Volvo 240 (`make_print.py`, `gauge_scene.py`) and the VW Digifiz (`make_digifiz.py`, `gauge_scene_digifiz.py`) came first and have their own scripts. Don't copy those for a new car. Rebuilding the Volvo's artwork also needs `whole_cluster.svg` from the project named in [the notices](../THIRD_PARTY_NOTICES.md).

## Lock Screen wallpapers

Each car has three movements: **sweep** (to the top and back), **rev** (a blip, then idle) and **limiter** (bouncing near the redline).

On the phone tested, an iPhone 18 Pro Max with iOS 27, the Lock Screen played only about the last 12 frames before the still picture. So every movement is 12 frames long at 30 frames per second and ends exactly on the still. If you change that, test it on a real phone; the simulator and a preview don't show the problem.

To try one, put the `.heic` and `.mov` in Photos together as a Live Photo, or use the app.

## Android live wallpapers

These need the dial and needle as separate tall images, which `render_live.sh` and `make_live.py` make. [Android/README.md](../Android/README.md) explains them.

## Checklist

- [ ] The needle sits on the first and last marks, and on one in the middle
- [ ] Numbers, marks and logo match the photo in size and place
- [ ] Coloured zones start and end at the right values
- [ ] By day, the hub can still be told apart from the dial
- [ ] At night, the print is brightest at the top and fades toward the bottom
- [ ] The needle rests, idles and stops at sensible values in the wallpapers
- [ ] `python3 Render/check.py <car>` says `ok`

`python3 Render/check.py` without a car checks all of them.

## Problems and fixes

| What you see | Why |
|---|---|
| `Run: pip install …` | The environment isn't active. Run `source .venv/bin/activate` |
| `<car> is not in cars.py …` | The entry is missing or the id is spelled differently |
| `Add <car> to LOOK …` | Step 2.3 of the quick start is missing |
| Dial has no print | There's no block for the car in `make_print_cars.py` |
| Needle misses the marks | `a0` or `step` is off, or the scale is uneven |
| Needle misses the marks only in the wallpaper | Add the car to `needle_angle()` in `cars.py` |
| Letters in the wrong font | Your Mac doesn't have it, and Chrome uses another without saying so. Use a font that comes with macOS |
| "5" looks like "S", or "8" like "θ" | Give "5" a square top left corner, and "8" a narrower waist |
| Wallpaper doesn't move | The `.heic` and `.mov` don't belong together, the Live Photo button is off, or Low Power Mode is on |

## Counters with moving digits

A dial with an odometer gets a picture of every digit in every counter window, with the light of that exact spot. An app lays them over the number printed on the dial.

1. `python make_print_cars.py <dial>` writes `wheels_<dial>.json`, the place of each window. Run it again with `DIGIT=0` to `DIGIT=9` in front for the ten versions of the artwork.
2. `blender -b -P gauge_scene_cars.py -- <dial> <day|night> digits <outdir> 1200` renders the windows with each digit.
3. `python make_digits.py <outdir>` packs them into `<dial>_<day|night>_digits.png` (a column for every wheel, a row for every digit) and writes `counters.json`. Dials that aren't in `<outdir>` keep what they had.

## Publishing to the apps

For the maintainer, on a Mac with the `gh` command signed in:

1. `python pack_app.py` makes smaller copies of the images.
2. `python make_packs.py` packs them, one file per gauge and one per set of shared needles, and writes the list `gauges.json`. Its first lines explain the format.
3. `python make_packs.py --publish` uploads what is new to the `gauges` release. The list goes last, so it never names a file that isn't there yet.

The phone looks for a new list when it is opened, at most once an hour, and the watch once a day. New dials start switched off. Files have a checksum in their name, so a corrected gauge gets a new file and the apps fetch it by themselves. Leave the old files in the release: an app with an older list still asks for them.
