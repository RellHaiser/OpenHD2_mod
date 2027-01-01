7.5 cm PaK 40: a new model for the game's own anti-tank gun (item 259)

Same names, item and limits of aim as the game's: every mission that has a PaK 40 shows the new one, and no table changes.
In the game it is on Sicily 1 and 2, single and co-operative, and on Alps 3 objectives.

Models/la_Pak40.4ds           about 52,000 vertices near, then four coarser levels (8, 20, 45, 110 m)
Models/la_Pak40_f00_00.5DS    the shot: the barrel runs back 70 cm and out again, the breech opens, the case flies out, the gun hops, a little shake
Models/Cla_Pak40.4ds          the wreck, one wheel off
Maps/la_pak40n1 to n4 (2048)  the nearest level: barrel, shield, cradle, carriage and wheels
Maps/la_pak40na to nd         the other levels (2048, 1024, 512, 256)
Maps/cla_pak40na, nb, nd      the wreck's
Maps/la_pak40n*_normal.dds, *_specular.dds
                              relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL renderer;
                              the far levels have the specular map only, the wreck none. Nothing else needs them (35 MB)

Not as the real gun, for the game's gunner: the trails are spread by 45 degrees a side instead of 32, and the guard beside the breech is 36 mm
farther in. He crouches with a hand on each handwheel, and his leg and arm would go through them. The whole gun turns with its wheels, as the
game's does. The lower shield has a recess for the cradle, which would go through it when the gun is aimed down.

To go back to the game's gun, delete these files: it is in SabreSquadron.dta.
Built by tools/build_pak40.py (the relief and shine with --maps).
