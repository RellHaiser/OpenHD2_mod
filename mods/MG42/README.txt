MG 42s: new models for the game's own stationary guns, and a carried one with the Gurttrommel 34

Stationary, in place of the game's (same names, item 33, same limits of aim; every mission that has them shows the new ones)
Models/w_mg42Crouch.4ds            on the Lafette 42
Models/w_mg42Stand.4ds, w_mg42Lie.4ds   on the bipod, the gunner standing or lying. The lying one has the carried gun's Gurttrommel, as a box on the ground
                                   would have to go along when it turns
Models/w_mg42MP.4ds                on the anti-aircraft tripod
                                   In all four the part VIEW00 is the receiver's rear as the gunner sees it: the game draws nothing nearer than 10 cm
                                   to his eye. Only he sees it, and only in first person
Models/w_mg42*_f00_00.5DS          their shots: recoil, the belt moves on, a little shake
Models/w_mgkasten.4ds              the ammunition box for 250 rounds on the ground beside the other three, open and without its lid. They have it in their own models;
                                   this file is for tools/build_belts.py. Maps/w_mgkasten
Models/belt_mg42.4ds               a round of their belt, for OpenHD2,
                                   which hangs the belt from the gun to the box. It sways, gets shorter with the shots and is gone while the gun is
                                   reloaded. Without this file, and in the original game, the guns have their short fixed belt, beside the box.
                                   It needs the 250 rounds that Tables/OpenHD2/items.toml gives the game's belt (216), which the lying gun's drum then has too. With the game's own 75 the belt of the standing
                                   gun and the one on the tripod does not reach down to the box: it hangs free, and the box is empty
Maps/w_mg42laf, w_mg42lafm, w_mg42laflod (Lafette), w_mg42gnd, w_mg42tri, w_mg42gndlod (the others), w_mg42belt (all)

Carried, new: item 362
Models/w_mg42FPV.4ds, w_mg42.4ds, #FPVmg42*.5DS   the reload is ours, the others are copies of the game's Degtyarev's, whose names our DP-28 has
Maps/w_mg42gun, w_mg42drum, w_mg42lod, wi_ge-mg42.bmp (the picture; the game's own MG 42 item uses that name too)
Models/belt_gurt34.4ds             a round of the belt in its drum and the lying gun's, for OpenHD2, which shows the rounds that are left in the drum's opening. Without this file, and in
                                   the original game, the drum is empty. Maps/w_gurt34, w_mg34belt. The same files are in the mod MG34

Relief and shine, for OpenHD2 with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL renderer
Maps/*_normal.dds, *_specular.dds  beside the pictures of all these guns; the far levels (w_mg42laflod, w_mg42gndlod, w_mg42lod) have the
                                   specular map only. Nothing else needs them (53 MB)

Tables/items.sav                   the game's own table (PatchX01.dta) with items 362, the gun, and 446, its drum of 50 rounds, added. The game's MG 42 belt (216) stays as it is
Tables/FpvAnims.sav                the game's own table with the entry for 362. With more than one of these mods take mods/Tables_All.
Tables/OpenHD2/items.toml          201, 309, 361, 362, 369 and 446 for OpenHD2, in place of the MG 34's file, and 216, the stationary guns' belt, with 250 rounds.
                                   The guns of the half-tracks and of the Ju 88 in Africa 6 use it too
Text/<language>/TEXTY_MG42.txt     31309 and 31446, the names of the MG 34 and of the drum. Also in mods/Weapon_Names
mpmaplist.txt                      the game's own list with the test maps, and with item 362 allowed on Africa1, Africa3 and Arctic1, deathmatch and objectives; for testing
                                   Stationary guns: Africa1 objectives (Lafette, standing), Africa3 deathmatch (Lafette, lying), Arctic1 objectives (tower)

Must go    in Maps: wi_ge-mg42_1.565 (the game's copy of its old picture)
Players and host need the same item table.
Built by tools/build_mg42.py (the relief and shine with --maps) and tools/add_carried_mg42.py; the box by tools/build_mgbox.py, the round
in the drum by tools/build_drum_belt.py, and then the belts by tools/build_belts.py.
