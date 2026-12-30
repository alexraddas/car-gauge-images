# Quick start: add a car

You'll copy a working starter gauge, change it to match your car, and run one command. It uses the needle gauge steps. For a digital dash, see [the full guide](docs/ADDING_A_GAUGE.md#digital-dashes).

## 1. Set up (once)

You need a Mac with Apple silicon, and these:

- [Blender 4.5](https://www.blender.org/download/) in `/Applications` (4.5.3 is the version tested)
- Google Chrome in `/Applications` (it draws the dial artwork)
- Xcode or its command line tools: `xcode-select --install`
- Python 3

```bash
git clone <this repo's address> car-gauge-images
cd car-gauge-images
python3 -m venv .venv
source .venv/bin/activate
pip install -r Render/requirements.txt
```

Run `source .venv/bin/activate` again whenever you open a new terminal.

**Check that it works:**

```bash
./Render/build.sh preview starter
open Render/out/preview
```

After about 20 seconds you should have a plain 0 to 8 rev counter with a red needle, by day and by night.

## 2. Copy the starter

Pick a short lowercase id with no underscores, such as `m3`. Then make three edits:

1. **`Render/cars.py`**: copy the whole `"starter"` entry and rename it `"m3"`. This is the shape: angles, needle, hub, screws, lights.
2. **`Render/make_print_cars.py`**: copy the `if CAR=="starter":` block, paste it just before `elif CAR=="e30":`, and make its first line `elif CAR=="m3":`. This is what's printed on the dial.
3. **`Render/cars.py`** again: add `m3=(0,80,9,70),` to `LOOK`, near the bottom. The four numbers are rest, top of the scale, idle and rev limiter, in hundreds of rpm.

## 3. Make it look like your car

Find a sharp, straight-on photo of the real gauge, by day, and one lit at night if you can. Set these first, because they matter most:

| In `cars.py` | What it is |
|---|---|
| `a0` | Angle of 0, in degrees clockwise from 12 o'clock |
| `step` | Degrees from one printed number to the next |
| `needle` | Length, width and colour |
| `filter` | Colour of the numbers when lit at night |

Preview, compare with the photo, and repeat:

```bash
./Render/build.sh preview m3
```

## 4. Build everything

```bash
./Render/build.sh all m3
```

This takes about 10 minutes for a needle gauge and 2 for a digital dash on an M4 Pro. It makes the watch images, all six wallpapers and the thumbnails, puts them in the right folders and checks that nothing is missing. It should end with `ok m3`.

If you'd like the car to work on Android too, also make [the live wallpaper images](Android/README.md#making-them-again-or-adding-a-car). This step is optional.

## 5. Send it in

```bash
git checkout -b add-m3
git add Render Resources Phone Android
git commit -m "Add BMW M3 gauge"
git push -u origin add-m3
```

No write access? Fork the repo first and push to your fork. Then open a pull request with:

- the car, its year, and which gauge it is
- the day and night preview pictures, next to the photo you worked from, or a link to it
- if you like, an animated picture of it (needs `brew install ffmpeg`): `python3 Render/make_gif.py Render/out/m3.gif 2 m3_sweep_day m3_sweep_night`
- anything you had to guess, such as the night colour

Don't commit photos you don't have the rights to. A link is fine.

**When it shows up in the app.** Dials in `Render/sets/` appear by themselves once the maintainer publishes them. A car in `cars.py` or a digital dash also needs an app update, because the app's code isn't in this repo.
