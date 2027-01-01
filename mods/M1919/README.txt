Browning M1919A4: new models for the stationary guns, and for the SAS Jeep with the one on it

In place of the game's own (same names, item 34, same limits of aim; every mission that has them shows the new ones)
Models/w_1919Crouch.4ds            on the M2 tripod, the gunner crouches: 24,491 vertices near, then three coarser levels (6, 15, 32 m)
Models/belt_m1919.4ds              a round of their belt, for OpenHD2, which hangs the belt from each of these guns to its ammunition box: on the ground beside the
                                   gun, where the gunner stands and on the Jeep on the gun's tray. It sways, gets shorter with the shots and is gone while the
                                   gun is reloaded. Without this file, and in the original game, the guns have their short fixed belt, beside the box
Models/la_Jeepsas.4ds              the SAS Jeep, body and gun: about 60,000 vertices near, 33,000 of them the Jeep's, then three coarser levels
Models/cla_jeepsas.4ds             its wreck, with the burnt gun
Models/sla_Jeepsas.6ds             its shadow, made from its simplest level (tools/own_shadow.py)
Models/*_f0N_00.5DS                their shots: small recoil, the bolt's handle and the belt move, a little shake

For missions to place, as in the older mod HD2_M1919_FrontSights (same names, poses and limits)
Models/w_1919Lie.4ds               low tripod, the gunner lies: 25,015
Models/w_1919Stand.4ds             long legs, the gunner stands: 24,498
Tables/anim.sav                    the game's own table with the lying gunner's pose at this gun, which is empty there; only w_1919Lie needs it

Maps/w_m1919gun, w_m1919mnt (2048), w_m1919belt (512), w_m1919lod (far levels), w_m1919bur, w_m1919bul (the wreck's)
Maps/w_m1919san, w_m1919sal        the gun's bracket on the Jeep in the Jeep's sand paint, near and far
Maps/la_sasjeep, la_sasjeepm (2048), la_sasjeepl (far levels), cla_sasjeep (the wreck)
                                   all new names: no texture of the game is replaced
Maps/w_m1919*_normal.dds, *_specular.dds
                                   relief and shine of the gun and its mounts for OpenHD2, with its option "Normal and specular maps" (off
                                   by default) and the SDL_GPU or OpenGL renderer; the far levels have the specular map only, the wreck none.
                                   Nothing else needs them (35 MB)
Maps/la_sasjeep*_normal.dds, *_specular.dds
                                   the same for the Jeep's body, wheels and seats, near level only (14 MB)

Where to see them   tripod: Tutorial, Sicily 2, Normandy 3 (multiplayer)
                    Jeep: Africa 1 to 3, Libya 1 to 3, Burgundy 3
Test_Range                         a Tutorial with both the lying gun (on the ground ahead of the start) and the standing one (in the
                                   firing range), its doors open and its scripts off; for testing only: Missions/TUTORIAL and Scripts/TUTORIAL

The game's own and unchanged: frames, driving, seats, hit zones (DMla_Jeepsas).
overview_SAS_Jeep.jpg shows its new body; overview.png still has the old one.
Tried in the game.

Built by tools/build_m1919.py (the relief and shine with --maps); the Jeep's body, with its relief and shine, by tools/build_jeep.py --jeep sas, from source_models/JeepMB.sculta, JeepMB_moving.sculta
and JeepSAS.sculta. The hanging belt and its box by tools/build_belts.py, after build_m1919.py.
