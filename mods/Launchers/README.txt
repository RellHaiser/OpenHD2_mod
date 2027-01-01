The game's three anti-tank weapons, with new models (overview.jpg)

Item  Weapon                                          Models: first person, carried
39    Bazooka M9 (the game calls it M1)               w_bazookFPV, w_bazooka; its rocket (206) w_bazammo
38    Panzerfaust 60                                  w_panzerFPV, w_panzer
264   Panzerschreck, with shield (Sabre Squadron)     w_pschrek_fpv, w_panschr

They replace the game's files of the same names. No table and no animation changes, so everybody in a network game can have them or not.
All three were carried, aimed and fired in the game in single player, bazooka and Panzerschreck reloaded too. Not tried: against a tank, multiplayer.

Sights     The eye looks where the game's looks. Through the Panzerfaust's middle window that is 5 mm above its lower edge; on the edge itself the bar would hide the target
Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried models have the specular map only. Nothing else needs them (36 MB)
Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder

Made by the scripts in tools/guns/launchers from the shapes in source_models, the relief and shine by tools/gun_maps.py.
