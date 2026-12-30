10.5 cm leFH 18/40: a new model for the game's "17mm kanon" (item 41), green and in the snow

The game calls it a 170 mm cannon, but its model is a simple leFH 18/40, the light field howitzer on the carriage of the PaK 40, with the pneumatic
wheels that the Czech army gave it after the war. This one has the war's spoked steel wheels, and it is as large as the real one: 2.10 m wide instead of 1.42.
Same names, item and limits of aim as the game's: every mission that has the gun shows the new one, and no table changes.
In the game it is one of the objectives in the Ardennes (Ardens1_obj), three in the snow; the green one is only in missions made by players.

Models/la_kan17mm.4ds, la_kan17mmW.4ds          green and in the snow: about 58,300 vertices near, then four coarser levels (8, 20, 45, 110 m)
Models/la_kan17mm*_f00_00.5DS                   the shot: the barrel runs back 80 cm and out again, the gun hops, a little shake; then the breech opens,
                                                the case slides out along the cradle, and the breech closes
Models/cla_kan17mm.4ds, cla_kan17mmW.4ds        the wrecks, one wheel off. The game had none for the green gun
Models/sla_kan17mm.6ds, sla_kan17mmW.6ds        what throws the shadow. The game's gun had none
Maps/la_lefh18g1 to g4, w1 to w4 (2048)         the nearest level, green and snow: barrel, shield, cradle, carriage and wheels
Maps/la_lefh18ga to gd, wa to wd                the other levels (2048, 1024, 512, 256)
Maps/cla_lefh18a, b, d                          the wrecks'
Maps/la_lefh18*_normal.dds, *_specular.dds      relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU
                                                or OpenGL renderer; the far levels have the specular map only, the wrecks none. Nothing else needs them (71 MB)
Text/<language>/LEFH18.txt                      the gun's name instead of "170mm cannon". The game takes the first text it finds for a number, and reads
                                                this file before its own TEXTY.txt

Not as the real gun, for the game's gunner: he does all the work alone, the trails are spread by 40 degrees a side, and the whole gun turns with its
wheels, as the game's does. The cradle is 20 cm shorter behind, or it would be in the ground at the 50 degrees that the snow gun reaches.
Models that a mission brings along under names of its own (la_kan17mmEv, kan170_tow) stay as they are.

To go back to the game's gun, delete these files: it is in Patch.dta and models.dta.
Built by tools/build_lefh18.py (the relief and shine with --maps).
