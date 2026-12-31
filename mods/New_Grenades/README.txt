Seven grenades the game does not have (overview.jpg)

Item  Grenade                     Goes off            Made from the item of
410   SRCM Mod. 35, Italy         when it hits        the No.69
430   Mk 2, USA                   after 4.5 seconds   the Mills No.36
431   F1, Soviet Union            after 3.8 seconds   the Mills No.36
432   Eihandgranate 39, Germany   after 4.5 seconds   the Stielhandgranate; held like the No.69, whose cap is its blue knob
452   F1, France                  after 5 seconds     the Mills No.36
453   RGD-33, Soviet Union        after 3.5 seconds   the Mills No.36; held and thrown like the Stielhandgranate
454   RGD-33 with its jacket      after 3.5 seconds   453; heavier. The jacket is for the looks: its blast is the same as that of the others

Models     w_srcm35, w_m1gran, w_f1gran (the Soviet F1), w_m39egg, w_f1fr (the French one), w_rgd33, w_rgd33j: first person (fpv) and carried, four levels each. w_m1gran is also a file of the game, which none of its items uses
           #FPVRGDgran*  the first-person animations of both RGD-33: the game's for the Stielhandgranate, with the hand laid on the thicker handle
           The other five use the game's own, the No.36's and the No.69's
Maps       first person 2048, carried 1024; wi_* the pictures for the inventory, 256 x 128
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried grenades have the specular map only. Nothing else needs them (84 MB)
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these items added
           FpvAnims.sav          the game's own table with their animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       english: the names, texts 31410, 31430 to 31432 and 31452 to 31454. Other languages: mods/Weapon_Names

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder

All were held and thrown in the game in single player with items.toml, 410 and 430 to 432 with items.sav too. Not tried: multiplayer.
In multiplayer everyone needs the same item table.

Made by the scripts in tools/guns/grenades from the shapes in source_models, the relief and shine by tools/gun_maps.py.
