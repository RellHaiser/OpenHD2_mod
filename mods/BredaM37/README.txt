Breda M37: the Italian heavy machine gun, for missions to place (items 363 and 217)

Models/w_BredaCrouch.4ds           on its tripod, the gunner crouches: about 25,000 vertices near, then three coarser levels (6, 15, 32 m)
Models/w_BredaLie.4ds              the tripod laid flat, the gunner lies
Models/w_BredaStand.4ds            on a mast, as against aircraft, the gunner stands
Models/w_Breda*_f00_00.5DS         the shot: a small recoil, the strip moves on by a round, a little shake
Models/strip_breda37.4ds           for OpenHD2: the strip with a round and a case, which slides through the gun as it fires and shows what is left
Maps/w_bredastrip (1024)           its texture, with relief and shine
Maps/w_bredagun, w_bredamnt (2048) the gun and the mount; w_bredaloda, b, c the coarser levels
Maps/w_breda*_normal.dds, *_specular.dds
                                   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                   renderer; the coarser levels have the specular map only. Nothing else needs them (16 MB)
Maps/wi_it-breda37, ii_it-breda37-m   the pictures of the gun and its strip in the inventory
Text/<language>/TEXTY_BREDA.txt    their names

Tables/items.sav                   the game's own table (PatchX01.dta) with items 363, the gun, and 217, a strip of 20 rounds
Tables/OpenHD2/items.toml          the same for OpenHD2

The gun fires 450 rounds a minute and is reloaded every 20. Damage, range, reloading time and sounds are the Type 92's, the gunner's poses the MG 42's.
As in the real gun, the empty cases go back into the strip, which leaves on the right: none fly. The original game shows a fixed strip that
moves on by a round and back.
The bent bar under the frame turns with the gun, so it leaves its slot in the tripod when the gun is turned far to the side.

In a mission    a static weapon with one of the w_Breda models, item 363 and strips of item 217 in its store
Test_Range      a Tutorial with all three in the yard ahead of the start, its scripts off and the range's doors open. For testing only.

Built by tools/build_breda37.py and tools/build_strips.py (the relief and shine with --maps) and tools/add_breda37.py.
