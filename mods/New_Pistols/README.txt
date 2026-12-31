Four pistols the game does not have: Beretta M1934, Walther P38, Browning Hi-Power, Pistolet Modele 1935 A

Item  Gun                                  Ammunition
411   Beretta M1934                        412, 7 rounds
413   Walther P38                          414, 8 rounds
415   Browning Hi-Power (Inglis No.2 Mk 1*)  416, 13 rounds
421   Pistolet Modele 1935 A               422, 8 rounds

Models     w_b34, w_p38, w_hp35, w_m35a: first person (FPV) and carried, four levels each
           #FPVBe34*, #FPVWp38*, #FPVHipw*, #FPVMl35*  their first-person animations: the game's for the Colt, changed to fit each gun
Maps       first person 2048, carried 1024; wi_* and ii_* the pictures for the inventory, 256 x 128
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. Nothing else needs them (49 MB)
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these eight items added
           FpvAnims.sav          the game's own table with the animations of 411, 413, 415 and 421 added. Everybody needs it
Text       english: the names, texts 31411 to 31422. Other languages: mods/Weapon_Names

Tables_with_MGs   OpenHD2\items.toml and FpvAnims.sav with the MG 42's, MG 34's and M2HB's items as well (mods/M2HB): take these two in place of the ones in Tables
                  when those guns are installed too

Weight, muzzle velocity and damage are ours, set beside the game's pistols. The game cannot aim pistols; the sights are lined up for it already.
All four were carried, fired and reloaded in the game in single player, with items.sav. Not tried: items.toml, multiplayer, and the new inventory pictures.
In multiplayer everyone needs the same item table.

Photos the shapes were drawn from (Wikimedia Commons): "FN Browning High Power (right side).png" and "(left side).png"; "Walther P38 1943 Whermacht.jpg", "Walther P.38 pistol.jpg";
"Beretta 34 (6825664724) noBG.jpg", "Beretta M1934-NMAH-AHB2015q028853.jpg"; "Pistolet SACM model 1935A", left and right.
Made by the scripts in tools/guns/pistols from the shapes in source_models, the relief and shine by tools/gun_maps.py.
