Three submachine guns the game does not have: Thompson M1928A1, Sten Mk 5, Sten Mk 6(S)

Item  Gun                Ammunition             Made from the item of
406   Sten Mk 5          190, the Sten's        the Sten Mk 2
423   Sten Mk 6(S)       190, the Sten's        the Sten with silencer
462   Thompson M1928A1   189, the Thompson's    the M1 Thompson

Models     w_stenmk5, w_stenmk6s, w_thom28: first person (fpv) and carried, four levels each
           #FPVSt5* (both Stens), #FPVTh28*  their first-person animations: the game's for the Sten and the Thompson, changed to fit each gun
Maps       first person 2048, carried 1024; wi_* the pictures for the inventory, 256 x 128
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these three items added
           FpvAnims.sav          the game's own table with the animations of 406, 423 and 462 added. Everybody needs it
Text       english: the names, texts 31406, 31423 and 31462. Other languages have none yet

Tables_with_MGs_and_pistols   OpenHD2\items.toml and FpvAnims.sav with the items of mods/MG42 (MG 42, MG 34) and mods/New_Pistols as well: take these two
                              in place of the ones in Tables when those guns are installed too

Damage, speed and rate of fire are those of the game's guns they are made from; only the weights are their own.
All three were carried, aimed, fired and reloaded in the game in single player, with items.sav. The Mk 6(S)'s aimed view was moved a little further from the
eye after that and not looked at again in the game. Not tried: items.toml, multiplayer.
In multiplayer everyone needs the same item table.

Sights     M1928A1: the Lyman sight folded down, with its open notch. Mk 5: the winged front sight on the barrel. Mk 6(S): a single blade at the front of the
           casing like the Mk 2's, because the Mk 5's sits on the barrel, inside the silencer

Made by the scripts in tools/guns/thompson and tools/guns/sten from the shapes in source_models.
