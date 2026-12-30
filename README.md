# Car gauge images

Path-traced car gauges for an Apple Watch app and for iPhone Lock Screens that rev when the phone wakes. 22 cars and 30 VW Golf dials so far, each by day and by night, plus the scripts that make them.

![Eight gauges sweeping to the top and back](docs/sweep.gif)

The 22 cars, by day and by night:

![All gauges, day above night](docs/gallery.jpg)

The 30 VW Golf dials:

![VW Golf Mk1 and Mk2 dials, day above night](docs/golf.jpg)

Each Lock Screen wallpaper comes with three movements: sweep, rev and rev limiter. They're shown here at about half speed.

![Sweep, rev and rev limiter side by side](docs/movements.gif)

**Want to add a car?** Start with the [quick start](QUICKSTART.md). The [full guide](docs/ADDING_A_GAUGE.md) covers measuring a real gauge, digital dashes and fixing problems.

## What is where

| Folder | What | Made by |
|---|---|---|
| `Resources/Gauge/` | Watch images: an empty dial and the needle at every 5°, or a digital dash with its segments off and on | `Render/export.py` |
| `Phone/Wallpapers/` | Lock Screen Live Photos: a `.heic` still and a `.mov`, which belong together | `Render/make_wallpaper.py` |
| `Phone/Thumbs/` | Small pictures for the phone app's list | `Render/make_thumb.py`, `Render/make_vw_thumbs.py` |
| `Android/` | Tall dials with separate needles, for anyone who wants to build an [Android live wallpaper](Android/README.md) | `Render/make_live.py` |
| `Render/` | The scripts, the measurements (`cars.py`) and the dial artwork | |

## File names

`<car>` is a short lowercase id, such as `e30`.

| File | Size | Meaning |
|---|---|---|
| `<car>_<day\|night>_dial.png` | 844 × 1097 | Dial without its needle |
| `<car>_<day\|night>_needle_NN.png` | about 360 × 780 | Needle and its shadow, `NN` × 5° from the start of the scale |
| `<car>_<day\|night>_<off\|on>.png` | 844 × 1097 | Digital dash, all segments dark or all lit |
| `<car>.json` | | Digital dash: the outline of every segment |
| `<car>_<sweep\|rev\|limiter>_<day\|night>.heic` / `.mov` | 1320 × 2868 / 884 × 1920 | Lock Screen wallpaper |

A few cars have extra parts, such as `sub` (small gauge needle) or `hour` and `minute` (clock hands). The Volvo R-Sport was the first and has no car name in front of its watch images: `day_dial.png`.

The VW Golf dials share their needles, because the real clusters do too. Those files start with `vw_`, such as `vw_mk2_day_needle_NN.png`, and count from 210° instead of the start of the scale.

Never rename or edit one half of a `.heic` / `.mov` pair. They share a hidden id, and iOS drops the motion if it doesn't match.

## The cars

The name in brackets is the car's id in the file names.

### Needle gauges

- Alfa Romeo Duetto (`alfa`)
- BMW 2002 Turbo (`bmw2002`)
- BMW E30 (`e30`)
- Ferrari 250 Testa Rossa (`tr250`)
- Ferrari F40 (`f40`)
- Lamborghini Countach (`countach`)
- Lancia Delta Integrale (`delta`)
- Mazda Miata (`miata`)
- Mazda RX-7 (`rx7`)
- Nissan Skyline GT-R R32 (`r32`)
- Porsche 911 Carrera (`p911`)
- Saab 900 Turbo (`saab`)
- Volvo R-Sport (`volvo`)
- VW Golf Mk2 (`mk2`)

### Digital dashes

- Audi Ur-Quattro (`audi`)
- Italdesign Orca (`orca`)
- Nissan 300ZX (`z31`)
- Oldsmobile Incas (`incas`)
- Opel Monza GSE (`monza`)
- Vector W8 (`vector`)
- Volvo Tundra (`tundra`)
- VW Golf Digifiz (`digifiz`)

### VW Golf Mk2 dials

Tachometers, speedometers and clocks from the different clusters, by VDO and Motometer. They have watch images only, no wallpapers.

- 7000 rpm, Motometer (`mk2_t7m`)
- 7000 rpm, VDO (`mk2_t7v`)
- 70 x100, VDO (`mk2_t7x`)
- 16V 8000 rpm, VDO (`mk2_t8v`)
- 16V 80 x100, VDO (`mk2_t8x`)
- US 7000 rpm, VDO (`mk2_t7u`)
- US 16V 8000 rpm, VDO (`mk2_t8u`)
- 120 mph, VDO (`mk2_s120v`)
- 120 mph, Motometer (`mk2_s120m`)
- US 140 mph, VDO (`mk2_s140v`)
- 16V 160 mph, VDO (`mk2_s160v`)
- 16V 160 mph, Motometer (`mk2_s160m`)
- 200 km/h, Motometer (`mk2_s200m`)
- 220 km/h, VDO (`mk2_s220v`)
- 260 km/h, Motometer (`mk2_s260m`)
- clock, Motometer (`mk2_clock`)

### VW Golf Mk1 and Rabbit dials

- GTI 7000 rpm, Motometer (`mk1_t7m`)
- GTI 7000 rpm, VDO (`mk1_t7v`)
- GTI 220 km/h (`mk1_s220`)
- US 100 mph, VDO (`mk1_s100`)
- clock, VDO (`mk1_clock`)
- 1981 70 x100, Motometer (`mk1b_tm`)
- 1981 70 x100, VDO (`mk1b_tv`)
- 1981 two gauges, VDO (`mk1b_t2`)
- 1981 120 mph, Motometer (`mk1b_s120`)
- 1981 200 km/h, VDO (`mk1b_s200`)
- 1981 clock, VDO (`mk1b_clock`)
- Rabbit GTI 70 x100, VDO (`rab_t`)
- Rabbit GTI 115 mph, VDO (`rab_s115`)
- Rabbit 85 mph, VDO (`rab_s85`)

## Names and rights

This is a fan project, not connected with or approved by any of the companies named. Car names, logos and gauge makers' names belong to their owners. Parts taken from other projects are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
