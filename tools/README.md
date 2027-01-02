# Tools for weapons and models

Run the scripts from the repository root. Each file's header has its usage. [Making weapons](../docs/Weapon_Pipeline.md) and [making vehicles](../docs/Vehicle_Pipeline.md) explain the steps.

Most need the unpacked game. `bake.py` and the `build_*.py` scripts of the machine guns and the PaK 40 run in Blender. `paint.py`, `surf.py`, `hands.py`,
`shapes.py`, `sculta.py` and `weapon_kit.py` need numpy, some of them Pillow too (`python -m pip install numpy pillow`). Paths under `src/` and `ls3df/` in the
comments are in [OpenHD2_game](https://github.com/RellHaiser/OpenHD2_game).

| Script | What it does |
|---|---|
| `hd2_4ds.py`, `hd2_5ds.py` | Read and write the game's models and animations. The other scripts use them |
| `dump4ds.py`, `render4ds.py` | List a model's parts; draw it |
| `catalog.py`, `catalog_render.py` | The combat catalog in `docs/Combat_Catalog.md` and its pictures in `docs/catalog` |
| `weapon_check.py` | Checks a weapon's model for the frames, names and limits the game needs, and a static gun's wreck against the gun |
| `surface_maps.py`, `surface_view.py` | Normal and specular maps for OpenHD2: make and write them for a build script, say what is in one; draw a finished model without and with them |
| `vehicle_check.py` | Checks a vehicle with its hit zones, wreck and shadow, also against the vehicle it was made from |
| `armour_check.py` | Shoots at a vehicle's hit zones by the game's rules: how many hits destroy it from the front, the side and the rear |
| `place_vehicle.py` | Lists a mission's vehicles; gives one another model, place or driving values, and prints or changes single ones |
| `gun_clearance.py`, `roof_contact.py` | Measure where a mounted gun touches its mount or vehicle |
| `sculta.py`, `shapes.py`, `bake.py`, `paint.py`, `surf.py`, `hands.py`, `weapon_kit.py` | Make a weapon from a script: shape, texture, models on a donor's rig, check pictures ([With the scripts](../docs/Weapon_Pipeline.md#with-the-scripts)) |
| `build_mg34.py`, `build_mg34_reload.py`, `build_mg34_lafette.py`, `build_mg34_ground.py` | The MG 34s: carried, its reload, on the Lafette, on the bipod and the tripod |
| `build_mg42.py` | The MG 42s, stationary and carried |
| `build_m1919.py` | The Browning M1919A4s, on tripods and on the SAS Jeep |
| `build_m2hb.py` | The Browning M2HBs, on the M3 tripod in three heights and on two Jeeps |
| `breda37_source.py`, `breda37_paint.py`, `build_breda37.py`, `add_breda37.py` | The Breda M37: its shape for Sculta, its paint, the guns with their shots and pictures, and its items |
| `build_jeep.py`, `jeep_paint.py` | The US Jeep, the SAS Jeep's body (`--jeep sas`), the winter Jeep with its hood up (`--jeep winter`), the green one with it (`--jeep hood`) and their wrecks; what is painted where, with relief and highlights |
| `citroen_source.py`, `citroen_parts.py`, `citroen_inside.py`, `citroen_paint.py`, `build_citroen.py` | The Citroën 11: its curves, its parts for Sculta (outside; cabin, underside and wheels), its paint, and the finished car with its wreck and shadow, on `build_jeep.py` |
| `panzer3_source.py`, `panzer3_parts.py`, `panzer3_tracks.py`, `panzer3_paint.py`, `build_panzer3.py` | The Panzer III Ausf. E, in the same way: `--tank europe`, `desert` or `winter` (a new vehicle, with hit zones and shots of its own) |
| `panzer3_wreck.py`, `build_panzer3_wreck.py` | The burnt-out Panzer III of Africa 2: the Ausf. E's parts, beaten and burnt, as a turret to man, a hull and a lying turret. Stages `gun`, `gunfar`, `hull`, `mech`, `hullfar` can run beside each other, `model` after them. With normal and specular maps |
| `panzer3j_source.py`, `panzer3j_parts.py`, `panzer3j_tracks.py`, `panzer3j_paint.py`, `build_panzer3j.py` | The Panzer III Ausf. J, three new vehicles: `build_panzer3.py` with other parts, places and hit zones. Parts and paint that both tanks share are here |
| `add_kwk5cm.py` | The 5 cm KwK 38 and KwK 39 and their shell, in `items.sav`: the first version's guns, which the tanks no longer use |
| `panzer4g_source.py`, `panzer4g_parts.py`, `panzer4g_tracks.py`, `panzer4g_paint.py`, `build_panzer4g.py` | The Panzer IV Ausf. G, four new vehicles, on `build_panzer3.py`: a rig with eight road wheels a side, four paints with relief and highlights (`--tank`); and the Ausf. F2, a fifth one with its own brake, smoke candle box and stowage (`--tank f2`) |
| `stug3g_source.py`, `stug3g_parts.py`, `stug3g_tracks.py`, `stug3g_paint.py`, `build_stug3g.py` | The StuG III Ausf. G, three new vehicles, on `build_panzer3j.py`: a casemate in the turret's place, Zimmerit and side skirts (`--tank europe`, `winter` or `skirts`) |
| `opel_source.py`, `opel_parts.py`, `opel_paint.py`, `opel_flak.py`, `build_opel.py` | The Opel Blitz: its curves, its parts for Sculta, three paints with their maps, the Flak 38 on its bed, and the game's seven lorries with their wrecks and shadows, on `build_jeep.py` |
| `bedford_source.py`, `bedford_parts.py`, `bedford_paint.py`, `build_bedford.py` | The Bedford OYD: its curves, its parts for Sculta, its paint with relief and highlights, and the finished lorry with its wreck, hit zones and shadow, on `build_opel.py` and `build_jeep.py` |
| `l3000_source.py`, `l3000_parts.py`, `l3000_paint.py`, `build_l3000.py` | The Mercedes-Benz L 3000, a new vehicle: its curves, its parts for Sculta, its paint with relief and highlights, and the finished lorry with its wreck, hit zones and shadow, on `build_bedford.py`, `build_opel.py` and `build_jeep.py` |
| `spa38_source.py`, `spa38_parts.py`, `breda20_parts.py`, `spa38_paint.py`, `build_spa38.py` | The FIAT-SPA 38R with the 20 mm Breda 20/65, a new vehicle: its curves, its parts and those of the gun for Sculta, its paint with relief and highlights, and the finished lorry with its wreck, hit zones and shadow, on `opel_flak.py`, `build_flak38.py`, `build_bedford.py`, `build_opel.py` and `build_jeep.py` |
| `admiral_source.py`, `admiral_parts.py`, `admiral_inside.py`, `admiral_paint.py`, `build_admiral.py` | The Opel Admiral, a new vehicle: its curves, its parts for Sculta, its cabin, its paint with relief and highlights, and the finished car with its wreck, hit zones and shadow, on the Citroën's curves and seats, `build_chariot.py`, `build_bedford.py`, `build_opel.py` and `build_jeep.py` |
| `tatra_source.py`, `tatra_parts.py`, `tatra_inside.py`, `tatra_paint.py`, `build_tatra.py` | The Tatra 57 A, a new model for the game's own roadster: its curves, its parts for Sculta, its cabin, its paint with relief and highlights, and the finished car with its wreck, hit zones and shadow, on the Citroën's curves and seats, `build_chariot.py`, `build_bedford.py`, `build_opel.py` and `build_jeep.py` |
| `krupp_source.py`, `krupp_parts.py`, `krupp_paint.py`, `build_krupp.py` | The Krupp Protze: its curves, its parts for Sculta, its paint with relief and highlights, and the finished lorry with its wreck, hit zones and shadow, on `build_bedford.py`, `build_opel.py` and `build_jeep.py` |
| `halftrack_source.py`, `halftrack_parts.py`, `halftrack_paint.py`, `halftrack_tracks.py`, `build_halftrack.py` | The M3 half-track: its plates and measures, its parts for Sculta, its paint with relief and highlights, its rubber track, and the finished car with its wreck, hit zones and shadow, on `build_bedford.py`, `build_opel.py`, `build_jeep.py`, `build_panzer3j.py`, `build_kuebel.py` and `build_tiger.py` |
| `isu152_source.py`, `isu152_parts.py`, `isu152_tracks.py`, `isu152_paint.py`, `build_isu152.py` | The ISU-152: its plates and measures, its parts for Sculta, its tracks, its paint, and the finished vehicle with its wreck, hit zones, shadow and shot, on `build_panzer3.py`, `build_tiger.py` and `build_jeep.py` |
| `puma_source.py`, `puma_parts.py`, `puma_paint.py`, `build_puma.py` | The Puma: its plates and measures, its parts for Sculta, its paint with relief and highlights, and the finished car with its wreck, hit zones, shadow and shot, on `build_isu152.py`, `build_tiger.py` and `build_jeep.py` |
| `chariot_source.py`, `chariot_parts.py`, `chariot_paint.py`, `build_chariot.py` | The Chariot Mk I, the game's mini-submarine: its curves, its parts for Sculta, its paint with relief and highlights, and the finished boat with its shadow, on `build_opel.py` and `build_jeep.py` |
| `kuebel_source.py`, `kuebel_parts.py`, `kuebel_paint.py`, `build_kuebel.py` | The Kübelwagen: its curves, its parts for Sculta, four paints with their maps, and the game's six cars with their wrecks and shadows, on `build_opel.py` and `build_jeep.py` |
| `sdkfz251_source.py`, `sdkfz251_parts.py`, `sdkfz251_tracks.py`, `sdkfz251_paint.py`, `build_sdkfz251.py` | The Sd.Kfz. 251: its plates, its parts for Sculta, its tracks, two paints with relief and highlights, and the game's two half-tracks with their wrecks and shadows, on `build_opel.py`, `build_tiger.py` and `build_jeep.py` |
| `sherman_source.py`, `sherman_parts.py`, `sherman_tracks.py`, `sherman_paint.py`, `build_sherman.py` | The Sherman M4A1: its castings as formulas, its parts for Sculta, rubber tracks, three paints with relief and highlights, and the game's three tanks with their wrecks, hit zones, shadows and shots (`--tank europe`, `africa` or `winter`), on `build_panzer3.py` |
| `panther_source.py`, `panther_parts.py`, `panther_tracks.py`, `panther_paint.py`, `build_panther.py` | The Panther Ausf. A: its measures, its parts for Sculta, tracks over overlapping wheels, its paint with Zimmerit, with relief and highlights, and the game's tank with its wreck, hit zones, shadow and shots, on `build_panzer3.py` |
| `pantherg_source.py`, `pantherg_parts.py`, `pantherg_tracks.py`, `pantherg_paint.py`, `build_pantherg.py` | The Panther Ausf. G, a new vehicle on `build_panther.py`: what it has in common with the Ausf. A comes from `panther_parts.py`, here are its hull sides, skirts, mantlet, exhausts, idler and the whitewash |
| `bmw_source.py`, `bmw_parts.py`, `bmw_paint.py`, `build_bmw.py` | The BMW R 75 with sidecar: its curves, its parts for Sculta, its paint in grey and sand with maps, and the game's motorcycle with wreck and shadow, on `build_jeep.py` |
| `bmw_mg34_parts.py`, `build_bmw_mg34.py` | The mount for our MG 34 and the carrier for its drums, and the finished motorcycle with gun, gunner's seat, wreck, hit zones, shadow and shot, put together from the mods `BMW_R75`, `MG34` and `MG34_Ground`; and both motorcycles in sand |
| `fighter_shapes.py`, `macchi_source.py`, `bf109_source.py`, `fighter_paint.py`, `build_fighters.py` | The two attacking fighters: wings, bodies and pilot as lofts for Sculta, each plane's curves, their paint, and the finished models with glass and turning propeller, on `build_jeep.py` |
| `add_kwk40.py` | Its 7.5 cm KwK 40 L/43 and L/48 and their shell, in `items.sav` |
| `tiger_source.py`, `tiger_parts.py`, `tiger_tracks.py`, `tiger_paint.py`, `build_tiger_e.py` | The Tiger I: measures, parts, tracks, three paints with relief and highlights, and the finished tanks on the game's rigs with their wrecks, hit zones and shadows (`--tank africa`, `europe` or `winter`), on `build_panzer3.py` |
| `build_tiger.py` | The steps that all our tanks share: layout and texture, tracks, wheels, what the driver sees. The other scripts import it; it makes nothing by itself |
| `sdkfz222_source.py`, `sdkfz222_parts.py`, `sdkfz222_outside.py`, `sdkfz222_kit.py`, `sdkfz222_paint.py`, `build_sdkfz222.py` | The Sd.Kfz. 222: its plates as planes; hull, turret, guns and inside; wings, lamps, stowage and wheels; hinges, straps, cans and cloth; its paint with relief and highlights; and the finished car with rig, wreck, hit zones, shadow and shots (`--car europe`, `africa` or `grey`) |
| `insignia.py` | Unit signs as masks for the vehicles' paint: the Africa Corps' palm with its swastika, the signs of the 3rd and the 15th Panzer Division, tactical signs of tanks and artillery, and the patch under a sign. Only for historical vehicles, where a reference shows them |
| `mk17_source.py`, `mk17_paint.py`, `build_mk17.py` | The twin .50 of the PT boats: its shape for Sculta, its paint and the icy tub, and the gun with its two shots and shadow, on the PaK 40's scripts |
| `add_kwk38.py` | Its 2 cm KwK 38 and the magazine of 10 rounds, in `items.sav` |
| `pak40_source.py`, `pak40_paint.py`, `build_pak40.py` | The PaK 40: its shape for Sculta, its paint, and the finished gun with its shot and wreck |
| `lefh18_source.py`, `lefh18_paint.py`, `build_lefh18.py` | The leFH 18/40: its shape for Sculta, its green and its winter paint, and both guns with their shots, wrecks and shadows, on the PaK 40's scripts |
| `flak38_source.py`, `flak38_paint.py`, `build_flak38.py` | The 2 cm Flak 38: its shape for Sculta, its three paints, and the guns with their shots, wrecks and shadows, on the PaK 40's scripts |
| `flakvierling_source.py`, `build_flakvierling.py` | The 2 cm Flakvierling 38: its shape for Sculta, and the four guns, their shots, wrecks and shadows, on the Flak 38's scripts and with its paint |
| `flak88_source.py`, `flak88_paint.py`, `build_flak88.py` | The 8.8 cm Flak 36: its shape for Sculta, its four paints, and the gun as scenery and for a gunner with its shots, wrecks and shadows, on the Flak 38's scripts |
| `add_flak88.py` | Finishes the game's own item for it in an `items.sav`: flash, blast, scatter, speed and loading sound |
| `type92_source.py`, `type92_paint.py`, `build_type92.py` | The Japanese Type 92: its shape for Sculta, its paint, and the two guns with their shots, on the Breda's scripts |
| `tkvz37_source.py`, `tkvz37_paint.py`, `build_tkvz37.py` | The TK vz. 37 in a bunker's opening: its shape for Sculta, its paint, and the gun with a telescope or with iron sights, on the Breda's scripts |
| `add_mounted_mg34.py`, `add_carried_mg42.py` | Add those guns to the game's item tables, and place the MG 34 in a mission |
| `build_m1919_sight.py`, `build_bunker_sight.py`, `build_halftrack_mg42.py` | Changes to the game's own models: the Browning's front sight, the bunker gun's sight, a halftrack with an MG 42 |
| `build_shadows.py` | Shadow models |
| `new_body.py` | Puts a rebuilt body into a finished vehicle and leaves its guns, frames and places as they are |
| `own_shadow.py` | The shadow (`s<model>.6ds`) of a finished vehicle, from its simplest level |
| `config.py` | Where the scripts below find the unpacked game, Blender and Sculta |
| `cast.py`, `outline.py`, `solids.py` | Shapes for Sculta from the outlines of a photo |
| `bake_all.py`, `rig.py`, `mips.py` | Shapes and bakes of several guns at once; the finished files on the game's rig; smaller copies of large textures switched on |
| `own_clips.py`, `hand_fit.py`, `left_hand.py` | A gun's own copy of the game's first-person animations; the right and the left hand laid on it |
| `right_way.py` | The right hand's shortest way round a gun between grip, bolt and clip |
| `left_grip.py`, `new_thumb.py`, `sight_line.py` | Repairs in finished first-person clips: the left hand close round the fore-end and its way there, the right thumb out of the sights, peep sights on the aim |
| `bolt_hand.py` | Puts the right hand of a bolt-action rifle's finished clips on the handle's ball, as another rifle's hand has it |
| `under_plate.py` | Takes away the end of a stock that flickers through its butt plate |
| `woods.py` | The wood of every family of guns: its colour, wear, streaks and grain |
| `check_parts.py`, `bake_paint.sh` | Every faulty part of a Sculta text at once; bake and paint one gun |
| `hand_maps.py` | The normal and the specular map of a gun painted by `paint.py --maps` |
| `gun_maps.py` | Both for finished guns, on the layout of their models in `mods` |
| `natural.py`, `natural_left.py` | How the hands of the game's animations bend. Run both once: the two scripts above need their files, which are not in the repository |
| `grid.py`, `look_glb.py`, `close.py`, `count_parts.py` | A photo with its pixel numbers; a shape before its texture; close-ups with it; vertices of each part |
| `fmt_4ds.py`, `cut.py`, `pose.py`, `gun4ds.py` | Read, take apart and write models, for the new pistols, the arms and `mips.py` |
| `guns/`, `arms/` | The scripts of each gun, and of the first-person arms |

## The guns' scripts

Each folder in `guns` has the gun's shape and paint (`p08.py`), what builds the finished files (`build_p08.py`), and the hand that was fitted (`fingers_*.json`).

They look for the unpacked game in `unpacked` (`Models`, `Maps`) and write to `build/pack`, both in the repository's top folder, where git ignores them. `HD2_UNPACKED`,
`HD2_BUILD`, `BLENDER` and `SCULTA_EXE` in the environment give other places.

```
python tools/natural.py
python tools/bake_all.py n14
python tools/paint.py tools/guns/taisho14/nambu14.py tools/guns/taisho14/work/n14_fpv_maps.npz tools/guns/taisho14/work/n14_fpv.bmp
python tools/paint.py tools/guns/taisho14/nambu14.py tools/guns/taisho14/work/n14_world_maps.npz tools/guns/taisho14/work/n14_world.bmp
python tools/guns/taisho14/build_nambu.py
python tools/mips.py build/pack
```

Normal and specular maps for a gun whose `paint` fills `SHOWN` (`breda30`; `gammon82` and `hafthohlladung` with `--maps` of their build scripts), the carried one with `--specular-only` at the end:

```
python tools/paint.py tools/guns/breda30/breda30.py tools/guns/breda30/work/b30_fpv_maps.npz tools/guns/breda30/work/b30_fpv.bmp --maps tools/guns/breda30/work/b30_fpv_shown.npz
blender -b --factory-startup -t 4 -P tools/hand_maps.py -- <full path>/b30_fpv.npz <full path>/b30_fpv_shown.npz <full path>/W_BREDA30FPV
```

For finished guns whose `work` folder is gone, here the pistols, the submachine guns, the light machine guns, the rifles, the grenades, the knives, the launchers and the explosives; it makes the shapes, takes the layout from the models in `mods`, paints, compares the picture with the one in `mods` and writes the maps to `build/pack/Maps`. Another gun needs its line in `GUNS`:

```
python tools/gun_maps.py colt tok p08 p08sil no2 n14 web p38 b34 hp35 m35a
python tools/gun_maps.py mp40 th_m1a1 st_mk2 st_mk2s ppsh pps th_m1928 st_mk5 st_mk6s t100 b38 m38 m3g
python tools/gun_maps.py zb bar br_mk1 dp br_mk3 t99 fm
python tools/gun_maps.py k98_k98 k98_zf le_no4 le_no4t le_delisle sp_a1 sp_a1un mos ar_t38 ar_t97 mas
python tools/gun_maps.py gar cb_m1 g43 mp44 dri cb_m1a1 cb_m2 svt
python tools/gun_maps.py le_no5 le_smle sp_a3 sp_a4 mos_pu car car91 car91s
python tools/gun_maps.py mills36 mills36b no69 type97 sth24 srcm35 mk2 f1 m39egg f1fr rgd33 rgd33j
python tools/gun_maps.py kn_fs kn_ger bazooka pschreck pfaust smine tmine limpet clam dynamite bag
```

The guns with a `left.json` have a fitted left hand too; `<gun>_clips.py left fit` fits both again after the shape has changed. `thompson` and `sten` make several guns from one
script: `TH_VARIANT` (`m1a1`, `m1928`) and `ST_VARIANT` (`mk2`, `mk2s`, `mk5`, `mk6s`) in the environment choose one for `paint.py`. So do `K98_VARIANT`, `LE_VARIANT`, `SP_VARIANT`, `MOS_VARIANT`, `AR_VARIANT`, `CB_VARIANT`, `BREN_VARIANT`, `CAR_VARIANT` (`m38`, `amigues`, `m91`, `m91sn`) and `KNIFE`, and for grenades, explosives and launchers `MILLS_VARIANT`, `GREN_VARIANT`, `GREN2_VARIANT` (`f1fr`, `rgd33`, `rgd33j`), `EXPL_VARIANT` and `LAUNCH_VARIANT`; the names are in `bake_all.py`.
The build scripts of the last three paint too: after `bake_all.py mk2 f1` comes `build_new_grenades.py mk2 f1 --paint-only`, after `bake_all.py clam` only `build_explosives.py clam`.

The `holds.json` and `way.json` of the rifles are where the left hand holds them, and how the right one gets round the stock. `japan/borrow.py` lays a finished hand of one gun on another.
`breda30` has the way for a gun whose reload is like no other's: `breda30_solid.py` (in Blender) measures the gun's parts, `breda30_hands.py` closes the hands round them, `breda30_clips.py` writes
every animation from a few holds and curves, `breda30_check.py` looks how deep the hands lie in the gun, and `breda30_sound.py` lays the reload's sound on its moments.
`gammon82` uses that way for a grenade: `build_gammon82.py` makes everything, `--hands` lays the hands anew, and `gammon82_picture.py` draws the inventory picture. `add_gammon82.py` in `tools` puts it into the original game's tables.
`hafthohlladung` does the same for a charge that is placed by hand, with `build_hafthohlladung.py`, `hafthohlladung_picture.py` and `add_hafthohlladung.py`.

The M1911A1, TT-33 and P08 do all of it in their build script. `close.py` and the pictures of the arms need `fastnoise/raster.dll`, which `fastnoise/build.sh` makes with clang. The other
library there makes `paint.py` many times faster, with the same result.
