Two light machine guns the game does not have: the Japanese Type 99 and the Bren Mk 3 (overview.jpg)

Item  Gun          Ammunition              Made from the item of
424   Bren Mk 3    the Bren's              the Bren
427   Type 99      429, 30 rounds (new)    the ZB vz. 26; the Japanese side's

Models     w_bren3, w_type99: first person (fpv) and carried, four levels each
           #FPVBre3*, #FPVType99*  their first-person animations
Maps       first person 2048, carried 1024; wi_*, ii_* the pictures for the inventory, 256 x 128
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these items added
           FpvAnims.sav          the game's own table with their animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       english: the names, texts 31424, 31427 and 31429. Other languages: mods/Weapon_Names

Like the game's other machine guns they fire only from a man who lies down. Both were carried, aimed, fired and reloaded in the game in single player, with items.sav.
Not tried: items.toml, multiplayer. In multiplayer everyone needs the same item table. Goes with First_Person_Arms: the hands were fitted to those arms.

Real, and not
  Type 99    1,181 mm long, with its flash hider, cocked with the left hand. Its legs are shorter than the real ones, so that the feet end where the game's guns have them, and its
             sights stand 4 mm higher than at their lowest setting, or the nut of the barrel hides the front blade

Made by the scripts in tools/guns (japan, bren) from the shapes in source_models.
