The game's mines and charges, with new models (overview.jpg)

Item  What it is                     Models: first person, carried
66    Clam Mk III                    w_chargefpv, w_charge
67    Explosives bag                 d_explbagfpv, d_explbag
68    Dynamite with clock            w_dynamitefpv, w_dynamite
70    S-mine 35                      w_antimanfpv, w_antiman
71    Tellermine 42                  w_antitankfpv, w_antitank
251   Limpet mine                    d_magmineFPV, d_magmine

They replace the game's files of the same names. No table and no animation changes, so everybody in a network game can have them or not. As large as the game's.

Tried in the game in single player: the two mines held and laid, the Clam held. The dynamite, the bag and the limpet can be used only where a mission wants them; they were
seen in the hands with a trial item, not at such a place. Not tried: any of the four charges fixed to its target, a mine going off, multiplayer.

Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried models have the specular map only. Nothing else needs them (72 MB)
Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder

Limpet, Clam, dynamite and bag were drawn after the game's own, the mines after photos. Made by the scripts in tools/guns/explosives from the shapes in source_models, the relief and shine by tools/gun_maps.py.
