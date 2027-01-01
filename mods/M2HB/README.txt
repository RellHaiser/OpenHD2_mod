Browning M2HB: stationary guns and two Jeeps, for missions to place (item 36)

On the M3 tripod
Models/w_M2Crouch.4ds              the gunner crouches: about 29,000 vertices near, then three coarser levels (6, 15, 32 m)
Models/w_M2Lie.4ds                 flat legs, the gunner lies
Models/w_M2Stand.4ds               long legs with spreader bars, the gunner stands
On the M31 pedestal between the front seats, the gunner on the middle of the rear bench
Models/la_jeepM2H.4ds              the US Jeep with the body of the mod US_Jeep, windscreen up: about 63,000 vertices near, 25,000 of them the gun's
Models/la_JeepsM2.4ds              the SAS Jeep of the mod M1919, with its M1919A4 at the front passenger too: about 90,000 vertices near,
                                   57,000 of them the guns' and their mounts'
Models/belt_m2hb.4ds               a round of its belt, for OpenHD2, which moves the belt itself: it comes up out of the box, where the rounds go down with the shots,
                                   and its end runs out. Without this file, and in the original game, the belt is fixed and the box stays full.
                                   la_JeepsM2's M1919A4 also needs belt_m1919.4ds of the mod M1919
Models/cla_, DMla_*.4ds            their wrecks and damage models
Models/sla_*.6ds                   their shadows, made from their simplest level (tools/own_shadow.py)
Models/*_fNN_00.5DS                the shots: a small recoil, the belt moves, a link flies out, a little shake

Same names as the older mods HD2_M2_Browning and HD2_JeepM2HB (la_JeepsM2 is new): these files replace theirs.

Tables/items.sav                   the game's own table (PatchX01.dta) with one change: item 36 uses the MG 42's poses. Only the stationary guns need it.
                                   With more than one of these mods take mods/Tables_All.
Tables/OpenHD2/items.toml          the same for OpenHD2

Maps/w_m2hbgun, w_m2hbmnt (2048), w_m2hbbelt, w_m2hblod (far levels), w_m2hbbur, w_m2hbbul (the wrecks')
Maps/w_m2hbsan, w_m2hbsal          the pedestal in the SAS Jeep's sand paint, near and far
Maps/w_m2hb*_normal.dds, *_specular.dds
                                   relief and shine of the gun and its mounts for OpenHD2, with its option "Normal and specular maps" (off
                                   by default) and the SDL_GPU or OpenGL renderer; the far levels have the specular map only, the wrecks
                                   none. Nothing else needs them (35 MB)
Needed from the mod M1919          Maps/w_m1919*.bmp, *sasjeep*.bmp, for la_JeepsM2 and its wreck
Needed from the mod US_Jeep        Maps/*.bmp, for la_jeepM2H and its wreck
                                   (the .dds files beside them give both Jeeps' bodies their relief and shine)

In a mission    a static weapon with one of the w_M2 models, item 36 and boxes of item 203 in its store; a car with one of the Jeeps, boxes
                of 203 in its store (la_JeepsM2: also 202). la_jeepM2H has as many letters as la_jeepuvj, la_JeepsM2 as la_Jeepsas.
Limit           The original game lets only one seated gunner of a vehicle hold his gun. In la_JeepsM2 that is the M2HB's; the one at the
                M1919A4 aims and shoots as usual with his hands in his lap.
Test_Range      a Tutorial with all five in the yard ahead of the start, its scripts off and the range's doors open. For testing only.

overview_US_Jeep.jpg and overview_SAS_Jeep.jpg show the Jeeps' new bodies; overview.jpg still has the old ones.
Both Jeeps were tried in the game's Tutorial.

Built by tools/build_m2hb.py (the relief and shine with --maps), the moving belt by tools/build_belts.py after it.
