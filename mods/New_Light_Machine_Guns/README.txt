Three light machine guns the game does not have: the Japanese Type 99, the Bren Mk 3 and the French FM 24/29 (overview.jpg)

Item  Gun          Ammunition              Made from the item of
424   Bren Mk 3    the Bren's              the Bren
427   Type 99      429, 30 rounds (new)    the ZB vz. 26; the Japanese side's
440   FM 24/29     441, 25 rounds (new)    the ZB vz. 26; the Allies' side, as the MAS-36; same 7.5 mm cartridge

Models     w_bren3, w_type99, w_fm2429: first person (fpv) and carried, four levels each
           #FPVBre3*, #FPVType99*, #FPVFM24*  their first-person animations
Maps       first person 2048, carried 1024; wi_*, ii_* the pictures for the inventory, 256 x 128
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. Nothing else needs them (37 MB)
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these items added
           FpvAnims.sav          the game's own table with their animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       english: the names, texts 31424, 31427, 31429, 31440 and 31441. Other languages: mods/Weapon_Names

Like the game's other machine guns they fire only from a man who lies down. All three were carried, aimed, fired and reloaded in the game in single player, with items.sav
and with items.toml. Not tried: multiplayer. In multiplayer everyone needs the same item table. Goes with First_Person_Arms: the hands were fitted to those arms.

Real, and not
  Type 99    1,181 mm long, with its flash hider, cocked with the left hand. Its legs are shorter than the real ones, so that the feet end where the game's guns have them, and its
             sights stand 4 mm higher than at their lowest setting, or the nut of the barrel hides the front blade
  FM 24/29   1,080 mm long. Two triggers: the rear one fires bursts, and the finger lies there. The sights stand left of the bore, past the magazine. The legs are shorter than
             the real ones, so that the feet end where the game's guns have them. Handling and clips of the ZB vz. 26. Damage 480, 830 m/s, range 80: our choice, a machine
             gun's share more than the MAS-36, which fires the same cartridge

Made by the scripts in tools/guns (japan, bren, french) from the shapes in source_models, the relief and shine by tools/gun_maps.py.
