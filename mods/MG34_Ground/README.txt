Three stationary MG 34s with a belt, beside the MG 42s they were made for

Models/w_mg34Stand.4ds   on its bipod, the gunner stands (as w_mg42Stand, the trenches of Africa 1): 15,986 vertices near
Models/w_mg34Lie.4ds     on its bipod, the gunner lies (as w_mg42Lie, Africa 3 and 4): 15,770
Models/w_mg34MP.4ds      on the anti-aircraft tripod (as w_mg42MP, the towers of Arctic 1; also Arctic 3, Czech 4): 20,306
                         each with four levels (from 6, 15 and 32 m) and a shot, *_f00_00.5DS
Models/belt_mg34.4ds     a round of their belt, for OpenHD2, which hangs the belt from the gun to the box beside it. It sways, gets shorter with the
                         shots and is gone while the gun is reloaded. Without this file, and in the original game, the guns have their short fixed
                         belt, beside the box. The box (Maps/w_mgkasten, the MG 42's) is meant for 250 rounds. With the 50 of item 201 the belt
                         of the standing gun and the one on the tripod does not reach it: it hangs free, and the box is empty
Maps/w_mg34gnd.bmp 2048 (gun, bipod), w_mg34tri.bmp 1024 (tripod), w_mg34gndlod.bmp 512 (far levels),
     w_mg34belt.bmp 512, the same file as the Lafette gun's
Maps/w_mg34gnd, w_mg34tri, w_mg34belt _normal.dds and _specular.dds, w_mg34gndlod_specular.dds
     relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
     renderer. Nothing else needs them (15 MB). The MG 34 on our BMW R 75's sidecar has the same pictures and gets them too
Tables/items.sav, Tables/OpenHD2/items.toml     the same as the Lafette gun's package: all of them are item 361, ammunition 201
Missions, mpmaplist.txt                         three maps for testing only, the game's own with all their MG 42s turned into MG 34s.
     Only the two files that differ are here. For the rest see "The test maps" in ../README.md
     MG34_Stand   Africa1, objectives   5 standing guns, 6 on the Lafette
     MG34_Lie     Africa3, deathmatch   1 lying, 1 on the Lafette
     MG34_Tower   Arctic1, objectives   7 on the tripod

Needs the Lafette gun's package (item 361, and on two of the maps its model). Players and host need the same item table.
In a mission: place them as the MG 42 of the same kind is placed, with item 201 as ammunition; tools/add_mounted_mg34.py place does it.
Limits of aim: the MG 42's. Built by tools/build_mg34_ground.py, the boxes and the hanging belts by tools/build_belts.py after it.
