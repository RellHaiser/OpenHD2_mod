The game's four hand grenades, with new models (overview.jpg)

Item  Grenade                        Models: first person, carried
60    No.69, Britain                 w_No69FPV, w_No69
61    Stielhandgranate 24, Germany   w_sthndgrFPV, w_sthndgr
62    Mills No.36, Britain           w_No36bFPV, w_No36b, with a blue band as the game's; w_No36aFPV and w_No36a, with a red one, are used by no item
63    Type 97, Japan                 w_97typeFPV, w_97type

They replace the game's files of the same names. No table and no animation changes, so everybody in a network game can have them or not. As large in the hand as the game's.
All four were held and thrown in the game in single player, Stielhandgranate and Type 97 also seen on the ground. Not tried: multiplayer.

Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried grenades have the specular map only. Nothing else needs them (60 MB)
Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder

Made by the scripts in tools/guns (no69, stielhandgranate, mills36, type97) from the shapes in source_models, the relief and shine by tools/gun_maps.py.
