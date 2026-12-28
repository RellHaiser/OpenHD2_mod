Seven rifles and carbines the game does not have (overview.jpg)

Item  Gun                                Ammunition                Made from the item of
405   Lee-Enfield No.5                   the Lee-Enfield's         the Lee-Enfield No.4; slower bullet, a little less accurate
407   M2 Carbine, automatic              408, 30 rounds (new)      the M1 Carbine; fires and is handled like the MP 44
409   M1A1 Carbine, folding stock        the M1 Carbine's          the M1 Carbine
426   Mosin-Nagant 91/30 with PU sight   the Mosin-Nagant's        the scoped Springfield; damage and sound of the Mosin-Nagant
458   SMLE No.1 Mk III                   the Lee-Enfield's         the Lee-Enfield No.4
460   Springfield M1903A3                the Springfield's         the Springfield
461   Springfield M1903A4, scoped        the Springfield's         the scoped Springfield

Models     w_no5, w_m2car, w_m1a1, w_mospu, w_smle, w_spr03a3, w_spr03a4: first person (fpv) and carried, four levels each
           #FPVM2C*, #FPVM1Fo*, #FPVMosP*, #FPVSprAt* (M1903A3), #FPVSprAf* (M1903A4)  their first-person animations
           #FPVLee*, #FPVDeisle*  the No.5 and the SMLE use the No.4's and the De Lisle's: the same files as in mods/Rifles. They move the hands of the game's No.4
           and De Lisle too, so take mods/Rifles with them
Maps       first person 2048, carried 1024; wi_*, ii_* the pictures for the inventory, 256 x 128
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these items added
           FpvAnims.sav          the game's own table with their animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       english: the names, texts 31405 to 31461. Other languages: mods/Weapon_Names

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder
Goes with  First_Person_Arms: the hands were fitted to those arms

All were carried, aimed, fired and reloaded in the game in single player, with items.sav. Not tried: items.toml, multiplayer. In multiplayer everyone needs the same item table.
The PU rifle is loaded with single rounds, because the telescope is in the way of a clip.

Made by the scripts in tools/guns (lee_enfield, springfield, mosin, carbine) from the shapes in source_models.
