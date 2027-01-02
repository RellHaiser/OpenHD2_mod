Three stationary MG 34s, two with a belt and one with a drum, beside the MG 42s they were made for

Models/w_mg34Stand.4ds   on its bipod, the gunner stands (as w_mg42Stand, the trenches of Africa 1): 19,515 vertices near
Models/w_mg34Lie.4ds     on its bipod, the gunner lies (as w_mg42Lie, Africa 3 and 4): 22,124. It has the carried gun's Gurttrommel,
                         as a box on the ground would have to go along when it turns
Models/w_mg34MP.4ds      on the anti-aircraft tripod (as w_mg42MP, the towers of Arctic 1; also Arctic 3, Czech 4): 23,835
                         each with four levels (from 6, 15 and 32 m) and a shot, *_f00_00.5DS. In all three the part VIEW00 is the receiver's rear as the
                         gunner sees it: the game draws nothing nearer than 10 cm to his eye. Only he sees it, and only in first person
Models/belt_mg34.4ds     a round of their belt, for OpenHD2, which hangs the belt from the other two to the box beside them. It sways, gets shorter with the
                         shots and is gone while the gun is reloaded. Without this file, and in the original game, the guns have their short fixed
                         belt, beside the box (Maps/w_mgkasten, the MG 42's)
Models/belt_gurt34.4ds   a round of the belt in the lying gun's drum, for OpenHD2, as in the mod MG34. Its Maps, w_gurt34 and the drum's, w_mg34drum and
                         w_mg34lod, are the same files as there too
Maps/w_mg34gnd.bmp 2048 (gun, bipod), w_mg34tri.bmp 1024 (tripod), w_mg34gndlod.bmp 512 (far levels),
     w_mg34belt.bmp 512, the same file as the Lafette gun's
Maps/w_mg34gnd, w_mg34tri, w_mg34belt _normal.dds and _specular.dds, w_mg34gndlod_specular.dds
     relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
     renderer. Nothing else needs them (15 MB). The MG 34 on our BMW R 75's sidecar has the same pictures and gets them too
Tables/items.sav, Tables/OpenHD2/items.toml     the same as the Lafette gun's package. The standing gun and the one on the tripod are item 361 with
     the MG 42's belt (216), which has 250 rounds in OpenHD2. The lying gun is item 369, the same but for its drums of 50 (201)
Missions, mpmaplist.txt                         three maps for testing only, the game's own with all their MG 42s turned into MG 34s.
     Only the two files that differ are here. For the rest see "The test maps" in ../README.md
     MG34_Stand   Africa1, objectives   5 standing guns, 6 on the Lafette
     MG34_Lie     Africa3, deathmatch   1 lying, 1 on the Lafette
     MG34_Tower   Arctic1, objectives   7 on the tripod

Needs the Lafette gun's package (items 361 and 369, and on two of the maps its model). Players and host need the same item table.
In a mission: place them as the MG 42 of the same kind is placed, with its ammunition (216), but the lying one with 201; tools/add_mounted_mg34.py place does it.
Limits of aim: the MG 42's. Built by tools/build_mg34_ground.py, the boxes and the hanging belts by tools/build_belts.py after it.
