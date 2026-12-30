No. 82 grenade, the "Gammon bomb" of the British paratroopers, commandos and SAS, against tanks (overview.jpg). The game has none

Item  Grenade         Goes off       Blast                    Flies    Weighs
444   No. 82 Gammon   when it hits   4000 within 8 metres     14 m/s   1.0 kg     the Allies'; made from the item of the No.69 (1500 within 5 metres, 18 m/s, 0.37 kg)

Against vehicles, reckoned from the game's tables: half-tracks, the Puma, Panzer III and IV and the Sherman are wrecked by one that hits nearly anywhere but the front of the turret,
the Panther by one on its side. The Tiger takes two or more. The Panzerfaust has 6320.
It is thrown about 20 metres and hurts within 8: throw it from behind something. The flash and bang are those of the 8.8 cm shell.

Models     w_gammon82, w_gammon82FPV   carried, four levels from 1,807 vertices; first person, 18,585
           #FPVGammon82*               its first-person animations
Maps       first person 2048, carried 1024; wi_br-gammon82 the picture for the inventory, 256 x 128
           W_GAMMON82*_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and
                                     the SDL_GPU or OpenGL renderer; the carried one has the specular map only. Nothing else needs them (12 MB)
Tables     OpenHD2\items.toml   the item for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with this item added
           FpvAnims.sav          the game's own table with its animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       31444 in every language. Also in mods/Weapon_Names

items.sav and FpvAnims.sav are whole files: back up yours. To add the bomb to your own instead: python tools/add_gammon82.py YOUR/Tables TO/Tables
In multiplayer everyone needs the same item table.

Real, and not
  A bag of brown stockinette with an elastic hem, filled by the soldier himself with as much plastic explosive as he wanted, under a steel cup with the fuze of the No.69
  131 mm high, the full bag 94 mm wide. The mark on the cup and the red top of the cap are after bombs in museums and collections
  In the throw the left hand unscrews the cap and takes it away, and the fuze with its linen tape is seen. With the No.69 the hand only makes the movement
  The tape does not unwind in flight

Made by tools/guns/gammon82 (the relief and shine with --maps) from photographs and a drawing. Tried in the game in single player, thrown at a half-track.
The other vehicles are reckoned from the tables, and multiplayer has not been tried.
