Four grenades the game does not have (overview.jpg)

Item  Grenade                     Goes off            Made from the item of
410   SRCM Mod. 35, Italy         when it hits        the No.69
430   Mk 2, USA                   after 4.5 seconds   the Mills No.36
431   F1, Soviet Union            after 3.8 seconds   the Mills No.36
432   Eihandgranate 39, Germany   after 4.5 seconds   the Stielhandgranate; held like the No.69, whose cap is its blue knob

Models     w_srcm35, w_m1gran, w_f1gran, w_m39egg: first person (fpv) and carried, four levels each. w_m1gran is also a file of the game, which none of its items uses
           The animations are the game's own, the No.36's and the No.69's: nothing to copy
Maps       first person 2048, carried 1024; wi_* the pictures for the inventory, 256 x 128
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these items added
           FpvAnims.sav          the game's own table with their animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       english: the names, texts 31410 and 31430 to 31432. Other languages: mods/Weapon_Names

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder

All four were held and thrown in the game in single player, with items.sav; Mk 2 and Eihandgranate also seen on the ground. Not tried: items.toml, multiplayer.
In multiplayer everyone needs the same item table.

Made by the scripts in tools/guns/grenades from the shapes in source_models.
