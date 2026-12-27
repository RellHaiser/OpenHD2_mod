MG 42s: new models for the game's own stationary guns, and a carried one with the Gurttrommel 34

Stationary, in place of the game's (same names, item 33, same limits of aim; every mission that has them shows the new ones)
Models/w_mg42Crouch.4ds            on the Lafette 42
Models/w_mg42Stand.4ds, w_mg42Lie.4ds   on the bipod, the gunner standing or lying
Models/w_mg42MP.4ds                on the anti-aircraft tripod
Models/w_mg42*_f00_00.5DS          their shots: recoil, the belt moves on, a little shake
Maps/w_mg42laf, w_mg42lafm, w_mg42laflod (Lafette), w_mg42gnd, w_mg42tri, w_mg42gndlod (the others), w_mg42belt (all)

Carried, new: item 362
Models/w_mg42FPV.4ds, w_mg42.4ds, #FPVmg42Reload.5DS
Maps/w_mg42gun, w_mg42drum, w_mg42lod, wi_ge-mg42.bmp (the picture; the game's own MG 42 item uses that name too)
Tables/items.sav                   the installed table with item 362 added. The MG 42 belt (216) gets the weight, side and pouch of the MG 34's (201)
Tables/FpvAnims.sav                the GOG folder's table with the entry for 362
Tables_ItemMod_NWM/FpvAnims.sav    the same for HD2_ItemMod_NWM, whose table is a different one (its items.sav is the same as the GOG folder's)
Tables/OpenHD2/items.toml          201, 216, 309, 361 and 362 for OpenHD2, in place of the MG 34's file
mpmaplist.txt                      the installed list with item 362 allowed on Africa1, Africa3 and Arctic1, deathmatch and objectives; for testing
                                   Stationary guns: Africa1 objectives (Lafette, standing), Africa3 deathmatch (Lafette, lying), Arctic1 objectives (tower)

Must go    in Maps: wi_ge-mg42_1.565 (the game's copy of its old picture)
Players and host need the same item table.
Built by tools/build_mg42.py and tools/add_carried_mg42.py.
