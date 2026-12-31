The game's own light machine guns, with new models at real size (overview.jpg)

Item  Gun            Models: first person, carried    Animations
19    ZB vz. 26      w_26ZBfpv, w_26ZB                #FPVZb26*, new names: see Tables
28    BAR M1918      w_barFPV, w_Bar                  #FPVBar*
29    Bren Mk 1      w_brenFPV, w_bren                #FPVBren*
31    DP-28          w_degFPV, w_deg                  #FPVDp28*, new names: see Tables

They replace the game's files of the same names; no item changes. All were carried, aimed, fired and reloaded in the game in single player. Not tried: multiplayer.

Models     carried ones with four levels each. Models and animations belong together
Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. Nothing else needs them (49 MB)
Tables     FpvAnims.sav          NEEDED: the game's own with two entries changed, so that the ZB 26 and the DP-28 have animations of their own. The game's ZB 26 borrows the
                                 Bren's, in which the hands lie on our Bren now; our MG 34 and MG 42 with a drum borrow the game's DP-28's, #FPVDekt*, which must stay
                                 as they are: delete those of an older version of this folder. With other mods of this repository take the one in mods/Tables_All instead
           OpenHD2\items.toml   only for OpenHD2 and its option "Aimed weapon tilt": how far the new front sights are from the eye

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder
Goes with  First_Person_Arms: the hands were fitted to those arms

Real, and not
  Left hand  It holds these guns from below, in front of the magazine; the game shows no left hand on them
  Legs       They stay down, as on the game's guns, with the feet at the game's height
  Sights     The Bren's drum sight is 8 mm higher and its front sight 6 mm lower than the real ones, or the magazine and the sight hide the target
  BAR        The M1918 of 1918: no legs, no shoulder rest

Made by the scripts in tools/guns (zb26, bar, bren, dp28) from the shapes in source_models, the relief and shine by tools/gun_maps.py.
