One set of tables for everything in this repository that needs a table: the game's own, those of its last patch, with our items added and nothing else changed

OpenHD2\items.toml   every new item: the machine guns, vehicles' guns, pistols, submachine guns, rifles, light machine guns (the Breda Mod. 30 and the FM 24/29 too) and grenades, and the front sights of the game's guns made again.
                     The belt of the stationary MG 34s and MG 42s, the half-tracks' guns and the Ju 88's (216) has 250 rounds in it, not 75
OpenHD2\fpv_animations.toml  the ZB vz. 26's own animations (mods/Light_Machine_Guns)
OpenHD2\sounds.toml  the sound of the Breda Mod. 30's reload
FpvAnims.sav          the first-person animations of all of them
anim.sav              the gunner's pose for the lying Browning M1919A4 (mods/M1919)
items.sav             the items for the original game, without what only OpenHD2 has (holsters, front sights)
IngameSounds.def      the Breda's reload sound for the original game

Copy them into the game's Tables folder in place of the ones of the single mods. An item without its models does no harm as long as nobody is given it.
The .sav and .def files are built from the game's own by tools/make_tables.py.
Not tried in the game as a set: checked against the single tables, entry by entry.
