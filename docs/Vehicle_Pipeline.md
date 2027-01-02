# Making vehicles

How to change a vehicle of the game, or add one, from a modelling tool (Sculta, Blender or another that writes `.glb`) to the game. Modelling, textures and the way
into a `.4ds` are the same as for a weapon and are described in [Making weapons](Weapon_Pipeline.md). This guide has what is different about a vehicle.

| | What is new | What stays |
|---|---|---|
| **V1: a gun** | the gun's frames in the vehicle's model, and in its wreck, hit zones and shadow | everything else: [A gun on a vehicle](Weapon_Pipeline.md#a-gun-on-a-vehicle) |
| **V2: new meshes** | the meshes and textures of a vehicle of the game | its frames, name, driving, and every mission it is in |
| **V3: a new vehicle** | a model under a name of its own, with companions of its own | the kinds of frames and their names; the driving values, taken from a similar vehicle and changed where they do not fit; a mission has to place it |

The rule is the weapons': **the rig comes from a vehicle of the game, only the meshes are new.** Only V3 can write a rig of its own, and then every frame has to be one that the game knows. Seats, wheels, collision, smoke, lamps and cameras are frames
with fixed names, and a vehicle without some of them is no vehicle for the game.

V1 is tried: `tools/build_m1919.py` and `tools/build_m2hb.py` did it on two Jeeps. So is V2, on the US Jeep, the Citroën 11, the Tigers and the Panzer IIIs ([Example](#example-the-us-jeep)).
V3 was done once, for the [Sd.Kfz. 222](#example-the-sdkfz-222-a-new-vehicle). What is here about the frames comes from the code of OpenHD2_game (`src/game/vehicle_*.cpp`, `src/game/car_*.cpp`) and from measuring 35 of the game's vehicles, each with its companions.

- [The files](#the-files)
- [Limits](#limits)
- [The steps](#the-steps)
- [Example: the US Jeep](#example-the-us-jeep)
- [Example: the Citroën 11, a closed car](#example-the-citroën-11-a-closed-car)
- [Example: the Sd.Kfz. 222, a new vehicle](#example-the-sdkfz-222-a-new-vehicle)
- [Example: the Tigers, on tracks](#example-the-tigers-on-tracks), and what the [Panzer III](#a-second-tank-the-panzer-iii) and its [later version](#a-later-version-of-a-tank-the-panzer-iii-ausf-j) added
- [The frames](#the-frames)
- [Hit zones](#hit-zones), [how much armour](#how-much-armour)
- [The wreck](#the-wreck)
- [The shadow](#the-shadow)
- [Driving values](#driving-values)
- [Placing it in a mission](#placing-it-in-a-mission)
- [Testing in the game](#testing-in-the-game)
- [What is not known yet](#what-is-not-known-yet)

## The files

For a vehicle `la_x`:

| File | What | Without it |
|---|---|---|
| `la_x.4ds` | the vehicle | |
| `DMla_x.4ds` | the hit zones, never drawn | the original crashes when the mission starts; in OpenHD2 nothing can hurt the vehicle |
| `cla_x.4ds` | the wreck's meshes | the original crashes when it blows up; OpenHD2 leaves it looking whole |
| `sla_x.6ds` | the shadow | no shadow (most of the game's vehicles have none) |
| `la_x_fSS_BB.5DS` | the shot of the gun at seat SS, barrel BB | the gun does not move |

**Take the files that the game loads.** A vehicle can be in more than one archive, and the last one wins (`Patch.dta` changes files of most vehicles).
`SabreSquadron.dta` has `la_opelAfK_duo`, which was not among the 35.

## Limits

| Whole vehicle, nearest level | The game's own | Suggested |
|---|---|---|
| Car | 2,200 to 3,000 vertices | up to 40,000 |
| Lorry, half-track | 3,000 to 5,200 | up to 50,000 |
| Tank | 3,200 to 6,600 | up to 60,000 |
| Each large gun on it | 2,700 to 2,900 (SAS Jeep, Opel with flak) | as a [mounted gun](Weapon_Pipeline.md#limits): up to 25,000, 30,000 at most |
| Wreck | 1,700 to 5,300 | up to 8,000 without its guns |
| Hit zones | 100 to 350 | the same: boxes |

- The suggestions are ours, not the engine's. Heavier has worked: the game's SAS Jeep with two new guns had 59,700 vertices, 9,000 of them the Jeep's; with our body it has 90,000. Our US Jeep has 32,900,
  9,300 of them its five wheels, and our first Citroën had 38,600. Built again, the Citroën has 144,000, the Sd.Kfz. 222s and Tigers 110,000 to 128,000, and they run well. But a mission can have ten
  vehicles, so spend the vertices where the driver and passengers look (dashboard, steering wheel, bonnet, windscreen frame) and on the outline: wheels, wings, bows.
- One level of one mesh can have at most 65,535 vertices.
- **Levels.** The game's have three or four. Cars change at about 8 to 16 m and 16 to 33 m, lorries at 15 to 25, 40 to 50 and 70 m, tanks at 11 to 16, 22 to 35 and 34 to 45 m. With a fine
  nearest level make the second about a third of it, then an eighth and a twentieth. The file holds the distance squared, and 0 for the last level.
- Every part has levels of its own. Give neighbouring parts the same distances, or gaps show between them. Thin parts (bows, rods, mirrors) tear when they are
  decimated: use simple rods and hulls for them.
- **Textures:** the game's have 22 to 35 for each vehicle, mostly 64×64 to 256×256. Fewer and larger is better for us: one of 2048×2048 for the body, one for wheels and chassis, one of
  1024×1024 for the inside, a small one for the far levels, and one with holes or glass. Mean brightness of the game's: 0.23, most between 0.13 and 0.44. As for the weapons, light and dirt are
  painted in. Glass and lamps' glow have an opacity map (`alpha_map`); no vehicle uses the material's own opacity.
- **Normal and specular maps** work in OpenHD2 as for the weapons, and [the same rules](Weapon_Pipeline.md#normal-and-specular-maps) hold: an option that is off by default, two `.dds` files beside the picture, a picture that looks right without
  them. The [Bedford](#within-the-limits-and-with-surface-maps-the-bedford-oyd) was the first vehicle of ours with them. What is different here:
  - **They go by the picture's name, so each paint needs its own.** The four of `mods/Flak36` have nine or so pictures each: the same normal map is there three times, on the disk and, for paints that meet in a mission, on the graphics card (git keeps equal files once).
    A picture that all paints share, such as the wheels', needs one.
  - **Begin with the body's nearest texture,** where rivets, welds, hinges and louvres are seen up close, then the inside of an open car. Leave out the far levels and the wreck.
  - **Paint is dull, bare metal is not.** Keep the body's highlight weak, dust and whitewash weaker still, and leave the shine to worn edges, tools and tracks.
  - **A finished vehicle can get them later, and its models and pictures stay as they are.** `--repaint` takes the layout from `work_*/*.blend` of its last build, so keep that folder. Let `painted` take `keep` and end in `tiger_paint.shining`, set `SURFACE` (`build_panther.py`), and compare
    the pictures that come out with the released ones: byte for byte the same, or the maps do not belong to them. Drawn anew, a layout seldom comes out the same.
    Where no `.blend` is left, lay the vehicle out again from the kept `.glb` files, not from Sculta's text, and compare the new `.npy` with the old one: the 222's came out the same to the last bit.
  - **Give relief by the angle it makes, not by its real depth.** A texel is 4 to 6 mm on a tank's plates: paint chips of 0.3 mm tilted nothing there, and the desert Tiger's hull was as flat as without maps. Three degrees for rolled plate, five for chips, more for
    cast parts. What is painted as a wave of light and dark, such as Zimmerit, needs as its relief the wave whose *slope* that light is, or its ridges are lit from below.
    Pressed wheels stay smooth: with the plates' unevenness the Panther's looked dimpled (`skin` in `shining`).
    Where a layout is stretched, relief turns into streaks. Lay that part out anew (`sheets` in `build_sdkfz222.py`, for the front wings): only the part's layout and the
    picture change, not its shape.
    Thin sheet has little relief of its own: a car needs edges that are not knife sharp, seams, mud and the tyres' rings (`deeper` in `jeep_paint.py`).
    Without a kept layout the whole near stage can run again. The Jeeps' came out identical, but compare.
  - **With three paints, a specular map of half the size** (`j.SMALLER`) takes a third off the whole, as the big guns have it.
- A new name should have **as many letters as the donor's** at first. Then a mission's files can be changed with nothing else moving, by any tool.

## The steps

### 1. Choose the donor

For V2 it is the vehicle itself. For V3 take the one with the same **number of wheels, seats and guns** and about the same size: a new axle or seat is possible, but it touches the
model, the hit zones and the driving values together.

```
python tools/dump4ds.py la_jeepuvj.4ds --mtl
python tools/vehicle_check.py la_jeepuvj.4ds
python tools/render4ds.py la_jeepuvj.4ds out.png --views side,top
```

The second one says how large the `CENTRE` box and the wheels are, who sits where, what dents, and which parts the wreck has no mesh for.

**List every part of the donor and what it is, before you model.** Many have no telling name: in the Jeep `telo` is the body and `Object03` the bonnet. A part that is
forgotten is a hole in the vehicle.

### 2. Model it

- True scale in metres, +X right, +Y up, +Z ahead; the wheels stand on the height the donor's stand on (y 0 for the Jeep).
- **Fit the shape to the donor's frames:** wheels, seats, steering wheel, floor and the edge of the doors. Crew and passengers use the game's poses and do not follow a new seat's shape.
  In V3 move the frames afterwards; the poses stay as they are.
- One object for each part that moves, dents or falls off ([The frames](#the-frames)); everything else joined by material.
- **The inside is seen from 0.5 m** by driver and passengers in first person. It is the same model, nearest level: there is no first-person model of a vehicle.
- Sheet metal needs two sides where it is seen from both. The engine draws no back faces, and nothing nearer to the eye than 0.1 m.
- A part that dents needs vertices to dent: a flat bonnet of four corners only tilts. Give body panels a grid of 5 to 10 cm.
- No models or textures from other games. Photographs, drawings and measurements are what we work from.

### 3. Put the meshes on the donor's rig

As for a weapon ([step 4 there](Weapon_Pipeline.md#4-put-the-meshes-on-the-donors-rig)), with a script:

- **Do not remove, rename or reorder the donor's frames; append new ones.** Parents are numbers. An old part that is not needed gets a tiny mesh, or one of the new parts.
- A mesh is in the space of its own frame. A part under a wheel, a door or the steering wheel has to be moved by the inverse of that frame's place.
- **No name twice.** The wreck and the shots find frames by name, in the whole model.
- Keep the properties (`[DEFORM ...]`, `matid`, `SEAT`, `[..]`) of a part that keeps its role, and give a new part some.

### 4. Make the companions

[Hit zones](#hit-zones), [the wreck](#the-wreck) and [the shadow](#the-shadow). In V2 the donor's zones and shadow still fit when the outline does. The wreck never does: it
would show the old vehicle's burnt parts.

### 5. Check

```
python tools/vehicle_check.py la_new.4ds --like la_donor.4ds --maps MY_MAPS GAME_MAPS
```

It has no ERROR for any of the 35 vehicles of the game, so an ERROR is one of ours. With `--like` it names each dummy that has moved, other wheels and properties, and missing
parts. In V2 that list has to be empty, except for what you meant to change. Then draw all levels from all sides (`tools/render4ds.py`), the wreck too, and the vehicle beside its donor.

### 6. Try it

[Placing it in a mission](#placing-it-in-a-mission) and [Testing in the game](#testing-in-the-game).

## Example: the US Jeep

`tools/build_jeep.py` makes `mods/US_Jeep` from two scripts for Sculta, `source_models/JeepMB.sculta` and `JeepMB_moving.sculta`. What it taught:

- **Name each part `<frame>__<part>`** (`telo__dash`, `Box09__wipers`). The script then needs no other list to join the parts and put them on their frames.
- **One source for all levels.** A number `L` at the top of the source sets sides and rows, and a table (`LAST`) says up to which level a small part is drawn. That is cleaner
  than decimating. The levels came out at 32,900, 15,800, 8,500 and 4,600 vertices.
- **A wheel counts five times.** Its first version took 22,000 of 51,500 vertices. Most were not shape but seams: a vertex is written once for each normal and each place in the texture.
  Tyre lugs without sharp edges and laid out in one piece, and rims unrolled by hand, took it from 4,400 to 1,900 with nearly the same look. Count the vertices by part (`JEEP_COUNT=1`).
- **Do not save on what dents.** Rows in the middle of a flat side look wasted, but without them it cannot dent.
- **Take away the faces that nobody sees**, but only those hidden by parts of the same frame: a wing falls off and shows what was behind it.
- **Moving parts are painted at a distance from the body**, or its shade is baked onto a wheel that turns.
- **Floors, firewall and wheel boxes stay in every level.** Without them one sees through the vehicle from 45 m. **Look straight down once:** two holes behind the front seats
  showed in no other view.
- The far levels' grille is a plate, with slots and lamps painted where the near one has openings. Lettering stays readable in a small texture when it is painted at twice the size.
- **Brightness:** compare with the game's vehicle in the same picture. The mean of all vehicles' textures (0.23) made the Jeep clearly lighter than the game's; it is now 0.19 for the body.
- The wreck is the second level with its corners pushed about, in the vehicle's own frames, without cushions and glass. The game's wrecks can have frames in frames too.
- The body, the far levels and the wreck do not depend on each other: `--stage near`, `far` and `wreck` can run at the same time, then `--stage model`. `--draft` halves the textures.
- **A gun moves onto the new body by itself** when its script reads the new model in place of the game's (`tools/build_m2hb.py`), because the frames are the same. What can differ is
  what the gun and the crew touch: we compared the floor below the mount, the seats, and the gun over its whole swing, with the vehicle and with its wreck.

## Example: the Citroën 11, a closed car

`tools/build_citroen.py` makes `mods/Citroen_11`. A car with round sheet metal, doors that open and windows that break needs more than the Jeep's flat sides:

- **Make the body as one skin** through cross-sections taken from photos and side views (`BODY` in `tools/citroen_source.py`), and cut doors, windows and wheel arches out of it. A door is the same
  skin inside its outline, so it fits at every level. Two pieces modelled one by one never do.
- **Give the cut pieces the skin's own normals**, read from a fine version of it. Otherwise every triangle that a cut leaves shows in the light.
- **Join the points that lie closer than 5 mm after cutting** (16 mm at the last level), and lay each sheet out in one piece. With somewhat coarser grids that took the car from
  49,700 to 38,600 vertices, and it put right wings whose texture had come out wrong.
- **Put a lip behind each door's edge.** A gap of 3 mm shows as a white line from the driver's seat. Keep door and lining thin where the roof bends inwards: a door 38 mm thick came through the lining there.
- **Paint worn edges only where the light breaks.** A search for edges by angle alone also finds the cuts' triangles and draws scratches across smooth wings.
- **The closed cabin gets almost no light in the bake.** Lift it, or the lining turns black.
- **Look at the car with its doors open, and with a crew in it and one side taken away:** heads against the roof, hands on the steering wheel, backs on the seats.
- **Check the year.** Many photos show cars of the fifties. Before the war the car had flaps instead of louvres in the bonnet, the spare wheel outside and no boot, and yellow lamps from 1937.
- The panes keep the game's glass and need no levels.

**The second time, with 144,000 vertices**

- **Spend them on what the light runs along:** a finer skin with rolled edges on the wings, round bumper blades and handles, pleated seats, piping round the doors. The outline hardly changed.
- **Doors meet the body at every level, but the gap between them does not have to.** Near it is 3 mm. Far away it showed as a line of daylight, so there the door overlaps its opening by 2 to 3 mm.
- **Look at each far level by itself, from both sides.** A lamp without its glass, a bumper's dark end or a missing grille frame is easy to miss from 30 m, and then it jumps when the level changes.
- **The step that removes hidden faces needs exceptions.** Strips that close a gap (`telo__seams`, the lip behind the doors) are seen only through that gap, and without them light lines came back. `whole` in
  `seen_only` keeps them. For thin sheets, `one_side` takes the side away that nothing sees; too strict a limit left scraps along the roof lining.
- **The axles in the file stand where the game puts them,** `AXIS00` and `AXIS01` at the right wheels. Then pictures show what the game will.

## Example: the Sd.Kfz. 222, a new vehicle

`tools/build_sdkfz222.py` makes `mods/SdKfz_222`: a light armoured car that the game does not have, for Europe, for Africa and in grey (`--car`), with an open turret, a 2 cm gun, a machine gun
and three people who are all seen.

**The shape**

- **Armour is planes, so describe it by planes.** `tools/sdkfz222_source.py` has one plane for each plate and gets every corner from three of them. Plates then meet by themselves, at every
  level, and a visor or a door is drawn in its plate's own flat coordinates.
- **Measure the planes from photos.** With the wheelbase, track and wheels known, a few photos marked at the same corners give the cameras and the corners together. We had no drawing. A wartime
  report's plate angles, looked up afterwards, agreed within one to four degrees.
- **Do not unite plates that only touch along an edge.** The union fails or leaves slivers. Export each plate as a closed piece of its own, and let the step that takes hidden faces away clean up.
- **Plates need the normals of their own faces.** Joining rounds every edge below 38 degrees, and most of this car's are: it looked inflated. `flat_normals` gives each face its own.

**The second time, with 120,000 vertices**

- **One shape, three cars.** What differs is what lies on them (net, tarpaulin, rope, cans, covers): `kind` chooses it in `sdkfz222_outside.py`. The rest is the same mesh, so one check covers three.
- **Cloth is a skin through rings of points** (`skin` in `sdkfz222_kit.py`): the roll, the case bag and the spare wheel's cover. Sweeps and unions of soft shapes cut themselves.
- **Pack a texture's islands twice.** Blender's margin "scaled" is measured before the islands are made smaller, so a first packing used 7 to 26 percent of the picture. The second one, on the islands'
  final size, used 63 to 75.
- **Smooth normals make a tread block look like a pebble.** Small blocks need sharp edges, although that doubles their vertices.
- **A half axle's `[x y z]` points inwards, to the hull, for a plus x,** on both sides: the game mirrors it for `AXISR`. With `[-6 -9]` the arms went to 6 cm outside the wheel's middle and came through its disc;
  `[6 -9]` ends them behind it. The file alone does not show it: `catalog_render.py` now places half axles as the game does.
- **The shadow is a file of its own, for any vehicle:** `python tools/own_shadow.py la_x.4ds --out DIR` writes `sla_x.6ds` from the simplest level of each part.

**The rig**

- **It is a table in the script** (`rig`), place by place in the model's own metres; the script turns them into places below the parent. That was less work than moving a donor's 90
  frames, and the donor's old parts do not stay behind. Only the file's pattern (version, material flags) comes from the Puma.
- **A gun inside another gun's turret works:** `HORT02 > HORT01 > VERT01 > BARREL01_00`. The game turns a gun by the difference between where it points and where it should.
- **But the order of the frames matters then.** The game looks for `CAMERAFPV..`, `SHDUM..` and the like in a frame's children **from the last one in the file to the first**, and goes down into each before the
  next. The gunner's `VERT02`, with his cameras, has to come after `HORT01` with the loader's, or the gunner looks through the loader's eyes.
- **A coaxial gun needs a seat of its own.** A seat fires `BARREL<seat>_00`, and more barrels of one seat fire in turn with the same item. So the loader has the machine gun.
- In the original game only one seated gunner can hold his gun. The one at the cannon does (`SEAT18`, with `LWS` and `RWS` on the hand wheels). The other is `SEAT8`, and his hands lie in his lap there; in OpenHD2 he
  holds it by `LWS01` and `RWS01`.
- **Try the crew before the details.** The driver's knees and the gunners' feet met in a hull 1.2 m wide inside, and the driver's seat moved twice.
- **The driver's camera goes to the slit, not to his eyes.** From where his head is, the visor is a letter box; 25 cm further ahead he sees the road.
- **Turn the gun around once by numbers:** for each point of the hull its distance from the turret's axis and its height, against the barrel's underside at the lowest aim. It found the raised visor covers,
  and the limit became 5 degrees.
- **Then try each gun at the corners of its limits against everything near it, the other gun too.** Two guns that move by themselves meet where one mount in reality held both: the raised machine gun's grip went
  through the cannon's magazine, which no picture had shown. It sits 75 mm further out now, straight ahead of the loader, and turns 5 degrees instead of 10.
  **Again after each change of place, and between the corners too:** moved ahead for the camera, its charging handle met the magazine from 2 degrees on, at 0 to 20 degrees up and not at 45.
- **The opening below a turret is a circle around its axis,** smaller than the distance from the axis to the turret's nearest side (71 cm here, so 64). Our first one had the turret's own outline: right
  while it looked ahead, a hole beside it once it turned. The same goes for its **shadow in the deck's paint**, which is baked with the turret ahead: `turning` in the paint script makes it round.
- **Nothing nearer than 0.1 m to a camera is drawn.** A gun that reaches past the gunner's eye is cut open there, and he looks into it; Blender shows this only with the same limit
  (`clip_start`). The camera belongs 0.1 m behind the whole gun, recoil included, at every elevation. `vehicle_check.py` names what a camera cuts. The end of the gun is then what he sees best: ours got a cap.
- **Take the armour from the material's thickness, not by feeling.** The first car had 15 and 16 everywhere, 40 to 80 mm for the game, and no machine gun could ever hurt it. See
  [How much armour](#how-much-armour).
- **`CARDUM` throws the cases along its own y axis.** Unturned, that is up. For a gun that drops them, turn it over: rotation (0, 0, 1, 0), as in the game's Bren.
- **One wrong material number, and the game refuses the whole file,** without a word that a player would see. The boxes of our crew had material 3 in a hit model with 2: no hit model, so nothing could
  destroy the car, whatever its armour. The shots worked out by numbers had shown nothing of it, because our own script read the file less strictly than the game does. `vehicle_check.py` now looks for this in
  hit model, wreck and shadow too, and `armour_check.py` stops at it.
- Hit zones, shadow and collision boxes come from the same planes as the model, so they fit without measuring again.

**The rest**

- A gun with a magazine of its own is two items: `tools/add_kwk38.py` copies the 2 cm Flak 38 and gives it one of 10 rounds. **Look for a free number in the game's own table and in the
  mods' tables:** what is free in one can be the Type 92's ammunition in the other.
- Blender's quick pictures can have errors, more so when several are made at the same time: a wreck once came out half transparent, and single faces turned yellow-green. **Draw the same file again:** an error of the
  model stays where it is, one of the picture moves or goes.
- **Look at what comes along with a material taken from another file.** The first material of the game's `la_puma` has an opacity map, and one that the game itself lacks (`LA_S10OP.BMP`). Copied for our paint, it
  made the whole car and its wreck see-through surfaces for the engine, which blends and sorts them like glass. Blender's pictures show nothing of it. The solid paint is flag 0x00840001 without a map;
  `vehicle_check.py` warns when more than half of a vehicle or wreck is drawn as see-through, and a warning about a texture you do not know is worth following up.

## Example: the Tigers, on tracks

`tools/build_tiger_e.py` makes `mods/Tiger_I`: new meshes for the game's three Tigers (`--tank africa`, `europe`, `winter`), one early and two of the middle series, from one set of measures
(`tiger_source.py`). `--stage` builds the hull, the turret, the running gear, the far levels and the wreck separately, so that they can run at the same time, and `--repaint` keeps the layouts of the last run.

- **The turret sat half a metre too far back** on the game's Tiger. Moving a turret means moving its seat (`SEAT02`, and the commander's `SEAT03`) in the model **and in the hit zones and the shadow**, or shots
  at the front of the turret pass through it. In the hit model the game gives `HORT` and `VERT` only the turn of the visible ones, never their place.
  `armour_check.py` has to say the same before and after.
- **The wheels' radius is half the height of their mesh,** and driving hangs on it. A sprocket with other teeth than the game's changes it. `specks` adds a few triangles without area at the old mesh's limits.
- **Keep the number of axles.** The real tank's eighth road wheel has none in the game's rig, so it is part of the hull and stands still.
- **The track is a belt with rows where the game wants them** (`tiger_tracks.py`): one under each road wheel, exactly at its middle. Of the vertices within 5 cm of a wheel's middle, along the
  vehicle and below it, the **highest** is laid against the wheel's bottom, and the others keep their distance to it. So the inner face lies just below the wheel and the outer below that.
  Between the wheels nothing follows, so keep all else out of these 10 cm. The outer face leans into them where the track rises, and guide horns do too. A sprocket's and an idler's size is
  often not that of the track round them: there only a speck stands in the 10 cm.
- **Model the track round the wheels as they hang in the game, not as they are in the model.** Standing on its springs, the Tiger's road wheels are 3 to 9 cm lower with the soft values and 15 to
  17 cm with the hard ones; sprocket and idler, off the ground, always hang at the end of their travel (5 cm). What does not follow a wheel stays where it was modelled. Our first track had a kink
  beside each wheel and stood off the sprocket; no picture of the model showed it. `DROP` in `tiger_source.py` has the middle of both. Look at the model with the wheels moved down and the
  track's rows moved as the game does it.
- **Close the belt, and fill what stands out of it.** Links with gaps are a second material with a colour key (flags 0x30048001: colour 0 of the palette is see-through, and both sides are drawn).
  Only what stands out of the track may have it, the bars and the guide horns; outer face, inner face and both edges are solid. A bar is no body, as nothing of a link can be mesh, but a stack of
  sheets with the same holes: seven layers over one another and 21 sheets across. With the ends alone, or with layers that face outwards only, one sees the ground through the bars from the inside of
  the loop, at sprocket and idler. Both of our first versions had that. Measured against bars that are real boxes, from 36 places, up to 62% of the bars was missing before, and at most 1% is now.
  6,400 vertices for a side.
- **Look at a track from the inside of its loop too:** stand beside the middle of the tank and look towards the sprocket, then towards the idler.
- **One metre of road is 1.0 of u,** growing towards the front along the ground. A whole number of links has to fit into the texture, and into the ribbon's length, or there is a seam.
- **First-person parts can stay the game's** (`VIEW##` and what hangs below). But try each seat's view with them: a cupola higher than the old one shows its lid below the commander's slit. Eye and slit go up together.
- **The driver looks through his own armour.** Behind a tank's slit the hull must have no face turned towards the eye: neither the back of the plate nor that of the visor before it. The game draws a
  face from its front only, so the outside is no hindrance. `see_through` in `build_tiger.py` takes them out. In Blender the slit's glass (`LA_P20`, `LA_P21`) is opaque and hides the mistake: make it
  clear for these pictures.
- **Far levels need the outline, not the parts.** Between sprocket and first road wheel one sees through a tank, and a level without the inner wheels has a bright hole there.

The Tigers were built twice, the second time with 110,000 to 120,000 vertices near instead of 45,000. `build_tiger.py` made the first ones and now has only the steps that all tanks share.

- **Two faces in one plane flicker (Z-fighting).** The first Tigers had it above the tow ropes, where the side plate's top and the roof lay at the same height. No still picture shows it. Look for pairs of faces that face the
  same way, less than a millimetre apart and overlapping, at every level: a level can have it where the others do not. End one plate below the other, or let it stand 2 mm out, more at the far levels.
- **Many small vanes waste a texture.** Laid out plane by plane, the engine's gratings alone made thousands of islands, and only a quarter of the hull's texture was used. `face_on` lays vanes out as one picture seen from above.
- **Lay a bent wall out along its bend.** The turret's side in single planes smeared the number across them. `unrolled` in `build_tiger_e.py` puts it in one strip round the turret's axis.
- **More detail means more to bump into.** Turn the turret once round again after each new part on the deck: the aerial's foot and the hoses' ends both stood in the storage bin's way.

### A second tank: the Panzer III

`tools/build_panzer3.py` makes `mods/Panzer_III_E` with the Tiger's steps: it sets up `build_tiger.py` and `tiger_tracks.py` for its own parts, belt and texture, and writes only what differs.

- **Find out which model the game means before measuring.** Its guns say more than its shape: item 51 is a 3.7 cm KwK 36, so the tank is an early one. Of these, six road wheels make it an Ausf. E or F.
- **Wheels can get their real size and place** if their holders (`DWHL##`, `DWHR##`) go up by as much as the radius grows: then the tank stands as high as before. Speed and gears follow the largest wheel, here the sprocket, and that
  one kept its size. The two sides need not be alike, so the belt is made for each side.
- **A small wheel needs coarse steps in the belt round it.** With the Tiger's 9 degrees, two rows would lie within 5 cm of the middle of a wheel of 52 cm.
- **One paint more than the game has is a new vehicle:** the winter tank is the grey one's rig under another name, with wreck, hit zones, shadow and shots (`_f01_00`, `_f02_00`) of its own.
- **No plain boxes for parts that people stand beside.** The first version had blocks for the stops of the wheels' arms and for the doors' hinges, and they were the first thing to be noticed. A bracket
  is two plates, a bottom and a rubber block; a hinge is a tube in seven pieces with three straps. All of them together are 7,000 vertices in the nearest level. The wreck, made from the second one, needs them too, simpler.
- **`see_through` takes away only what is as near as the plate** (`reach`). Without a limit it also took the back of the headlamp, which people see who stand on the deck.
- **Made again with the later version's tools.** The first Ausf. E had 41,500 vertices. The second one has nearly all of the 60,000, from photographs of an early tank, and takes what the two versions have in common (road wheels, roof, hinges, lids,
  tools) from `panzer3j_parts.py` and the paint from `panzer3j_paint.py` with a table of its own (`TANK`: shape, bolts, joints, openings, crosses, numbers). After every change there the later tank's parts were compared line by line with those before.
- **Where the track comes through the fender, look at the axle first.** The game's sprocket stands 10 cm higher than the real one, and the first belt came up through the sheet in front. In the photographs the sprocket is lower than the
  last return roller by far: lowering its axle (`DRIVE`) put the belt below the fender. Its size, which sets speed and gears, stayed.
- **The wreck within 8,000 vertices** is its second level with the wheels, the cupola and the mantlet of the first, these with fewer sides (`CLOSE`, `lighter`). Its tracks' bars are painted only, and the living track has the vertices that the
  game moves at the front of its second part (`first` in `panzer3_tracks.py`), so that the wreck's can leave out the others.
- **The shadow can come from the model:** the farthest level's meshes, each under its frame's name, and a plain belt make a `.6ds` of 60 KB (`shadow` in `build_panzer3.py`).
- **Blender's packing by outlines (`CONCAVE`) sometimes takes minutes** for the same parts that took seconds before. `j.PACK = 'CONVEX'` does not, for a few percent of the texture.

### Wrecks that stand in a mission: the Panzer III of Africa 2

`tools/build_panzer3_wreck.py` makes `mods/Panzer_III_Wreck` from the Ausf. E's parts. Such a wreck is no vehicle but scenery, and its turret is a static gun ([Weapon_Pipeline.md](Weapon_Pipeline.md)).

- **Look up every place of the model in all missions first.** Missions hide or move single pieces of it by their names (chunk `0x4033` hides), so a piece keeps its name and its place: what is called `STRIPL02` has to be the thrown track.
- **What one walks on and shoots at is in the mission's `tree.klz`,** not in the model. The outlines have to stay close to the old ones.
- **Something else may stand on it.** On Africa 2 an MG 42 fires over the cupola of the lying turret: put it into the pictures too.
- **Light maps in a `scene2.bin` belong to the old meshes.** The engine leaves them out where the number of levels differs from the mesh's, and lights it normally. The game's have two or three levels, ours four.
- **Bent sheet needs edges to bend at.** Cut it across first, finer where it bends more, and check with rays that its two sides do not cross: where they do, it is black.
- **Build it again when its tank is built again.** The wreck takes the tank's parts by their names, so a new tank gives it new ones to bend, burn or leave out. Go through the lists (`LOST`, `GONE`, `ROOM` in `panzer3_wreck.py`) first.
- **A turret as a gun stands where `SEAT00` puts it.** Eye, barrel and sight moved ahead together by 36 cm, so what the gunner sees stayed the same. Look from the seat all round, with the hull in the picture.

### A later version of a tank: the Panzer III Ausf. J

`tools/build_panzer3j.py` makes `mods/Panzer_III_J`: `build_panzer3.py` with other parts, belt, paint, places and hit zones. It has nearly all of the 60,000 vertices.

- **Take the measures out of photographs.** Three good ones of tanks of the same version are enough: the places of known things (wheels, whose size and distance are in every book) give each camera, and then a point seen in two pictures
  has its place in the tank. The mean error was 3 to 4 pixels of 3,840. A turret that is turned, or a tank put together from two versions, spoils it.
- **Then look through the same cameras.** The model beside the photograph from the same place shows at once what is too long, too high or missing.
- **Count the vertices the game gets, not the source's.** A vertex is stored once for each normal and each place in the texture it has. The first version had 109,000, and most of what was too much was not detail:
  - *Bolts:* 42 vertices each, and 13 when they share their normals (`ROUND`) and have one flat piece of the texture (`face_on`).
  - *Edges:* with `SHARP` at 61 degrees instead of 38, bevels and round things of ten sides or less share their normals. Plates have to stay flat, so they are in `FLAT`.
  - *Seams:* wheels, cupola and caps as one round piece (`dome`), rods and brackets seen from one side (`face_on`).
  - *A road wheel is there twelve times.* What its inner discs hide is worth more elsewhere.
- **Every face needs some room in the texture.** A face seen exactly from its edge has none, and Blender's packing then asks for 100 GB and stops. `face_on` draws what lies deeper a little wider.
- **Big plates get a layout by their planes** (`planes`). Sculta's `unwrap` with a wide angle puts several into one piece and stretches them, which shows as stripes in the paint.
- **Look straight from the side at every part that moves.** The mantlet's shield hung free in front of the turret with daylight behind it, which showed in the game but not in the pictures from ahead. The inner mantlet (`Celo_veze01__inner`)
  belongs to the gun and reaches from inside the turret to the shield, so it stays closed from the lowest to the highest elevation (`down` and `up` in the barrel's parameters). Look at all of them, on every level.
- **A higher hull moves more than itself:** the turret with guns and cameras, the driver's eye, the bow gun, the exhausts and the hit zones (`rebuilt` and `zones`). `CENTRE`, `BODYCOLB`, `SPECCOLL` and the wheels' heights stay, so it drives as before.
- **Should it take another tank's place, it needs that tank's gun item.** The Ausf. J has the game's tank gun (51) like the Ausf. E, so it can stand in for it in any mission: the shells a mission puts in the tank (214) fit, and no table changes.
  The first version had guns of its own. Then a mission needs other shells too, and a player another table:
- **Another gun is another item.** `tools/add_kwk5cm.py` copies the game's tank gun (51) twice, with a hit and a speed for the short and for the long 5 cm gun, and its shell once. The number goes into `itemid` of the barrel (`rebuilt`).
  The shell has to be below 256, where the mods have used up what the game leaves free: 207 is a flamethrower's tank in the game's own table, which no gun shoots and none of its missions holds (all `items.dat` were searched).
  A vehicle placed from another one's place in a mission keeps that one's shells: change them in `items.dat`, or it has only the one shell its gun starts with.

### A vehicle the game has none of: the Panzer IV Ausf. G

`tools/build_panzer4g.py` makes `mods/Panzer_IV_G` on the frames of the game's Panzer III, by the Ausf. J's steps. There are four tanks: grey, desert, winter, and a late one with plates round hull and turret.

- **More wheels are more frames, and more driving values.** The tank has eight road wheels on each side, not six. `rebuilt` copies `DWHL06`/`WHL06` to 07 and 08, moves the idler to 09, and does the same on the right. The mission's
  block has the values of each axle, and those behind a Panzer III's eighth are left over from other vehicles: with them the last wheels are as hard as stone. `place_vehicle.py --axles 10` shares the road wheels' values out anew
  ([Placing it in a mission](#placing-it-in-a-mission)).
- **How deep the wheels hang follows from mass and springs,** and the belt is laid round the wheels as they hang: 23,500 kg on 16 road wheels with 130 kN per metre give 0.11 m of the 0.25. `DROP` in `panzer4g_source.py` has it.
- **Look for holes with rays, not with the eye.** From everywhere round the tank, does a ray meet the back of a face first? Then one sees into it there. On this tank it was a wedge 12 mm wide, where the engine's sides stand out over
  the crew's room. A few hits in 200,000 are the clefts between bolts and plates.
- **Measure bent sheet from a drawing seen from above, and one from the front.** The plates round the turret first ran straight back and turned like a box. They are an egg: folded in before the turret's front corners, their top sloping down there,
  widest beside the doors, then one long curve round the bin (`APRON`, `BEHIND` in `panzer4g_source.py`).
- **Look through every seat's camera with its `VIEW` mesh drawn.** The gun's housing covered a third of the gunner's sight, and the commander looked into the cleft between the two halves of his lid. The gunner's camera is now beside
  the housing's front, the commander's 0.15 m over the lid, where the frame of his sight hides it.
- **The layout takes longest** (a minute and more for each of the big textures). `--repaint` keeps it, so another colour takes seconds.

### The same tank a few months earlier: the Panzer IV Ausf. F2

`tools/build_panzer4g.py --tank f2` makes `mods/Panzer_IV_F2`: the Ausf. G's hull, turret, rig and tracks with what the F2 had differently. It is a fifth kind in the same four files, not a copy of them.

- **First look up what was really different.** The first Ausf. G were F2s by another name. What changed came bit by bit in 1942: the brake, the smoke candles behind, the vision ports in the turret. The rest can stay.
- **Prove that the other kinds stay the same.** The shape is one text (`panzer4g_source.text(level, kind)`): compare its hash for every level and kind before and after the change. Equal texts need no new build and no new test.
- **A mod by itself needs its own shared files.** The four tanks share the burnt tracks' textures (`WRECK`). The F2 has its own, `cla_pz4f2k.bmp`, so that either mod works without the other.
- **Its wreck keeps to 8,000 vertices** without its guns; the four older ones have 23,000. It takes the StuG's way (`CLOSE`), with simpler wheels (`gear` in `panzer4g_parts.py`). For that the living track's moving vertices have to come first
  (`SORTED` in `panzer4g_tracks.py`), or the wreck's track would move at the wrong places.

### A tank without a turret: the StuG III Ausf. G

`tools/build_stug3g.py` makes `mods/StuG_III_G` on the frames of the game's Panzer III, by the Ausf. J's steps and with its hull and running gear. There are three: grey, the same under whitewash, and one of 1944 with
Zimmerit and side skirts.

- **The gun keeps the turret's frames, the casemate loses them.** `HORT02` and `VERT02` stand at the gun's own pivot, and what hung on the turret hangs on the hull (`CASEMATE`). The gun frame's `left10,right10` stops it at 10 degrees.
- **A seat can lose its gun, not its number.** The Panzer III's seat 1 had the bow machine gun. `HORT01` and all below it go (`unarmed`), and the seat's `SEAT148` becomes `SEAT14`, without the 8 for a weapon. Its man is the loader and gets a copy of
  the commander's periscope as `VIEW01`. There is no `_f01_00.5DS` then, and the missions need no belts 211.
- **Another weight needs other springs.** The belt is laid round the wheels as the Panzer III's 19,500 kg let them down. At 23,900 kg springs and dampers go up by the same share, and the wheels hang where they did.
- **Clearing the driver's view can open the floor.** `see_through` takes all faces that turn to his eye, also those of the deck before the visor: from outside one looked through the vehicle there. Here only the casemate's faces go (`seen`).
- **Zimmerit is paint, relief and highlights, no shape:** a pattern of 30 by 25.5 mm with places where it has come off (`coat` in `stug3g_paint.py`). The skirts, the gun and the roof have none.

### Small wheels and a thin belt: the M13/40

`tools/build_m1340.py` makes `mods/M13_40`: a new vehicle, `la_M13_40`, the Italian medium tank, on the frames of the game's Panzer III, by the Ausf. E's steps, with a hull, a turret and running gear of its own. It has 51,200 vertices near.

- **The game puts the belt one radius below a road wheel's holder, and at least as the wheel's own mesh says.** It reads the radius from the mesh's box and does not count the scale of its frame. Under wheels of 33 cm across the belt would have gone into the ground.
  So the meshes are drawn smaller (119 mm, `READ`), and their frames `WH??01` to `WH??08` are scaled by 1.387. `vehicle_check.py` warns of each of them; a loose vertex 46 mm above the belt under each wheel makes the sum right.
- **Half the radius is twice the force.** The game divides the engine's torque by that same radius, so the tank needs less `power` than its weight suggests: 95, and not the 180 that the Panzer III's ratio gives.
- **Ten axles:** eight road wheels, sprocket and idler. `--axles 10` shares the Panzer III's values out among them, as for the Panzer IV.
- **The wheels of a wreck hang where the living ones did:** the game puts the wreck's meshes onto the living tank's frames. In a picture of the wreck's file alone they stand 14 cm too high, and nothing is wrong.
- **A frame without a mesh in the wreck keeps the living mesh.** The mantlet is one with the turret from the third level on, which the wreck is made of: in the game the burnt tank would have had a clean mantlet, lamps and number plate. Such a frame gets a speck for a mesh (`wrecked`).
- **Look out of the driver's eyes.** The bolts of his visor and the floor of its slit hung in the air, as closed bolts also have a back. They are small, and the rays of `see_through` go past them: `seen` goes through the faces one by one.
- **Keep the barrel out of the gunner's mask.** The black picture round his sight is a real sheet, 27 cm before his eye and 24 cm wide to each side. With the eye at the real sight, 24 cm beside the gun, the barrel stuck out through it.
  Now the eye is 33 cm beside the gun and 48 cm behind the muzzle: the barrel passes the sheet, and its end lies outside the round picture.
- **It keeps the Panzer III's guns,** items 51 and 48, so that it can take its place in a mission with the shells that lie there. The two bow machine guns fire as one.

### Seven of a kind: the Opel Blitz

`tools/build_opel.py` makes `mods/Opel_Blitz`: the game's seven lorries, grey, desert and winter, with canvas, open and with a gun on the bed.

- **Model once what they share.** Everything any of the seven has is in one model and one set of textures for each paint: cab, bed, mechanics, far levels. `TRUCKS` says who has which bed, `ELSE` where a part goes on a lorry
  that has no frame of its name: the seven were not built alike.
- **An axle's mesh is made for the place the game gives it,** not for the one in the file. Without a `[x y z]` the game puts `AXIS00` at the right wheel's centre and stretches it to the left one's. The game's own Opels have it
  46 cm further in: ours, made to fit there, would have stood half a metre out of the wheels. `donor_of` moves the frame to where the game will, and what the preview shows is then true. The checker's warning that a mesh does not run
  from 0 to 1 means this.
- **The tread's blocks count for the wheel's radius.** They made it 4 mm larger, and with it the speed and the lorry's height.
- **Thin rods, bolts and springs take a layout pressed flat** (`pressed`): both halves on the same place of the texture and no cut along them. A cut doubles the vertices along it. This and the coarser inner wheels of the twins took
  the lorry from 76,000 vertices to 50,000. (The laced rope came later and has 17,000 of its own.)
- **A skin with a sharp turn needs its cuts named.** The shell round the grille, unwrapped in one piece, folded over itself and left a black wedge on the bonnet; with the usual cuts one cheek got 4 dots of texture per metre. Look for
  both: faces that share a place in the texture, and the dots per metre of each part.
- **A gun of ours goes on a vehicle as it is.** `opel_flak.py` hangs the tree of `mods/Flak38` under the lorry's frame names, with the donor's words for `HORT02`, `BARREL02_00` and `SEAT02`, and renames its shot. Its textures are shared.
- **Look at the far levels from close by,** each from the side and at the nose: the game has scopes. On the last level the wheels had lost their discs and the grille its corners, and one saw through both. The test for holes does not
  find that: where a part is missing, no ray meets the back of a face. The far levels' texture is as large as the others (2048), or the plate and the louvres turn to mush at 17 m, where the second level begins.
- **Lettering on a texture:** soften its edges to the size of a dot (`softened` in `opel_paint.py`). Read as plain black and white, thin strokes fall between the dots and the words cannot be read.
- **A rope is a path, not a bar.** `lacing` in `opel_source.py` lays the canvas's rope as it is laced: down behind the hem, round under the hook's stem, up over the hem, over the eyelet's ring and into the hole. Hooks and eyelets are
  lists there, and the boards, the hem and the paint use the same ones, so they always meet. Sculta's `sweep(..., twist=)` of a section with three lobes makes the strands. Leave out `unwrap()` for it: it takes minutes on such a part, and
  `pressed` lays it out.
- **A small sign needs a flat place and a ground.** On the wing's upper curve the division's sign was squashed to a smear; lower down, where the sheet faces forward, it can be read. Red on a brown patch of the camouflage cannot be seen:
  `dabbed` puts a little sand under it.
- **What stands on the lorry brings its own maps.** The gun uses the pictures of `mods/Flak38`, so the same `.dds` files go beside them, or it stays flat on a bed that does not.
- **Draft first:** `--draft` makes textures of half the size, less tightly packed, in under a minute. When only one paint or one stage is built again, the others' textures no longer fit the new layout: build all before looking at them.

### Within the limits and with surface maps: the Bedford OYD

`tools/build_bedford.py` makes `mods/Bedford_OYD`: the game's one Bedford, on `build_opel.py` and `build_jeep.py`. It has 50,000 vertices with canvas, rope and spare wheel; the Opel with canvas has 76,500.

- **A rope for 3,000 vertices instead of 17,000.** It is a plain rod of six sides, and its three strands are paint and relief. For that its layout has to run along the rope (`strands`): the length on one axis, the way round on the other,
  worked out for each corner from the rope's own path. Laid out face by face, every bend doubled its vertices.
- **What is painted instead of built:** the joints of the boards, the seams and eyelets' creases of the canvas, the pressed ribs of doors and floor, the grille's woven wire, the slots' insides, the lettering of the tyres. `painted` gets a dictionary
  `keep` and leaves the relief in metres, the highlight and the gloss of every texel there: a `groove` or a head of a rivet is dark or light in the picture and deep or high in the normal map by the same line of the script, so the two never disagree.
- **`surface_maps.bend` gets the mesh's own normals here,** not baked ones: everything with a shape of its own is still modelled, only the relief is added. Let relief and colours run past the edges of the layout's pieces before
  the slopes are taken (`bled`), or every seam gets a ridge.
- **A pattern needs five texels for each wire or thread.** The grille's real mesh, 12 mm, came out in broad bands. At 19 mm it is right.
- **Read the lettering in the picture with the maps,** from outside, on both sides. The words on the tyres were mirrored, and only the relief showed it.
- **What cost vertices without being seen:** small things without a layout of their own (the springs' shackles 264, pressed flat 60), a second skin inside the door's opening on the fine grid of the first, both sides of a tyre alike.
- **The far levels need inner sides too.** With them taken away one looked through the wings from below, and through the farthest cab, which has no lining. `one_side` leaves the farthest skin alone now.
- **A cab that is really higher takes its people along.** Seats, the driver's eyes, the steering wheel, `SPECCOLL` and the hit zones moved up by the same 17 cm, the places on the bed with its floor. Wheels, `CENTRE` and the driving values did not.
  What hangs on a tilted frame (the headlamps on `PROJECTOR00`) must be moved in that frame's axes.
- **The wreck is put together from two levels:** the big sheets of the second and the rest of the third, without the small things. It stays under 8,000 so, and does not look like a far level.

### An open lorry on six wheels: the Krupp Protze

`tools/build_krupp.py` makes `mods/Krupp_Protze`: the game's `la_krupp`, on the Bedford's steps. It has 43,300 vertices of the 50,000 for a lorry.

- **Compare the hit zones with the lorry, not only with the old hit zones.** Patch.dta's lorry stands 40 cm further ahead on its frames than the first one did, and nobody had moved the `DM` file along: every shot met the zones too far back. Its box for
  the front passenger was called `SEAT02`, the name of a man on the bed, whose own was `SEAT020`. Draw the zones over the model, from the side and from above.
- **Take the file from the archive that wins.** The unpacked model and the one in Patch.dta differ in just those 40 cm.
- **A sheet must be thicker than what the clean-up joins.** `opened` welds points up to 5, 8, 12 and 16 mm apart at the four levels. The cowl's sheet was 8 mm thick: at the second level parts of its two sides became one, and thin triangles of its edge were
  missing.
- **An opening in one level needs its filling there too.** The grille had its slats at the nearest level, painted ones from the third on, and a black mouth in between.
- **Close gaps of a few millimetres.** 3 mm between the top board and its iron and 4 mm between two boards of the tail's corner were bright broken lines against the sky. Near by one can see through them, from afar they flicker.
- **Shoot rays at it to find holes.** From many directions, a ray that meets the back of a face first came through one. A count per level and part, with the places, finds in half a minute what forty pictures miss. A few per 10,000 are left where one looks up into the wings.
- **Long rolls and benches lay folded over themselves** in Sculta's own layout: stripes on one, blurred leather on the other. The texels per millimetre of each part, smallest against middle, show such a part at once.
- **Canvas is not made by streaks along the roll,** that looks like bamboo. Short creases round it, drawn together at the straps, and the edge of the last lap make it cloth.

### A lorry on another lorry's rig: the Mercedes-Benz L 3000

`tools/build_l3000.py` makes `mods/Mercedes_L3000`: a new vehicle, `la_MercL3000`, on the frames of the game's open Opel (`La_OpelAf`), by the Bedford's and the Krupp's steps. It has 49,400 vertices of the 50,000 for a lorry.

- **Lay the curves over photographs before making parts.** A camera fitted to each of four photographs showed in clay renders that the bonnet was too round and the bumper too high, when both were still one number each.
- **A sheet must be thicker than what the clean-up joins, at every level.** The Krupp's lesson again: the cab's sheet was 8 mm at the second level, where points up to 8 mm apart are welded, and the cowl and the roof over the windscreen had holes there. It
  is 8, 14, 18 and 24 mm now.
- **`seen_only` can take the face of a dashboard.** Dials and glovebox of the same frame lie before it, and the rays from behind them find no way out. Name such parts in `whole`.
- **Linings end at the windscreen's post.** The door's card and the lip round its opening follow the door's curve and came round behind the windscreen, where the driver saw a lump in its lower corner. Lining, cards and lip are cut with the same box.
- **A gap in a sloping roof shows the sky.** The black lip lies 18 mm behind the 3 mm round the door, and a glance from below passes over it and out through the roof, whose inner side `one_side` had taken away. It stays along the tops of the doors.
  The ray test above aims at the whole lorry and did not find it: send rays along the gap itself.
- **The number behind belongs where the bed does not hide it:** on the frame's end, not below the boards.

### A lorry with a gun of its own: the FIAT-SPA 38R with the Breda 20/65

`tools/build_spa38.py` makes `mods/SPA_38R`: a new vehicle, `la_Spa38Breda`, on the frames of the game's Opel with the Flak 38 (`la_OpelFAf`), with the gun's frames of our Flak 38 (`tools/opel_flak.py`). The lorry has about 40,100 vertices of its 50,000, the gun 15,100.

- **Measure the gap between tyre and wing on a photograph from straight beside the vehicle.** Circles about the hub, laid over the picture, gave the wing at once: its lip runs an even 6 cm from the tyre, its crown 10 cm further out. Drawn by eye, the wing was
  26 mm from the tyre behind, and the axle stood 8 cm too far back. In the game it was the first thing one saw.
- **Turn the front wheels against the lorry, and lift them.** At 15° of lock the old wing was cut. Now the wheels are clear of it at 40°. Lifted 5 cm at full lock the tyre touches the wing's inner edge.
- **The gun is the game's item 46,** the Flak 38, for the time being: its 20 rounds (magazine 209) and its sound. The lorry's frames and seats have the names they have on the Opel, so a mission that drives `la_OpelFAf` needs only another model's name, and keeps the
  magazines its `items.dat` puts there. The range does just that with Africa 1's `la_OpelFuj`.
- **The gunner sits beside the gun, not behind it.** Behind it he would have had the grips in his chest. The sight's arm is moved by a rod in reality, for which the game has nothing: it stays level for others, and the gunner himself has the sight of `VIEW02`.
- **Turn the gun through all its limits by a script,** and let it list what cuts what: only the bearings do.
- **The hit zones come from two models:** gun and seats from the Opel with the Flak, the boards of the bed from the open one, which has walls there.
- **Keep parts at the level where they still carry something.** The arm with the sight, the grips and the mirrors hung in the air from the third or the fourth level on, and in the wreck, as their holders ended a level earlier.
- **A dial needs room before a sloping panel.** The panel leans 8 mm over its height and covered the upper half of the instruments.

### A saloon on another saloon's rig: the Opel Admiral

`tools/build_admiral.py` makes `mods/Opel_Admiral`: a new vehicle, `la_OpelAdmir`, on the frames of the game's Citroën 11 in Patch.dta, by the Citroën's steps. It has 39,950 vertices of the 40,000 for a car.

- **A wing of its own must end inside the body.** The front wing's inner edge came from a table, and its rear half ended up to 46 mm beside the body, which narrows there: in the game one saw the ground between them, on both sides. No picture had looked down
  from beside the door. `wing()` moves that edge 20 mm inside the body, wherever the table ends short of it. The running boards follow the body the same way, and their rear ends the wing.
- **Shoot rays at the joints.** From the heights of a man standing and crouching at the seams of wings, running boards and body, 282 of 18,000 went through before and 17 after. The same test found the board's end short of the rear wing and the gap under the
  doors, where nothing lay behind.
- **The lip behind a door stays 26 mm wide where the windscreen begins,** and the windscreen's own outline cuts it. Narrowing it by hand left either a dark patch in the windscreen or daylight over the door.
- **Window frames on a slope fold over themselves** in a layout from the side: 5 % of the texture was used. Laid out in the plane of the pane it is 31 %.
- **Save vertices at what nobody sees:** backs of trims and hidden edges of the door panels. The first near level had 57,200.
- **The driving values are the Citroën's,** changed by weight, power and size: 1605 kg and 75 hp for about 125 km/h.

### An open car: the Tatra 57 A

`tools/build_tatra.py` makes `mods/Tatra_57A`: a new model for the game's own `la_tatra_c`, which no mission uses. It has the game's frames and names and 39,942 vertices of the 40,000 for a car. Its shape and measures are the real car's.

- **An open car is seen from inside and from behind at every distance.** Floor, linings, dashboard, scuttle and the underside of the cowl stay down to the farthest level. Without them one looked through the cabin at the ground.
- **Closed cars hide what lies under the edges.** Here daylight came in below the cowl, at the front corner of the rumble seat's lid and along the tops of the doors. Shoot rays from a standing man's eyes and count those that meet the back of a face first:
  a few single ones at thin edges remain, a cluster is a hole.
- **The original's hit zones can have faults of their own.** The boxes of the two front seats were swapped, so that a shot at one man hit the other. Compare the seats of the model with those of its `DM` file before taking them over.
- **A collision box that leans does not lean in the game:** it stays along the car's axes. The windscreen's and the open lid's are straight boxes round the slanting parts.
- **Joints between sheets follow the mesh.** A line painted by its distance in space came out dashed where the sheet curves away. Measured along the sheet, and with the wing's joint on one row of its net, it is whole.
- **No mission has values for it.** The range takes the Citroën's (`--like`), changed to 900 kg and 25 hp for about 90 km/h.

### A half-track with real wheel sizes: the M3

`tools/build_halftrack.py` makes `mods/M3_Halftrack`: the game's `la_halftruck`, on the Krupp's steps with the 251's flat plates and a track of its own (`halftrack_tracks.py`). It has 49,800 vertices of the 50,000, tracks included.

- **A wheel can be drawn larger than it drives.** The game reads the radius from the mesh's own box, without the scale of its frame, and divides the engine's force by it. The game's road wheels are too small (12 cm instead of 15), and
  a real size would have made the car weaker. So the mesh is as small as the old one and the frame's scale shows it larger; the frame's height does not matter for driving either. `vehicle_check.py` reads the radius the same way.
- **A thin track needs a speck too.** The game puts the highest vertex below a road wheel 10 cm above the ground, and this band is 5.5 cm thick with guides of 4.5 cm. A speck as high as the guides' tips makes it lie on the ground.
- **Thin rods are cheap only when shaded round.** A rod of five sides with flat faces has every vertex twice or more. Rails, hoops, handles and springs took a third of the first 82,000 vertices.
- **Small things that lie on a wall need no back.** Front and back share their paint there, and the back's darkness showed in front: black hinges, black rings on the seats. `against_a_wall` takes such faces away. What stands half in a wall, like the
  sockets of the hoops, or is thick and soft, like the backs of the seats, gets a layout with front and back apart instead.
- **Let a disc run under its rim.** Edge to edge they left a bright hairline at every second angle.
- **Seat the crew before the furniture is painted.** The original's three men in the back looked out with their legs through the side. A turned seat needs its hit zone moved along.
- **Look for loose pieces in the wreck.** Leaving out all parts of one name (`shaft`, meant for the spade) also took the idlers' axle, and its arms hung in the air.
- **Look down into an open car at every level.** The farthest one had no dashboard and no firewall, and the ground showed through the cab from behind.

### A boat without wheels: the Chariot Mk I

`tools/build_chariot.py` makes `mods/Chariot_Mk_I`: the game's mini-submarine, `la_minipon`. It has 26,700 vertices of the 40,000 for a car, on the Bedford's steps.

- **What the game wants of it is short** (OpenHD2's `src/game/submarine.cpp`): `BODY`, the two seats with their cameras, the propeller `sroub`, turned about its own z, and the dummies below `BODYCOLB00`. The boat hits things with a
  ball round each of those dummies and leaves out the first. It has no wreck, no hit zones, no lights and no rudder that moves.
- **Find out what is wrong with the size before making it bigger.** The game's boat is 5.8 metres long, the real one 6.8. Measured in a photograph from the side, the hull without its warhead was right to the centimetre. So seats and tail stayed,
  and only the warhead grew.
- **Look in the missions whether the longer one has room.** A script read the triangles of the scene and of all models placed there and looked from the stern to 4 metres ahead of the bow, in the boat's own axes. Two boats lie one behind the other in Normandy.
- **The real shape can cure the game's faults.** The second man's hands were 10 cm inside the game's ballast tank. The real tank's rear leans forward, and a bar on it is where they close.
- **A piece of the layout without area spoils the whole sheet.** Bars seen on edge became pieces of no width, and evening out the sizes blew them up until the rest had 1% of the texture. `halves` lays everything a little askew.
- **What lies behind a hole must be dark.** The hull is 1 cm behind the plates with the drain holes. Painted like the rest it filled them; `painted` blackens all that lies behind the plates' outlines.

### Six of a kind: the Kübelwagen

`tools/build_kuebel.py` makes `mods/Kuebelwagen`: the game's six cars, grey, desert and winter with the top up, grey, desert and Russian with it folded. It goes by the Opel's steps.

- **Lay the parts out close together, not far apart.** The parts that move or that only some cars have stand beside each other while the textures are made. With 50 m between them the last stood at 550 m, where coordinates are too coarse:
  seams stayed open, and the folded top had hard edges that nobody had made. `AWAY` is 10 m here.
- **A thin part that lies on a sheet needs no back.** The ribs pressed into doors and sides are flattened onto the texture front and back together, and the back, which lies on the sheet and is always dark, turned some fronts black.
  `fronts` takes the backs away first.
- **Look at the picture on the game's panes.** The door windows of two of the cars have a frame painted on their glass, for a body without one. On a modelled frame it is a second one with a gap between. `assembled` gives all panes the
  windscreen's glass.
- **A long soft roll wants a layout of its own.** `unwrap()` folded the rolled-up canvas over itself. `unrolled` lays it out by the way round the car and the angle about its middle.
- **A surviving car is the best reference for insignia, and the game's own picture the second.** The Australian War Memorial's record of its Kübelwagen names every sign, its place and its colour, and the game's
  desert car had the palm and a division's sign already. Lay a sign on a curved wing out by the angle about the wheel, so that it keeps its shape.

### Armour on tracks with open benches: the Sd.Kfz. 251

`tools/build_sdkfz251.py` makes `mods/SdKfz_251`: the grey and the desert half-track, one body on two rigs that have the same parts under other names (`CALLED`).

- **Make armour from its corners.** `sdkfz251_source.py` has a table of the hull's corners, and every plate is a flat shape between some of them, with a thickness. Neighbours then meet on one edge, and everything that lies on a
  plate (visors, bolts, crosses) gets its place from the plate itself (`Plate.at`).
- **The crew's height decides the furniture's.** The desert car's soldiers sit 13 cm higher than the grey one's. Measure the seats first; `HIGHER` moves floor, benches and backs for one car, and the hull stays the same.
- **Tracks between overlapping wheels** follow the wheels' places, which the suspension moves: `sdkfz251_tracks.py` makes the belt for each car from its own frames. The game lets a tracked wheel hang 10 cm further down than its ray says.
  The belt's thickness below the wheel has to fill that, or the vehicle floats.

- **Unit signs come from a reference, each with its place and size.** `insignia.py` has the Africa Corps' palm with the swastika as a mask, for the desert 222 and 251. Photographs and descriptions of these very vehicles say where it was: on the 222 well forward on
  the side plates, on the 251 behind the visor, 20 to 30 cm high, white on a patch of the dark grey below the sand, seldom twice the same. Draw u to the right as the one who looks at that side sees it, or the swastika turns the wrong way on one side.
  Such symbols belong only on historical vehicles that had them. At 4 to 5 mm a texel the thinnest stroke needs 12 mm, so a sign below 18 cm is a blot.

### Cast armour: the Sherman

`tools/build_sherman.py` makes `mods/Sherman`: the game's three Shermans as one M4A1 on `build_panzer3.py`'s steps.

- **A casting is a formula, not a row of plates.** `sherman_source.py` describes hull and turret as "inside or outside" (`hull_at`, `turret_at`): a few planes and rounds joined with a radius each. Rays from within find the skin (`hull_net`), finer
  for the near level and coarser for the far ones, and everything that stands on it (lamps, hatches, lifting eyes) is seated by a ray of its own, with the way the skin looks there.
- **Compare with photographs through their own cameras.** Find the camera of each photograph from a few points that are known, and render the model through it. Six of them showed a turret too high and a stern too round, which no side view did.
- **Lay a casting out from six sides, and put the seam on a bend.** `cast` presses each face onto the side it looks to. With the limit at the slope of the glacis the seam ran through the middle of it in shreds; well below that it lies on the rounded shoulder.
  Go by the face's own direction where the corners' normals point elsewhere, or an upright triangle at a sharp edge is pressed to a line and turns black. Count the faces that have next to no room on their texture; looking at each level
  from both sides shows the rest.
- **`pack_islands` can take forever.** With the turret's pieces its search for the right margin did not end. `MARGIN = 'SCALED'` packs in one pass; it wastes texture where a part has many small pieces, so it is for the castings only.
- **When the game's vehicle has the wrong size,** move the frames, the boxes that meet the world and the hit zones too (`rebuilt`, `zones`), and make the wheels of the donor as large as yours before anything is measured on them.
- **A large face can be hidden at every point that is tested and still show between them.** `seen_only` tests large ones on a grid now; two holes in the side of the far levels came from that.
- **Look up at it from below too.** The layout had left out the turret's floor, because it lies on the hull. From low beside the tank one looked past the turret's ring into the hollow turret and out through its far side. The rays that
  look for holes had all come from level or above; they must start at knee height as well. `floor` in `build_sherman.py` closes the turret on every level after the layout, so the textures stay as they are.
- **Turn the turret once round.** The jerry cans on the engine's deck stood 6 cm higher than the gun's underside. They lie on their sides now.
- **The castings' relief comes from the noise that paints their skin,** so light and dark lie where the bumps are. Anything sharp in it needs a colour that explains it: small pits with hard edges, covered by the whitewash, showed there as little rings.
  Look at each paint by itself, and at the white one closest.

### A big tank with overlapping wheels: the Panther

`tools/build_panther.py` makes `mods/Panther_A`: the game's Panther as an Ausf. A on `build_panzer3.py`'s steps.

- **Without return rollers the belt lies on the wheels.** They hang on their springs in the game, so the upper run follows the place where they hang (`DROP_ABOVE`), not where the model has them.
- **The last wheel sets the speed.** The game takes the wheel's radius from half the height of its mesh and keeps the last one's, the idler's. Ours differs by 3 mm, so the tank drives as before, whatever the road wheels measure.
- **The driver looks out through the bow.** From his place he sees through a small window in the game's inside view, and the glacis and everything on it stand in the way. `seen` takes away only the faces on the glacis within that window;
  taking all that is in the way cut into a sprocket and the final drive.
- **Zimmerit is a pattern on the plate, not on the piece.** Measured along each face's own slope it smears on anything round. The round pieces take the coordinates of the plate they sit on.
- **A shot sets the barrel's whole place, its turn too.** The game's Panther has a barrel frame that is itself turned by 90°. A shot written for one that is not left the gun pointing at the sky. `shots` takes the turn from the model now, and
  `vehicle_check.py` compares the shot's first and last moment with it.
- **A letter needs the whole plate.** Check numbers and crosses from straight aside: the turret's front edge leans back and cut the first figure.
- **A check can overflow too.** More than 65,535 vertices in a level do not fit the 16-bit numbers of the file's faces, once a script adds up all parts. A test for holes then reported some that were not there.

### The next version of a tank we have: the Panther Ausf. G

`tools/build_pantherg.py` makes `mods/Panther_G`, a new vehicle on the frames and with the tables of `build_panther.py`.

- **Take the parts of the version before through a sieve.** `without` in `pantherg_parts.py` calls a function of `panther_parts.py` and drops the pieces named, and only what is different is written anew. The Ausf. A's own files stay as they are.
- **60,000 vertices mean plainer wheels.** There are sixteen of them, so 100 vertices less on each are 1,600. What lies behind wheels and skirts (the arms, the bolts of the final drive) can go, and bolts in a ring can be painted.
- **A scaled wheel lifts the track.** The game puts the belt below a wheel's holder (`DWH...`) by the radius of the wheel's mesh, without the scale of its frame. The game's Panther has wheels scaled by 1.146, so the belt came to lie
  55 mm too high under every road wheel, with a step beside the first and the last one. Lower the holder by the difference and leave the wheel where it is drawn (`rebuilt` in `build_panther.py`).
  `vehicle_check.py` warns of it and prints how deep the wheels have to hang for the track to lie as it was modelled. Compare that with the real hang by weight, springs and centre of mass.
- **The hang by calculation is not the hang on the ground.** On Africa 1 the first Panther G hung 162 mm in front and 182 behind, where weight and springs said 186 and 172; later a step behind only could be explained by the tank sitting the other way. A wheel that hangs
  less than the belt is laid for lifts its row, and at the first and the last road wheel the next row, 6 cm away on the wheel's curve, stays: a step. So lay these two about 1 cm high, and leave 13.5 cm to the next row (`HANGS` and
  `FREE` in `panther_source.py`). Then look at the track with the tank nose-low and tail-low, not only level.
- **A screenshot is a measure.** With the places of hub bolts and skirt corners known from the model, the camera comes out to half a pixel, and with it how deep each wheel hangs, to about 2 mm.
- **Every frame needs something in the wreck.** A part that the wreck's model does not have keeps its unburnt look. `vehicle_check.py` names them; one small box is enough.
- **In a photograph the turret may be turned.** The camera's place did not come out of the turret's corners until the turret's turn was an unknown too: 36 degrees in one picture.
- **Whitewash is left out round numbers and crosses,** as the men did it, so that they can be read (`NUMBER`, `CROSS`, `bare` in `pantherg_paint.py`).

### A gun in a casemate: the ISU-152

`tools/build_isu152.py` makes `mods/ISU_152`: the game's `la_Isu152` on `build_panzer3.py`'s steps, with 58,600 vertices of the 60,000, tracks included, and surface maps.

- **Measure the game's model before you trust its size.** This one was about a tenth too large. In its real size every place moves: wheels, hit zones, collision boxes, eyes, exhausts, gun. Only `CENTRE` stays, as the driving values count the
  centre of mass from it. The hit zones move piece by piece, from the game's planes to the plates of the new hull; one scale for all of them does not fit.
- **What is cast round the gun belongs to the gun.** The game's shield hung on the body and stood still. Below `VERT01` it moves along, and then the whole swing has to be tried: at the lowest aim its rear edge came through the sheet above it.
- **The sight's place is a choice.** From the real hole, 19 cm beside the barrel, the barrel covers a corner of the picture. It stays as far beside it as the game's.
- **Bend a wreck's sheets along their length only.** Fenders pushed about in all directions got warped faces that one could see through from below.
- **The wreck's track needs the living track's numbers,** see [the wreck](#the-wreck). Its bars are only painted here, and the vertices that the game moves stay as loose ones: 480 more than the 8,000 for a wreck.

### Eight wheels and a turret: the Puma

`tools/build_puma.py` makes `mods/Puma`: the game's `la_puma`, an Sd.Kfz. 234/2, on the ISU-152's steps, with 51,000 vertices, 7,300 of them the gun and what turns with it, and surface maps. Without the gun that is 43,700: with eight wheels it was made to a lorry's 50,000,
not a car's 40,000.

- **A vehicle that replaces the game's fires what its missions carry.** The real one had the 5 cm KwK 39, and we have that gun (item 366). But it loads shell 207, and `czech6_mp_zone` puts 12 shells 214 in the Puma: it fired once. So it keeps the game's
  gun, item 51. Look into the missions' `items.dat` before you change a gun. A new vehicle is free, as the Panzer IV Ausf. G was.
- **Lay flat sheet out plane by plane.** Boxes, lids, fenders and guards with the usual layout can leave a whole side almost no room in the picture; it shows as one dark patch (`planes` and `face_on` in `build_panzer3j.py`).
- **Hundreds of tiny pieces eat a picture's room,** as each keeps its margin. Cans, springs, slats and caps moved from the hull's picture to that of the small things, laid out from the front: the hull now fills 51% of its picture instead of 39%.
- **Look out of every window that has a man behind it.** Bolts, flaps and welds that nobody sees from outside hang in the driver's. Take away only what faces him (`bare_window`), not all that is in the way: that also took the gun's underside and the rim of a hatch.
- **All eight wheels hang on their springs** (`DWH...`), 11 cm lower in the game than in the file. `HANGS` in `catalog_render.py` lets them down for the pictures.

### On two wheels and a third: the BMW R 75

`tools/build_bmw.py` makes `mods/BMW_R75`, the game's motorcycle with its sidecar. `tools/build_bmw_mg34.py` makes a second one from it, with our MG 34 on the sidecar.

- **In the file the wheels are pushed right up into their springs.** The game lets them down by 8 to 9 cm. Model everything as it stands in the game at rest, and take that way off again when the meshes go into their frames (`REST` in `bmw_source.py`).
- **The game stretches two struts between handlebar and front wheel** (`AXISL0a`, `AXISL0b`). Here they are the fork's rubber gaiters, the one part of a fork that does get longer and shorter.
- **Keep the game's size where people hold on.** Its motorcycle is about 8 % larger than a real one, and the rider's hands and feet have fixed places. A true one would leave them in the air.
- **Turn the handlebar right round** and look for what it meets: tank, knees, sidecar, and the gun.
- **A gun on a finished vehicle needs no second vehicle.** `build_bmw_mg34.py` opens the motorcycle's model, takes the bare post out of the sidecar's mesh (`without_post` finds its connected pieces by their place), adds the mount to the same mesh, and hangs
  the gunner's tree below `SEAT02`. The plain one stays as it is, and a change to it reaches the other by building that again.
- **Begin with where the gunner is, not with the mount.** Draw him on his seat with his hands on the gun: the pivot had to go 9 cm to the right and the seat 5 cm to the left before the butt met his shoulder instead of his chin. Then turn the gun to all its
  limits, look again, and test there what it touches, with the handlebar turned as well. Try the test on wider limits first: it has to find something there.
- **A mesh of many thin shells cannot be decimated far.** The drum in 480 triangles was red spikes. The far levels take the coarse drum of the carried gun.
- **The mission's block with the driving values is packed** (it begins with `COMP`). `place_vehicle.py` has `packed` and `unpacked`; with the bare values the game shows no vehicle at all, and no error.
- **Another paint is the finished model with other pictures.** `build_bmw_mg34.py --stage africa` opens the mod's own models, puts the sand ones' names into their materials and saves them under a new name, so gun, belt and places stay the same.
  The plain one needs hit zones of our own: the game's `DMla_BmwR75` is not ours to hand on under another name.
- **A light coat shows what a dark one hid.** `seen_only` tests a few points of each face, and had taken pieces out of the grooves between the tyre's blocks and the inner side of the sidecar's nose. Nobody noticed on the grey motorcycle.
  `whole_tyre` and `lined` in `build_bmw.py` put them back after the picture is laid out, each with the picture of its neighbour or its twin further round, so the finished pictures stay. Rays from all round, aimed at the wheels too, find such gaps.

### On three wheels: the Moto Guzzi Trialce

`tools/build_trialce.py` makes `mods/Trialce`: a new vehicle, `la_Trialce`, the Italian army's motor tricycle, on the frames of our BMW R 75 and by its steps. It has 49,900 vertices near, of the 50,000 for a lorry.

- **The game wants an even number of wheels.** The motorcycle has one without a mesh (`DWHR00`, `WHR00`) beside its front wheel. Here it stands in the very place of the front wheel: three wheels to the eye, and a triangle for the physics that leans to neither side.
- **The centre of mass is a part of the `CENTRE` box, so move the box.** The motorcycle's `centre_x` of 0.35 lies between it and its sidecar. The box is pushed 20 cm to the right, so that the same value is the middle here, and a mission's motorcycle can become this vehicle without it.
- **Real springs as struts.** The fork's two coil springs are `AXISL0a` and `AXISL0b`. The game makes their mesh, which is 1 m long in the file, as long as the gap between its frame and the place named in its properties: centimetres from the wheel, along the fork's own axes
  (aside, ahead, and up as a negative number).
- **A new rake needs new rotations.** The fork stands at 25 degrees here, not at 30. `put` in `build_trialce.py` gives each frame its place and its axes in the model, parents first, and works out the numbers for the file.
- **Turn the fork by steps and let the faces be tested against each other,** with the wheel down and pushed up. At rest its tubes cut the leg shields beyond 40 degrees: so its `steering` is 40, not the motorcycle's 55. With the wheel pushed right up, the mudguard still cuts them from 20 degrees on, for a moment on a hard bump.
- **Seats' digits add up.** `SEAT157` is a passenger who sits astride and keeps his weapon. No vehicle of the game has it; here it passed the test in the game. Sitting as in a car their legs were too long for the footwell.
- **One lamp, two `LIGHTRE` frames,** 6 cm apart behind the same glass: with one alone the game throws no beam.
- **A wreck from two levels:** tyres, shields and lamp from the vehicle's second level, the rest from its third, without what a fire takes (`wreck_parts`, `lost`). It stays within the 8,000.

### In the air: the two attacking fighters

`tools/build_fighters.py` makes `mods/Attacking_Fighters`, the Macchi C.200 and the Bf 109 that strafe the player's soldiers. They are actors of the type AirAttack, not vehicles: no `CENTRE`, wheels, seats, hit zones, wreck or shadow, so most of what `vehicle_check.py` finds missing does not matter.

- **What the game looks for:** `bluur` (the turning propeller, which it turns about its z axis), `listy` (the blades) and `carriage_l00`, `carriage_r00` (the wheels), which it hides, and `bilboard`, `bilboard_l00`, `bilboard_r00` ... for the muzzle flashes. The hit box is the bounding box of the model.
- **Measure from a drawing, then lay the model over it.** Side and top view of the finished mesh, filled in red over the drawing, show an error of 2 cm on a wing of 5 m.
- **Two skins a few millimetres apart poke through each other in rags.** The belly and the middle of the wing did. Move the hidden one well inside (3 cm) so that they cut each other once, at an angle.
- **After such a change build every texture again.** What a part covers is taken away as unseen and is dark in the texture of the other: the wing had black patches where the belly had lain before.
- **Paint thin lines at twice the size** and halve the picture: joints and rivets stay whole. In slices of 1.5 million texels that takes 2 GB instead of 6.
- **To try them** give Africa 5 two AirAttack actors, taken from Africa 2. Without a target they circle at 100 m/s, about 130 m out. `AirAttack_SetTarget(car, true)` in a plane's own script makes it strafe.

## The frames

Capitals do not matter where the game looks for a frame, but they do in `DWHL`, `DWHR`, `BODYCOL`, `SPECCOLL` and in every property. Write everything as here.

**The game takes a model as a vehicle only if it has** `BODY`, `CENTRE`, one `SEAT` or more, and an even number of wheels, at least four, each below a `DWHL` or `DWHR`.

### Body, wheels and tracks

| Frame | What it does |
|---|---|
| `BODY` | Parent of nearly everything that is drawn. `CENTRE`, `EXHAUST`, `SMOKE_MOTOR` and `HEAD` have to be **directly** below it, because their place is taken from it |
| `CENTRE` dummy | The box of the body. The centre of mass is given as a fraction of it (0 to 1), so another box moves it and the vehicle drives differently. People get in and out beside it: three quarters of its width plus 0.5 m from the middle, at the seat's side. If a wall is there, the game tries the other seats' places |
| `DWHL00`, `DWHR00` dummies | Where the left and right wheel of axle 00 (the front one) are held, at the top of the model. Next axle 01, no gap. The suspension begins here and the wheel hangs below. `[20]` is the wheel's width in cm; without it the mesh's width counts |
| `WHL00`, `WHR00` meshes | The wheel, below its holder, turning about x. **Half the height of its mesh is the radius**, for driving too. Every frame whose name begins with `WH` is taken as a wheel, so give nothing else such a name |
| `AXIS00` mesh | An axle, from the right wheel to the left one. The mesh is 1 m long, from 0 to 1 along its own z, and the game puts it at the right wheel's centre and stretches it to the left one's, whatever its place in the file. `AXISL00`, `AXISR00`: half an axle, from its own place to the wheel. `[x y z]` moves it, in cm |
| `STRIPL`, `STRIPR` meshes | Tracks, one level, at the top of the model. The vertices below a wheel's middle and within 5 cm of it along the vehicle follow that wheel, so put a row of vertices under each one ([how](#example-the-tigers-on-tracks)). The texture runs along **u** as the vehicle moves, 1.0 for a metre |
| `BODYCOLB..`, `BODYCOL..` dummies | What the vehicle hits the world with. A name with B is a box, the others are balls. **The dummies directly below one are the points that touch**, balls with half their own height as radius. Without them it touches nothing |
| `SPECCOLL..` dummies | Boxes that soldiers, shots and other vehicles meet. Without any it is the `CENTRE` box. Do not turn them: the box stays along the axes of the vehicle, or of the turret it is under. |
| `AI00`, `AI01` dummies | Front and rear end, in every vehicle of the game. No use of them was found in the code; keep them |

### People

| Frame | What it does |
|---|---|
| `SEAT00`, `SEAT01` ... dummies | Numbered without a gap; 00 drives. The property is `SEAT<digits>,name<text>`, for example `SEAT15,name7106`. The game's have two to six seats |
| `CAMERAFPV..`, `CAMERA3RD..` dummies | Below the seat: the eyes of the driver, of gunners and of those who are not drawn. Other passengers look out of their own. `NO3RD` in the seat's property: first person only |
| `VIEW00` mesh | Seen only by the player in that seat, in first person: a tank's slit, a gunsight |
| `SWHEEL` mesh with dummies `LWC`, `RWC` | The steering wheel, turning about its z, and the driver's hands on it |
| `HORT`, `VERT`, `BARREL`, `SHDUM`, `CARDUM`, `LWS`, `RWS` | A gun or a turret: [The mounted gun's model](Weapon_Pipeline.md#a-gun-on-a-vehicle) |

| Digit | The seat's | Digit | |
|---|---|---|---|
| 0 | driver | 5 | keeps his weapon in his hands |
| 1 | sits | 6 | lies |
| 2 | stands | 7 | sits astride (motorbike) |
| 3 | crouches | 8 | has the gun `BARREL<seat>_00` |
| 4 | not drawn (inside a tank) | 9 | gets in and out behind the vehicle |

Texts for `name`: 7100 driver, 7101 and 7102 gunners, 7103 co-driver, 7104 to 7108 passengers.

### Smoke, lamps and doors

| Frame | What it does |
|---|---|
| `EXHAUST` | Place of the exhaust smoke, which leaves along its z |
| `SMOKE_MOTOR` dummy | Smoke of a damaged engine |
| `LIGHTIN00`, `LIGHTBI00`, `LIGHTBR00`, `LIGHTBA00` | Indicator in front; rear lamp that is indicator and brake light; brake light; reversing lamp. The side comes from its x. The mesh `BILLBOARD..` below is the glow, shown while it is lit |
| `LIGHTRE00`, `LIGHTRE01` | Headlights. In OpenHD2 the driver switches them with a key, L at first (the original never does). Their `BILLBOARD` shows the glow. The beam comes from the dummy `PROJECTOR00` (three textures in the property), and **only when exactly two `LIGHT..` frames hang below it**: with any other parent they glow and light nothing. Keep each lamp's own x too, left below 0: when one is broken it says which half goes dark. The models in `Patch.dta` are not always right here (`la_citroen`), and `vehicle_check.py` warns about it |
| `DOOR0`, `DOOR1` ... meshes | Seat 0 has the first door, and so on. **Nothing in the code opens a door**: people pass through a closed one. It dents and falls off. Its inside is seen all the same |

### What breaks

A property in the mesh makes it a part that takes damage: `[DEFORM BODY]`, `WING`, `DOOR`, `ROOF`, `BUMPER`, `MIRROR`, `LIGHT`, `SPZ` (number plate), `STEPNEY` (spare wheel),
`GLASS`. All of them dent, in the two nearest levels; glass breaks; wings, doors, bumpers, mirrors, lamps and plates can fall off. `matid13` or another number after it is the material, for the sound and hole of
a shot. Close the bracket: four parts of the African Opel say `[DEFORM WING[,matid11` and never dent.

Give each mesh one job. The body as a single `[DEFORM BODY]` mesh of 15,000 vertices is copied and searched at each dent; panels are better.

## Hit zones

`DMla_x.4ds` is a model of a few boxes around `BODY`, which has the place it has in the vehicle:

| Frame | Property | What it does |
|---|---|---|
| `D_ZONE00` ... meshes | `HP1000,matid13` | Health of that zone. A bullet that goes through the material takes its damage off. **Below 0 the vehicle is destroyed**, whichever zone it was |
| `EXPL_D00` ... meshes | `EXPL10,PARTID75` | The fuel tank, for example. If the last hit goes through one, the vehicle burns for so many seconds before it blows up; with 0 it does at once |
| `SEAT00` ... meshes | | Where the person in that seat can be hit, while somebody is in it |
| `HORT01..`, `VERT01..` meshes | | Turn with the frames of the same name in the vehicle, with the zones below them |
| `PARTICLE` dummy | `SID20,PFIRE93,PSMOKE78` | The wreck's bang (18 tanks, 19 lorries, 20 cars), fire and smoke |

- The zones of cars and lorries have 100 to 2,000 HP, mostly 500 to 1,500; those of tanks 500 to 2,300, and up to 5,000 on the Tiger.
- A zone without `HP` is destroyed by the first hit that goes through. One without `matid` stops nothing.
- An explosion takes the zone whose **frame** is nearest, not its mesh.
- Leave out the `SEAT` box of people behind armour, as the game does; everybody who is drawn needs one. When a seat moves, its box moves too.

### How much armour

The material says how much of a hit is lost on a plate; what is left comes off the zone's `HP`. From the game's `hdmaterials.def`:

| `matid` | For the game | Takes off a hit | What still hurts |
|---|---|---|---|
| 11 | thin sheet metal | 50 | everything |
| 12 | sheet metal, 2 to 6 mm | 150 | nearly everything |
| 13 | armour, 6 to 20 mm | 300 | rifles and machine guns, a little |
| 14 | armour, 20 to 40 mm | 450 | heavy machine guns, shells |
| 15 | armour, 40 to 60 mm | 800 | shells: no machine gun of the game has more than 800 |
| 16 | armour, 60 to 80 mm | 1,750 | shells from 3.7 cm |
| 17 | armour, over 80 mm | 3,500 | 7.5 cm and more |

- Bullets have 380 to 490 from a rifle, 450 to 480 from a light machine gun, 700 to 800 from a heavy one, less with the distance. **A shell's direct hit has its `explosion_damage`**, not its `damage`: 1,400 for
  2 cm, 2,200 for 3.7 cm, 3,250 to 3,400 for our 5 cm, about 3,600 for 7.5 cm. Its blast adds a tenth.
- The game's own vehicles are thicker than the real ones: its half-track has 15 nearly everywhere, its Puma 16. That is a choice for play, not a measure for thickness.
- **Look for plates that a weapon can never hurt.** The game's Sd.Kfz. 251 had 16 on nose, bonnet and glacis, so a 2 cm gun in front of it did nothing at all, however long it fired. Ours has 15 and 1,000 HP on every plate
  (`zones` in `build_sdkfz251.py`): 2 to 3 hits of 2 cm from any side, still nothing for rifles and machine guns. One hit from the side would need less than 600 HP, and then a grenade 3 m away would do too.
- `python tools/armour_check.py DMla_x.4ds` shoots at the zones by these rules and prints how many hits it takes from each side. The 222, with 14 in front and 13 elsewhere: a 2 cm shell needs 2 hits from the front, 1
  from the side.

### A second vehicle from the same source: the SAS Jeep

`build_jeep.py --jeep sas` makes the body of `la_Jeepsas`. The class `Jeep` in the script lists what differs: a third source (`JeepSAS.sculta`) with the parts it has more, the parts it lacks
(windscreen, bows, tools), the paint, the maps' names and their brightness.

- **Compare the two donors first** (`vehicle_check.py --like`). The game's two Jeeps have the same frames for body, wheels and seats, but the SAS Jeep's wheels are 4 mm smaller. Copied
  unchanged, ours would have stood higher and driven faster.
- **Take the donor that the game loads:** `la_Jeepsas.4ds` is in `Patch.dta` too, and that one is different.
- **What is bolted to the vehicle has the vehicle's paint.** The M2HB's pedestal was olive on the sand-coloured Jeep. The mount's texture is painted again in sand where it is olive, and steel stays
  steel (`sand` in `tools/build_m1919.py`). In the far levels all of the pedestal gets the paint: with a few faces around everything, a dark lever in front of it showed across half of it.
- **Desert paint** is thin and sprayed over the green: olive shows at edges and in patches, and dust makes it flatter than the green.
- **Try the gun again over its whole swing.** The new cowl is 5 mm higher than the game's: with the gun pointing up, the ammunition box's corner went into it. It hangs 10 mm higher now.
- The scripts run in a chain, each reading what the one before wrote: `build_jeep.py --jeep sas`, `build_m1919.py --stage jeep`, `build_m2hb.py --stage jeep`.
- **A build must come out the same twice**, so that a change shows as a difference between files. A Python `set` of faces or vertices has another order in each run: sort it.

### A third one, with cloth and snow: the winter Jeep

`build_jeep.py --jeep winter` makes `mods/US_Jeep_Winter`: the game's `la_JeepW`, with the hood up (`JeepWinter.sculta`), 36,000 vertices and surface maps.

- **The hood has a picture of its own** (`HOOD`). The usual layout smeared the weave at the corners, so `flat_on` lays out every face as seen from the side it looks to. In the wreck the cloth is gone and the bows sag (`SLUMPED`).
- **Whitewash and snow** are two things: the wash is thin, worn at edges and brushed round the number; snow lies only on what looks up. Keep both off the seats' canvas and the bows, and take the brightness down: white that is right in the picture alone was
  too bright beside the game's.
- **Take the far levels' cloth in a little.** With fewer corners its lower edge stood out past the body.
- **A square plate in a round corner stands out through it.** Two inner plates did, as small wedges at the rear corners, on all of our Jeeps. `JeepMB.sculta` is right now, and
  the other Jeeps have been built again from it.
- **A finished model with guns gets a new body with `tools/new_body.py`,** not by running the whole chain again: today's scripts lay the guns' textures out otherwise than the released pictures. It puts the new meshes
  in only where the model still has exactly the old body's.
- **Compare a rebuilt texture's sharpness with the released one.** The body of the rebuilt Jeep was a third coarser, though nothing about it had changed: Sculta had drawn out three flat pieces, one of them lay across the whole
  picture, and everything else was made small to fit it. The log says it (`24% of the texture used`; good is 45% and more). `undistorted` lays such pieces out anew.
- **Blender's baked shade can have false dark places on flat faces,** when the mesh has normals of its own: one wheel box had a dark smudge, the same one opposite had none. `plain_normals` bakes on a copy without them.
- **Look down on the far levels from behind, too.** The winter hood's roof ended at the last bow there, and a slit was open above its back.
- **`build_jeep.py --jeep hood` makes `mods/US_Jeep_Hood`:** the game's `la_JeepK`, the same Jeep in olive drab. The game's two have the same frames, panes and hit zones and even the same wreck; only the pictures differ. So a vehicle that no mission
  has can be a few lines: a `Look` and an entry in `JEEPS`.
- `undistorted` and `plain_normals` are switched on by `MENDED` in `build_jeep.py`, for the Jeeps only, so that the finished vehicles come out as they were. Set `j.MENDED = True` for a new vehicle.
- **Its wreck keeps to 8,000 vertices** (`light`), the older Jeeps' have 15,000: small parts go (`gone`), and thin sheets and springs are thinned out (`thinned`). Do not leave out a part that is a frame of its own, only make it simpler.
- **When a script shared by several vehicles changes, build one of the old ones before and after** from the same source and compare the files: here they came out the same, byte by byte.

## The wreck

When the vehicle blows up, each of its meshes is replaced by the one **of the same name** in `cla_x.4ds`. Nothing else of that file is used:

- A mesh under a name that the vehicle has not is never shown. The game's own have such dead parts too, and the first wrecks of our M2HB Jeeps had one: their burnt gun was called
  `m2wreck`, so the gun on the wreck looked new.
- The vehicle's frames stay where they are, and the mesh is put on them. A part that lies somewhere else in the wreck (a sunk roof, a drooping barrel) needs that in its **mesh**, not in its frame.
- A mesh that the wreck lacks keeps its unburnt look. The game leaves out 2 to 22 small ones of each vehicle. For a part that has burnt away (a belt, loose rounds),
  give the wreck a tiny mesh of that name (`burnt_away` in `tools/build_m1919.py`).
- **A pane (`[DEFORM GLASS]`) must not share its material with anything else in the wreck.** When glass cracks, the game changes the texture of the pane's first material. The vehicle's
  panes get a copy of their own, the wreck's do not: the whole body of our first Jeep wreck turned into white, see-through glass. Leave the pane out, as most of the game's wrecks do, or
  give each its own material. `vehicle_check.py` finds this.
- **The wreck's track must have the vertices that follow the wheels under the same numbers, at the same places.** The game notes the numbers once, from the living `STRIPL` and `STRIPR`, and goes on moving them in the wreck's mesh. If that
  one is shorter, the game writes outside it; if the order differs, the track is torn. Our first M3 half-track had a shorter one. Put these vertices first in the living track, and give the wreck all of them, drawn or not (`belts` in
  `tools/build_isu152.py` and `build_halftrack.py`). `vehicle_check.py` compares the two.
- A gun keeps the direction in which the gunner left it. A barrel that droops in the wreck droops from there, so try it at the lowest aim too.
- A part that fell off before stays off.

Burnt textures: the game's have a mean brightness of 0.09, most between 0.05 and 0.15, and one of them (`cla_crash01.bmp`) is on 25 of the 35 wrecks. Ours can be the vehicle's own texture, darkened and with rust, at a quarter of the size.

`vehicle_check.py` names the meshes that are never shown, guns that stay new, with `--like` every new part without a burnt mesh, and parts that appear elsewhere than in the file.

## The shadow

**Only `sla_x.6ds` is read.** The game asks for `s` and the model's name, and the engine puts `.6ds` after it. The many `sla_x.4ds` among the game's models are left over: they throw no shadow, and nor did those we made for our first
vehicles. `shadow` in `tools/build_panzer3.py` writes a `.6ds` from the farthest level: closed meshes, each under the name of the frame that it moves with. `tools/own_shadow.py` does the same for any vehicle.

**With OpenHD2's option Detailed shadows** the `.6ds` only says that there is a shadow. Its shape comes from the model as it is drawn, and one shadow holds 65,536 vertices. Without OpenHD2's
[pull request 154](https://github.com/RellHaiser/OpenHD2_game/pull/154) a bigger model loses whole parts of its shadow; with it, such a model throws the shadow of a simpler level. So every part needs a
second level that keeps its outline.

## Driving values

Mass, engine, gears, steering, suspension, tyres, centre of mass and engine sounds are **not in the model**. Each vehicle in each mission has its own copy, in the mission's `actors.bin`.

- **V2 needs none of it**, as long as wheels and `CENTRE` stay as they were.
- **V3 takes the block of a similar vehicle**, with the same number of axles, and changes what does not fit with `--set` (below). The file has room for 12 axles.

What the game's have (each has one to five variants in the missions):

| | Mass | Centre of mass in the `CENTRE` box (across, up, along) | Gears |
|---|---|---|---|
| Motorbike with sidecar | 780 kg | 0.35, 0.10, 0.40 | 3 |
| Kübelwagen | 1,100 | 0.50, 0.25, 0.48 | 4 |
| Jeep | 1,200 | 0.50, 0.10, 0.56 | 3 |
| Opel Blitz, Bedford | 4,000 | 0.50, 0.12, 0.58 | 4 to 5 |
| Half-track | 7,000 to 8,500 | 0.50, 0.20, 0.50 to 0.60 | 4 to 5 |
| Puma | 11,500 | 0.50, 0.15, 0.50 | 5 |
| Panzer III | 19,500 | 0.50, 0.15, 0.53 | 3 |
| our Panzer IV | 23,500 | 0.50, 0.15, 0.51 | 3 |
| Sherman | 25,000 | 0.50, 0.20, 0.55 | 3 |
| Panther | 44,800 | 0.50, 0.28, 0.43 | 4 |
| Tiger | 60,000 | 0.50, 0.25, 0.40 | 4 |

Some vehicles in the missions have a block that fits something else: `Jeep2` of the Tutorial has 1,400 kg and no engine sound, and one Panzer III has the same. Copy from one whose mass is as in the table.

`python tools/place_vehicle.py actors.bin --car NAME` prints the values whose meaning is known, and `--set` changes them:

| Value | What | In the game's |
|---|---|---|
| `mass`, `power` | kg; about the horsepower | 55 for a Jeep, 110 for an Opel, 180 for the Puma |
| `top_rpm`, `limit_rpm`, `idle_rpm` | engine speed | up to 3,500 to 6,000 |
| `gear0`, `gear1` ..., `forward_gears` | turns of the engine for one of the wheel; 0 is reverse | 45 to 9 |
| `spring0`, `travel0` | per wheel of the front axle (1: the next): kN per metre, metres | 50 (Jeep) to 120 (Opel); 0.18 to 0.25 |
| `bump0`, `rebound0` | damping | 2,000 to 7,000 |
| `driven0`, `steered0`, `handbrake0` | 1 or 0 | Jeep and Puma drive all wheels |
| `inertia_yaw`, `_roll`, `_pitch` | how hard it is to turn, about each axis | 2,400, 1,100, 2,200 (Jeep); 7,500, 6,000, 7,000 (Opel) |
| `centre_x`, `_y`, `_z` | centre of mass in the `CENTRE` box | the table above |
| `steering` | the largest angle of the wheels, in degrees | 50 or 70 (Tiger) |
| `brake` | force of the brakes. So much that the wheels lock at once: 50,000 | 900 or 50,000 (Tiger) |
| `slide0`, `grip_ease` | from which angle a wheel leaves skid marks, in degrees; how fast the grip follows a change | 20 or 89; 10 or 1 (Tiger) |

Two sums to check with: **the top speed** in km/h is `limit_rpm` / the last gear × 0.377 × the wheel's radius in metres; **the springs give** by weight / (number of wheels × spring), and that should be about half of the travel.
The 222 has the block of an Opel in Africa 1, with 4,800 kg, all wheels driven, stiffer springs and a longer last gear: 81 km/h.

### One vehicle that drives differently from map to map

It has another copy of the values there. Nearly all Tigers in the game's and the players' missions have one of two sets:

| | `brake` | `steering` | `spring` of the road wheels | `travel` | `centre_y` | `grip_ease` | `slide` | Where |
|---|---|---|---|---|---|---|---|---|
| Soft | 900 | 50 | 150 | 0.35 | 0.25 | 10 | 20 | Africa 4 and 5, Czech 5, Normandy 2, the cooperative missions made from them |
| Hard | 50,000 | 70 | 500 | 0.25 | 0.30 | 1 | 89 | Africa 5 of the patch for several players, most missions of Sabre Squadron and of players |

Mass, engine and gears are the same. By the game's code, with the hard set the tracks lock at the first touch of the brake, and the tank turns in more sharply on springs that hardly give. To give a mission's Tiger the soft set:
`place_vehicle.py actors.bin OUT/actors.bin --car NAME --like AFRICA5/actors.bin:la_tiger_1`.

**The ground explains it only on stone.** `tables/tyres.bin` limits the force of each wheel by what is under it: for the Tiger's tracks 150 kN on road and sand, 100 on grass, earth, gravel and snow, 50 on ice,
20 on stone paving. The standing tank has about 33 kN on each of its 18 wheels, so sand (nearly all of Africa 5) and grass (nearly all of Czech 4) both hold it, and paving does not.
`mods/Tiger_I/Test_Range` has both sets side by side on the same ground.

`car_table.dat`, which many missions have, is read by nothing.

## Placing it in a mission

```
python tools/place_vehicle.py actors.bin
python tools/place_vehicle.py actors.bin OUT/actors.bin --car Jeep --model la_new --at 22 -0.25 15.6 --turn 90
python tools/place_vehicle.py actors.bin OUT/actors.bin --car Jeep --model la_new --like AFRICA1/actors.bin:la_Jeepsas_01
python tools/place_vehicle.py actors.bin OUT/actors.bin --car Jeep --like AFRICA1/actors.bin:la_OpelFuj --set mass=4800 power=120 driven0=1
python tools/place_vehicle.py actors.bin OUT/actors.bin --car panzer01 --model la_Panzer4G_A --axles 10 --set mass=23500 power=300 centre_z=0.51 inertia_yaw=57000 inertia_roll=36000 inertia_pitch=35000 spring1=130 spring2=130 spring3=130 spring4=130 spring5=130 spring6=130 spring7=130 spring8=130
```

The first line lists the vehicles. The second gives one of them another model and place, the third also the driving values of a vehicle in another mission. The last makes a Panzer III a Panzer IV, whose wheels are more (`--axles`). `--copy NAME` adds a second one instead.
Unpack `actors.bin` from the archive it is last in.

- A mission's scripts and `items.dat` (what lies in the vehicle) know it **by its name in the mission**. A changed vehicle keeps both; a copied one has neither.
- For a first test use the Tutorial: `mods/M2HB/Test_Range` is one without the scripts, with both Jeeps in the yard. Never commit a mission file of the game that we did not change.

## Testing in the game

Try it in the original game **and** in OpenHD2.

**A second version goes in without the first one's texture caches** (`Maps/<name>_*.DX*`), or the new model wears the old textures and looks as if its UVs were wrong:
[Weapon_Pipeline.md](Weapon_Pipeline.md) says more. The game must not run meanwhile.

| Look at | What it proves |
|---|---|
| The mission starts, the vehicle stands on its wheels, not above or in the ground | Required frames, hit zones, wheel radius, `CENTRE` |
| Walk around it at 3, 10, 20, 40 and 80 m | Levels without gaps or jumps; no hole where a part was forgotten |
| Lean against it and climb on it; shoot at it from each side | `SPECCOLL`, `matid` |
| Shoot at a second one until it blows up, from the front, the side and the rear | The hit model loads; hits needed as `armour_check.py` says; the wreck |
| Get into every seat and out again, beside a wall too | Seats, cameras, `CENTRE`; nobody gets stuck |
| Driver in first person: hands, view to the front (through a tank's slit too), inside, nothing cut away | `SWHEEL`, `LWC`, `RWC`, camera, inner faces |
| Drive: full speed, brake, reverse, a slope, rough ground, over an edge. Stand beside a tank and look at the track round sprocket and idler | Driving values, suspension, axles, tracks, `BODYCOL`, exhaust, brake lights |
| Drive against a wall, slowly and fast | Dents, glass, parts that fall off |
| Each gun: every seat, all limits, during the drive | [The weapon guide's table](Weapon_Pipeline.md#testing-in-the-game) |
| Shoot the driver and passengers | `SEAT` boxes in the hit zones |
| Shoot at the engine, then blow it up, with people in it and without | Zones, smoke, fuse, wreck: every part burnt, none in the wrong place |
| A soldier of the computer drives it | Size, driving values |
| Save and load, whole and as a wreck; a multiplayer game | State |

## What is not known yet

- What the normal and specular maps of many different vehicles in one mission cost. Only the Bedford, the Krupp, the Puma, the two Jeeps with the hood up, the M3 half-track, the ISU-152 (34 MB each: two files of 5.6 MB for each of three pictures, the last two with two small ones more), the Chariot (25 MB), the three Tigers, the two Panthers, the four Panzer IVs, the six Panzer IIIs, the three Shermans, the three Sd.Kfz. 222s, the two Sd.Kfz. 251s, the six Kübelwagen, the seven Opel Blitz and the four BMW R 75 (21 to 24 MB each, with highlights of half the size; the Kübelwagen's ten pairs are 70 MB together, the Opels' nine 63 MB and their gun's 27 MB, a BMW's two 14 MB, with the gun's mount 16), the wreck of Africa 2 (28 MB) and the US and the SAS Jeep (14 MB each, which the two with the M2HB share) have them so far.
- How many vertices and textures a mission with many new vehicles bears in the original game. Tried so far: a Jeep of 32,000 and one of 60,000, both on the same map.
- What `AI00` and `AI01` are for, and `HEAD` and `BALLAST`, which the code knows and no vehicle has.
- The meaning of the other driving values.
