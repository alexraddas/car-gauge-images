# Car gauge images

Path-traced car gauges for an Apple Watch app and for iPhone Lock Screens that rev when the phone wakes. 22 cars, 30 VW Golf dials and 47 more dials from Volvo, Subaru, Datsun, Nissan, Toyota and others so far, each by day and by night, plus the scripts that make them.

![Eight gauges sweeping to the top and back](docs/sweep.gif)

The 22 cars, by day and by night:

![All gauges, day above night](docs/gallery.jpg)

The 30 VW Golf dials:

![VW Golf Mk1 and Mk2 dials, day above night](docs/golf.jpg)

The 47 other dials:

![Volvo 240, Subaru, Datsun, Nissan, Toyota and other dials, day above night](docs/dials.jpg)

Each Lock Screen wallpaper comes with three movements: sweep, rev and rev limiter. They're shown here at about half speed.

![Sweep, rev and rev limiter side by side](docs/movements.gif)

**Want to add a car?** Start with the [quick start](QUICKSTART.md). The [full guide](docs/ADDING_A_GAUGE.md) covers measuring a real gauge, digital dashes and fixing problems.

## What is where

| Folder | What | Made by |
|---|---|---|
| `Resources/Gauge/` | Watch images: an empty dial and the needle at every 5°, or a digital dash with its segments off and on | `Render/export.py` |
| `Phone/Wallpapers/` | Lock Screen Live Photos: a `.heic` still and a `.mov`, which belong together | `Render/make_wallpaper.py` |
| `Phone/Thumbs/` | Small pictures for the phone app's list | `Render/make_thumb.py`, `Render/make_dial_thumbs.py` |
| `Android/` | Tall dials with separate needles, for anyone who wants to build an [Android live wallpaper](Android/README.md) | `Render/make_live.py` |
| `Render/` | The scripts, the measurements (`cars.py`) and the dial artwork | |

The [gauges release](https://github.com/alexraddas/car-gauge-images/releases/tag/gauges) holds the same pictures in small files, one per gauge. The watch and phone apps download from it when a gauge is switched on, so please don't rename or remove its files. `Render/make_packs.py` makes and uploads them.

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

The VW Golf dials share their needles, because the real clusters do too. Those files start with `vw_`, such as `vw_mk2_day_needle_NN.png`, and count from 210° instead of the start of the scale. The dials in `Render/sets/` work the same way: their needle files start with `fam_`, and `first` in `Render/sets/__init__.py` is the angle they count from.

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

### Volvo 240 dials

- 1975 130 mph (`v240_e130`)
- 1980 85 mph (`v240_e85`)
- 1975 200 km/h (`v240_e200`)
- 1975 7000 rpm (`v240_et7`)
- 1981 85 mph (`v240_s85`)
- 1984 120 mph (`v240_s120`)
- 1983 200 km/h (`v240_s200`)
- 7000 rpm, white band (`v240_t7w`)
- Turbo 7000 rpm, yellow band (`v240_t7y`)
- quartz clock (`v240_clock`)
- 1990 120 mph (`v240_l120`)
- 1989 200 km/h (`v240_l200`)

### Subaru WRX and STI dials

- WRX 1990s rev counter (`sub_gc8_tach`)
- WRX 1990s 180 km/h (`sub_gc8_kmh`)
- STI white-face rev counter (`sub_sti5_tach`)
- STI white-face 180 km/h (`sub_sti5_kmh`)
- STI 2001 rev counter (`sub_bug_tach`)
- WRX 2002 rev counter (`sub_wrx_tach`)
- WRX 2002 140 mph (`sub_wrx_mph`)
- STI 2004 rev counter (`sub_blob_tach`)
- STI 2004 180 km/h (`sub_blob_kmh`)
- STI 2006 rev counter (`sub_hawk_tach`)
- STI 2008 rev counter (`sub_gr_tach`)
- STI 2008 160 mph (`sub_gr_mph`)
- STI 2015 rev counter (`sub_va_tach`)
- STI 2015 180 mph (`sub_va_mph`)

### Datsun and Nissan dials

- Datsun 240Z rev counter (`nis_240z_tach`)
- Datsun 240Z 160 mph (`nis_240z_speedo`)
- Datsun 510 SSS rev counter (`nis_510_tach`)
- Datsun 510 SSS 180 km/h (`nis_510_speedo`)
- Skyline GT-R Hakosuka 10000 rpm (`nis_hako_tach`)
- Skyline GT-R R33 (`nis_r33_tach`)
- Skyline GT-R R34 (`nis_r34_tach`)
- Skyline GT-R R34 Nismo, black (`nis_r34_nismo_black`)
- Skyline GT-R R34 Nismo, white (`nis_r34_nismo_white`)
- GT-R R35 (`nis_r35_tach`)

### Toyota AE86 and other dials

- Toyota AE86 rev counter, 1983 (`ae86_tach`)
- Toyota AE86 speedometer, 1983 (`ae86_speed`)
- Toyota AE86 rev counter, 1985 (`ae86_tach2`)
- Toyota AE86 speedometer, 1985 (`ae86_speed2`)
- Toyota Supra A80 rev counter (`supra_tach`)
- Mazda RX-7 FD rev counter (`fd_tach`)
- Honda NSX rev counter (`nsx_tach`)
- Honda Integra Type R rev counter (`itr_tach`)
- Mitsubishi Lancer Evo IX rev counter (`evo_tach`)
- DeLorean speedometer (`delorean_speed`)
- DeLorean rev counter (`delorean_tach`)

## Names and rights

This is a fan project, not connected with or approved by any of the companies named. Car names, logos and gauge makers' names belong to their owners. Parts taken from other projects are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
