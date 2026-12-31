The game's own rifles, its MP 44 and its double-barrelled shotgun, with new models at real size (overview.jpg)

Item  Gun                                        Models: first person, carried        Animations
4     Karabiner 98k                              w_98KFPV, w_98k                      #FPVK98*
13    Karabiner 98k with telescope               w_98ksFPV, w_98ks                    #FPVK98*
6     Lee-Enfield No.4                           w_LeeFPV, w_lee                      #FPVLee*, #FPVDeisle*
17    Lee-Enfield No.4 (T)                       w_LeesFPV, w_lees                    #FPVLee*, #FPVDeisle*
7     De Lisle                                   w_delisFPV, w_delisle                #FPVDeisle*
14    Springfield M1903A1                        w_springFPV, w_spring                #FPVSpringf*
15    Springfield M1903A1 with the Unertl        w_springoFPV, w_springo              #FPVSpringf*
8     Mosin-Nagant 91/30                         w_mosnagfpv, w_mosnag                #FPVMosin*
12    Arisaka Type 38                            w_arisFPV, w_arisaka                 #FPVArisaka*
16    Arisaka Type 97, the sniper's Type 38      w_s_arisFPV, w_s_arisaka             #FPVArisaka*
10    M1 Garand                                  w_garandfpv, w_garand                #FPVGarand*
11    M1 Carbine                                 w_m1carabFPV, w_m1carab              #FPVM1A1*
26    MP 44                                      w_44mpFPV, w_44mp                    #FPVSturm*
23    M30 Drilling, the Luftwaffe's survival gun w_sidebysideFPV, w_sidebyside        #FPVSBS*
262   Gewehr 43 (Sabre Squadron)                 w_g43fpv, w_g43                      d_#FPVG43*
263   MAS-36 (Sabre Squadron)                    w_masfpv, w_MAS                      d_#FPVMAS36*

They replace the game's files of the same names. No item changes, so everybody in a network game can have them or not. All were carried, aimed, fired and
reloaded in the game in single player. Not tried: multiplayer, the guns in other soldiers' hands from close by, and Tables.

Models     carried ones with four levels each. Models and animations belong together: both hands lie on our guns
Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. So far the bolt-action rifles have them. Nothing else needs them (132 MB)
Tables     OpenHD2\items.toml  only for OpenHD2 and its option "Aimed weapon tilt": how far the new front sights are from the eye. If there is an items.toml
           already, put these entries into it

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder
Goes with  First_Person_Arms: the hands were fitted to those arms

Real, and not
  Size       The game's rifles were up to 217 mm too short (Type 38) or too thick. These have the length of the real ones, so their muzzles reach further
  Sights     Aimed, the rifles are held up to 200 mm (Gewehr 43) further from the eye than in the game, so that a sight of real size leaves the target visible
  Wood       Every family has its own, from photos of the real ones: tools/woods.py
  Shotgun    The game's is carried by a German pilot. It is now the gun German pilots had, with two smooth barrels over a rifled one; the third barrel does not fire

Photos: the head of each script names what it was drawn from. None are in this repository.
Made by the scripts in tools/guns (k98k, lee_enfield, springfield, mosin, arisaka, garand, carbine, mp44, drilling, g43, mas36) from the shapes in source_models, the relief and shine by tools/gun_maps.py.
