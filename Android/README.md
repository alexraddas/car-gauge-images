# Images for an Android live wallpaper

An iPhone wallpaper is a short recorded clip. On Android an app draws the wallpaper itself, so the needle can keep moving and show real seconds, time and battery. That needs the dial and the needle as separate images, in a tall phone shape. They're all here, for all 22 cars, by day and by night.

**There is no Android app yet.** These are the parts for one. The positions have been checked by rebuilding the iPhone wallpapers from them, but nobody has tried them on an Android phone.

**There is a much bigger set now:** 667 gauges, as zips with their own list and guide, at `https://gauges.be-rad.net/android/` (start with [README.md](https://gauges.be-rad.net/android/README.md) and [gauges.json](https://gauges.be-rad.net/android/gauges.json)). The rest of this page is about the 22 cars in this folder.

## What is here

| File | What |
|---|---|
| `gauges.json` | Every position, size and angle you need, per car |
| `<car>/<day\|night>_dial.webp` | Dial without anything that moves |
| `<car>/<day\|night>_needle_NN.webp` | Needle with its shadow, one every 5° |
| `<car>/<day\|night>_sub_NN.webp` | Small battery needle, 21 levels from empty to full (`mk2`, `rx7`) |
| `<car>/<day\|night>_hour_NN.webp`, `_minute_NN` | Clock hands, one every 10° (`saab`) |
| `<car>/<day\|night>_off.webp`, `_on` | Digital dash with every segment dark, and every segment lit |

Dials are 1320 × 2868, with the gauge in the lower half and the space above left free for the clock.

## gauges.json

All positions are pixels on the 1320 × 2868 canvas, from the top left. All angles are degrees clockwise from 12 o'clock. Values are in hundreds of rpm, so 35 is 3,500 rpm.

| Field | Meaning |
|---|---|
| `kind` | `needle` or `digital` |
| `rest`, `top`, `idle`, `limiter` | Useful values for a rev, a sweep and a rev limiter |
| `scale` | `[value, angle]` pairs. Go in a straight line between them. Some scales are uneven, so use all of them |
| `needle.pivot` | Where the needle turns, on the canvas |
| `needle.image_pivot` | The same point inside each needle image |
| `needle.first`, `every`, `count` | Angle of image 00, degrees between images, number of images |
| `small.left_top` | Where to put the battery needle image. Don't turn it |
| `clock` | Centre of the clock. The hands turn around the middle of their image |
| `panel`, `segments` | Digital dashes: see below |

## Drawing a needle

Each image shows the needle pointing **straight up**, but lit and shadowed as if it were at its own angle. So you pick the two images nearest to the angle you want, turn both to that angle, and blend them.

1. Find the angle for the value from `scale`.
2. `x = (angle - first) / every`, `i = floor(x)`, `f = x - i`.
3. Draw the dial.
4. Move to `needle.pivot`, turn by the angle, and draw images `i` and `i + 1` so that `image_pivot` lands on the pivot.
5. Blend them as a **weighted sum**: `image[i] × (1 - f) + image[i+1] × f`, colour and transparency both. On Android that's a layer (`saveLayer`) with the second image drawn in `BlendMode.PLUS`. Drawing one half-transparent image over the other instead makes the needle flicker as it turns.

For a needle that shows seconds, use the seconds as the value: 30 seconds points to 30, or to 3 on a dial marked in thousands.

The cap in the middle is part of the dial, or cut out of the needle images where it sits on top. On the real gauge it turns with the needle, but it's round and has no marks off its centre, so it looks the same.

Clock hands work the same way, with `first` 0. After the last image, carry on with image 00.

## Drawing a digital dash

Draw `off`, then draw `on` only inside the segments that should be lit. Their outlines are in `Resources/Gauge/<car>.json`, as fractions of the panel's width:

`canvas x = panel.x + x × panel.width`, `canvas y = panel.y + y × panel.width`

`Render/make_wallpaper.py` is a complete working example. Look for `if CAR=="digifiz"` and the `else` after it, which show every kind of field. The rolling odometers and tapes (`drum`, `big`, `odo`, `tape`) are separate images in `Resources/Gauge/`.

## Good to know

- **Screen shapes.** Scale the canvas to cover the screen, keeping the bottom centre in place. On a 20:9 phone that trims about 1% off each side, which is safe. On taller screens, check that the marks at the edges survive.
- **Memory.** One needle image is up to about 3 MB once loaded. Keep only the ones near the needle, or scale them down.
- **Battery.** Stop drawing in `onVisibilityChanged(false)`. [Google asks for this](https://developer.android.com/reference/android/service/wallpaper/WallpaperService.Engine).
- **Lock Screen.** Some phones may not allow live wallpapers there. Test on a real one.

## Making them again, or adding a car

```bash
./Render/render_live.sh Render/out/live m3
python3 Render/make_live.py Render/out/live m3
python3 Render/check_live.py Render/out/live.png m3
```

The last step needs the iPhone wallpapers from `build.sh all m3`. It rebuilds them from these images, compares the two, and should say `ok`.
