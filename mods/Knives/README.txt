The game's two knives, with new models at real size (overview.jpg)

Item  Knife                                             Models: first person, carried
57    Fairbairn-Sykes fighting knife, third pattern     w_cknifefpv, w_cknife
56    German close-combat knife of 1942                 w_gerknifeFPV, w_gerknife

They replace the game's files of the same names; no tables are needed. Both were tried in the game in single player.

Models     #FPVKnife*  the animations both share: the hand closes round grips of real thickness, the game's were 16 mm thick
Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried models have the specular map only. Nothing else needs them (24 MB)

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder
Goes with  First_Person_Arms: the hands were fitted to those arms

Made by the scripts in tools/guns/knives from the shapes in source_models, the relief and shine by tools/gun_maps.py.
