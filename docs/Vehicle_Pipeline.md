# Making vehicles

How to change a vehicle of the game, or add one, from a modelling tool (Sculta, Blender or another that writes `.glb`) to the game. Modelling, textures and the way
into a `.4ds` are the same as for a weapon and are described in [Making weapons](Weapon_Pipeline.md). This guide has what is different about a vehicle.

| | What is new | What stays |
|---|---|---|
| **V1: a gun** | the gun's frames in the vehicle's model, and in its wreck, hit zones and shadow | everything else: [A gun on a vehicle](Weapon_Pipeline.md#a-gun-on-a-vehicle) |
| **V2: new meshes** | the meshes and textures of a vehicle of the game | its frames, name, driving, and every mission it is in |
| **V3: a new vehicle** | a model under a name of its own | the frames of a donor, moved to fit; the driving values, taken from a similar vehicle; a mission has to place it |

The rule is the weapons': **the rig comes from a vehicle of the game, only the meshes are new.** Seats, wheels, collision, smoke, lamps and cameras are frames
with fixed names, and a vehicle without some of them is no vehicle for the game.

V1 is tried: `tools/build_m1919.py` and `tools/build_m2hb.py` did it on two Jeeps. So is V2, on the US Jeep and the Citroën 11 ([Example](#example-the-us-jeep)).
**V3 has not been done.** What is here about it comes from the code of OpenHD2_game (`src/game/vehicle_*.cpp`, `src/game/car_*.cpp`) and from measuring 35 of the game's vehicles, each with its companions.

- [The files](#the-files)
- [Limits](#limits)
- [The steps](#the-steps)
- [Example: the US Jeep](#example-the-us-jeep)
- [Example: the Citroën 11, a closed car](#example-the-citroën-11-a-closed-car)
- [The frames](#the-frames)
- [Hit zones](#hit-zones)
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
| `sla_x.4ds` | the shadow | no shadow (three of the game's have none) |
| `la_x_fSS_BB.5DS` | the shot of the gun at seat SS, barrel BB | the gun does not move |

**Take the files that the game loads.** A vehicle can be in more than one archive, and the last one wins (`Patch.dta` changes files of most vehicles).
`SabreSquadron.dta` has `la_opelAfK_duo`, which was not among the 35.

## Limits

| Whole vehicle, nearest level | The game's own | Suggested |
|---|---|---|
| Car | 2,200 to 3,000 vertices | up to 20,000 |
| Lorry, half-track | 3,000 to 5,200 | up to 25,000 |
| Tank | 3,200 to 6,600 | up to 30,000 |
| Each large gun on it | 2,700 to 2,900 (SAS Jeep, Opel with flak) | as a [mounted gun](Weapon_Pipeline.md#limits): up to 25,000, 30,000 at most |
| Wreck | 1,700 to 5,300 | up to 8,000 without its guns |
| Hit zones | 100 to 350 | the same: boxes |

- The suggestions are ours, not the engine's. Heavier has worked: the game's SAS Jeep with two new guns had 59,700 vertices, 9,000 of them the Jeep's; with our body it has 90,000. Our US Jeep has 32,900,
  9,300 of them its five wheels, and our Citroën 38,600. But a mission can have ten
  vehicles, so spend the vertices where the driver and passengers look (dashboard, steering wheel, bonnet, windscreen frame) and on the outline: wheels, wings, bows.
- One level of one mesh can have at most 65,535 vertices.
- **Levels.** The game's have three or four. Cars change at about 8 to 16 m and 16 to 33 m, lorries at 15 to 25, 40 to 50 and 70 m, tanks at 11 to 16, 22 to 35 and 34 to 45 m. With a fine
  nearest level make the second about a third of it, then an eighth and a twentieth. The file holds the distance squared, and 0 for the last level.
- Every part has levels of its own. Give neighbouring parts the same distances, or gaps show between them. Thin parts (bows, rods, mirrors) tear when they are
  decimated: use simple rods and hulls for them.
- **Textures:** the game's have 22 to 35 for each vehicle, mostly 64×64 to 256×256. Fewer and larger is better for us: one of 2048×2048 for the body, one for wheels and chassis, one of
  1024×1024 for the inside, a small one for the far levels, and one with holes or glass. Mean brightness of the game's: 0.23, most between 0.13 and 0.44. As for the weapons, light and dirt are
  painted in. Glass and lamps' glow have an opacity map (`alpha_map`); no vehicle uses the material's own opacity.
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
| `AXIS00` mesh | An axle, from the right wheel to the left one. The mesh is 1 m long, from 0 to 1 along its own z, and the game stretches it. `AXISL00`, `AXISR00`: half an axle, from its own place to the wheel. `[x y z]` moves it, in cm |
| `STRIPL`, `STRIPR` meshes | Tracks, one level, at the top of the model. The vertices below a wheel's middle and within 5 cm of it along the vehicle follow that wheel, so put a row of vertices under each one. The texture runs along **u** as the vehicle moves |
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
| `LIGHTRE00` | Headlight. **Nothing in the game's code switches headlights on**, so its glow and its `PROJECTOR` (two lamps below it, three textures in the property) are never seen. Keep them as the donor has them |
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
- A gun keeps the direction in which the gunner left it. A barrel that droops in the wreck droops from there, so try it at the lowest aim too.
- A part that fell off before stays off.

Burnt textures: the game's have a mean brightness of 0.09, most between 0.05 and 0.15, and one of them (`cla_crash01.bmp`) is on 25 of the 35 wrecks. Ours can be the vehicle's own texture, darkened and with rust, at a quarter of the size.

`vehicle_check.py` names the meshes that are never shown, guns that stay new, with `--like` every new part without a burnt mesh, and parts that appear elsewhere than in the file.

## The shadow

`sla_x.4ds` is a model of a few closed boxes and hulls, 200 to 800 vertices, one level, standing where the vehicle does. A tall new part (a gun, bows, a roof) needs a box there:
`build_shadow` in `tools/build_m2hb.py` adds one.

## Driving values

Mass, engine, gears, steering, suspension, tyres, centre of mass and engine sounds are **not in the model**. Each vehicle in each mission has its own copy, in the mission's `actors.bin`.

- **V2 needs none of it**, as long as wheels and `CENTRE` stay as they were.
- **V3 takes the block of a similar vehicle**, with the same number of axles. The file has room for 12.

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
| Sherman | 25,000 | 0.50, 0.20, 0.55 | 3 |
| Tiger | 60,000 | 0.50, 0.25, 0.40 | 4 |

Some vehicles in the missions have a block that fits something else: `Jeep2` of the Tutorial has 1,400 kg and no engine sound, and one Panzer III has the same. Copy from one whose mass is as in the table.

There is no tool here yet to change single values in a block.

## Placing it in a mission

```
python tools/place_vehicle.py actors.bin
python tools/place_vehicle.py actors.bin OUT/actors.bin --car Jeep --model la_new --at 22 -0.25 15.6 --turn 90
python tools/place_vehicle.py actors.bin OUT/actors.bin --car Jeep --model la_new --like AFRICA1/actors.bin:la_Jeepsas_01
```

The first line lists the vehicles. The second gives one of them another model and place, the third also the driving values of a vehicle in another mission. `--copy NAME` adds a second one instead.
Unpack `actors.bin` from the archive it is last in.

- A mission's scripts and `items.dat` (what lies in the vehicle) know it **by its name in the mission**. A changed vehicle keeps both; a copied one has neither.
- For a first test use the Tutorial: `mods/M2HB/Test_Range` is one without the scripts, with both Jeeps in the yard. Never commit a mission file of the game that we did not change.

## Testing in the game

Try it in the original game **and** in OpenHD2.

| Look at | What it proves |
|---|---|
| The mission starts, the vehicle stands on its wheels, not above or in the ground | Required frames, hit zones, wheel radius, `CENTRE` |
| Walk around it at 3, 10, 20, 40 and 80 m | Levels without gaps or jumps; no hole where a part was forgotten |
| Lean against it and climb on it; shoot at it from each side | `SPECCOLL`, `matid` |
| Get into every seat and out again, beside a wall too | Seats, cameras, `CENTRE`; nobody gets stuck |
| Driver in first person: hands, view to the front, inside, nothing cut away | `SWHEEL`, `LWC`, `RWC`, camera, inner faces |
| Drive: full speed, brake, reverse, a slope, rough ground, over an edge | Driving values, suspension, axles, tracks, `BODYCOL`, exhaust, brake lights |
| Drive against a wall, slowly and fast | Dents, glass, parts that fall off |
| Each gun: every seat, all limits, during the drive | [The weapon guide's table](Weapon_Pipeline.md#testing-in-the-game) |
| Shoot the driver and passengers | `SEAT` boxes in the hit zones |
| Shoot at the engine, then blow it up, with people in it and without | Zones, smoke, fuse, wreck: every part burnt, none in the wrong place |
| A soldier of the computer drives it | Size, driving values |
| Save and load, whole and as a wreck; a multiplayer game | State |

## What is not known yet

- Whether V3 works as described.
- How many vertices and textures a mission with many new vehicles bears in the original game. Tried so far: a Jeep of 32,000 and one of 60,000, both on the same map.
- Whether the direction of a track's texture matters (u is moved, but the sign was not compared with a drive).
- What `AI00` and `AI01` are for, and `HEAD` and `BALLAST`, which the code knows and no vehicle has.
- The names of all driving values, and a tool to change them.
