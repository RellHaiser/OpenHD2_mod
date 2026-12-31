The game's own pistols, with new models: M1911A1, TT-33, P08 with and without silencer, Enfield No.2, Nambu Type 14, Webley signal pistol

They replace the game's files of the same names; no tables are needed. All were carried, fired and reloaded in the game in single player.
Not tried: multiplayer, and the guns in other soldiers' hands from close by.

Models     first person: w_coltfpv, w_tokarevfpv, w_paraFPV, w_parasil_fpv, w_enfieldfpv, w_taishofpv, w_flaregunfpv.4ds
           carried, four levels each: w_colt, w_tokarev, w_para, w_parasil, w_enfield, w_taisho, w_flare.4ds
           #FPVColt*, #FPVTok*, #FPVParab*, #FPVEnfield*, #FPVTaisho*, d_#FPVFlare*  the game's first-person animations, changed to fit our guns: the hand lies on
           the grip and the finger on the trigger, magazines, slides, hinges and rounds move where ours have them. Models and animations belong together
Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. Nothing else needs them (85 MB)

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder
Goes with  First_Person_Arms: the hands were fitted to those arms. With the game's own arms they fit nearly as well (skin within 2.6 mm)

Made by the scripts in tools/guns from the shapes in source_models, the relief and shine by tools/gun_maps.py.
