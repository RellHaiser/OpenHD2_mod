MG 34 on the Lafette 34, a stationary gun of its own beside the MG 42 (second build: larger textures, more detail, new paint)

Models/w_mg34Crouch.4ds            the gun: 26,536 vertices near, then two farther levels (from 6 and 15 m). The gunner's hands are on the
                                   cradle's rear corners. The part VIEW00 is the receiver's rear as he sees it: the game draws nothing nearer than
                                   10 cm to his eye. Only he sees it, and only in first person
Models/w_mg34Crouch_f00_00.5DS     a shot, as before: recoil in the cradle, the belt moves on by a round
Models/belt_mg34.4ds               a round of its belt, for OpenHD2,
                                   which hangs the belt from the gun to the box on the ground. It sways, gets shorter with the shots and is gone while the gun
                                   is reloaded. Without this file, and in the original game, the gun has its short fixed belt, beside the box
                                   (Maps/w_mgkasten, the MG 42's)
Maps/w_mg34laf.bmp, w_mg34lafm.bmp 2048: gun, mount. w_mg34belt.bmp, w_mg34laflod.bmp 512: belt, far levels
Maps/w_mg34laf, w_mg34lafm, w_mg34belt _normal.dds and _specular.dds, w_mg34laflod_specular.dds
                                   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or
                                   OpenGL renderer. Nothing else needs them (23 MB)
Tables/items.sav                   the game's own table (PatchX01.dta) with item 361, "MG 34 Lafette" (mounted MG 42's figures and belt), item 369, the same
                                   with the drum (mods/MG34_Ground, mods/BMW_R75), and its MG 34 belt (201) as that drum of 50 rounds. With more than one of these mods take mods/Tables_All.
Text/<language>/TEXTY_MG34.txt     31309, the name
Tables/OpenHD2/items.toml          items 201, 216, 309, 361 and 369 for OpenHD2, without an items.sav. The belt (216) has 250 rounds there. The original game does not read it.
Missions/MG34_Test, mpmaplist.txt
                                   the game's deathmatch map Africa1 with four of its six MG 42s turned into MG 34s; for testing only.
                                   Only the two files that differ are here. For the rest see "The test maps" in ../README.md

When replacing the first build, delete the caches of its textures in Maps: w_mg34laf*, w_mg34belt* ending in .565 or .DX*
Players and host need the same item table.
In a mission: place w_mg34Crouch as w_mg42Crouch is placed, with the same ammunition (216).
Limits: 20 degrees up and down, 45 to each side (the MG 42: 30, 35 and 55).
Built by tools/build_mg34_lafette.py and tools/add_mounted_mg34.py, the box and the hanging belt by tools/build_belts.py after them.
