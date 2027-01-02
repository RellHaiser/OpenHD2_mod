MG 34 with Gurttrommel 34 - test copy for item 309 (second build: larger textures, more detail, new paint)

Made from MG34 and Gurttrommel34 by tools/build_mg34.py, the reload by tools/build_mg34_reload.py. The frames (rig) and the
arms' pose are those of the game's Degtyarev. No mesh, texture or picture comes from the old MG 34.

Models     w_mg34FPV.4ds 23,889 vertices; w_mg34.4ds 2,863 / 828 / 389 / 248 (levels change at 5, 12 and 25 m)
           #FPVmg34*.5DS: the reload is ours, the others are copies of the game's Degtyarev's, whose names our DP-28 has (mods/Light_Machine_Guns)
Maps       w_mg34gun.bmp 2048, w_mg34drum.bmp 1024, w_mg34lod.bmp 1024, wi_ge-mg34.bmp (inventory)
           w_mg34gun, w_mg34drum _normal.dds and _specular.dds, w_mg34lod_specular.dds: relief and shine for OpenHD2, with its
           option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL renderer. Nothing else needs them (15 MB)
           belt_gurt34.4ds with w_gurt34 and w_mg34belt: a round of the belt in the drum, for OpenHD2, which shows the rounds that are left in the drum's
           opening. Without this file, and in the original game, the drum is empty. The mods MG42 and BMW_R75 use it too
Tables     OpenHD2\items.toml   items 201, 216, 309, 361 and 369 for OpenHD2
           items.sav             for the original game: its own table (PatchX01.dta) with item 309 added, and its MG 34 belt (201) as the drum of 50 rounds
           FpvAnims.sav          the game's own table with the gun's animations added. Everybody needs it, the one of this version
           With more than one of these mods take mods/Tables_All.
Text       31309, the name, in every language. Also in mods/Weapon_Names

Replaces   the files of the same names
Must go    Maps\ caches of the old ones: wi_ge-mg34_1.565, and any w_mg34gun_*, w_mg34drum_*, w_mg34lod_* .565 or .DX*
Stays      Sounds, Maps\ii_ge-mg34-m_1.565 (the game's ammunition picture)

The values are the Degtyarev's, its spread too. Built into the tables by tools/add_carried_mg34.py.
The drum's belt: tools/build_drum_belt.py makes its round, tools/build_belts.py marks its way in w_mg34FPV.4ds (after build_mg34.py).
