Hafthohlladung 3 kg, the German magnetic hollow charge against tanks (overview.jpg). The game has none

Item  Charge            Placed                       Wrecks                     Weighs
445   Hafthohlladung    by hand, on a vehicle's hull   the vehicle after 15 s     3.0 kg     the Axis'; made from the item of the game's Clam Mk III (66), which works the same way

Go up to a vehicle with the charge in the hand and press fire: it sticks where you aim, its magnets on the plate and its handle away from it. One charge at a time sits on a vehicle.
Then get away: the blast is the Clam's.

Models     w_hafthohl, w_hafthohlFPV    carried and on the hull, four levels from 2,071 vertices; first person, 10,489
           #FPVHafthohl*                its first-person animations: held, drawn, put away
Maps       first person 2048, carried 1024; wi_ge-hafthohl the picture for the inventory, 256 x 128
           W_HAFTHOHL*_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and
                                     the SDL_GPU or OpenGL renderer; the carried one has the specular map only. Nothing else needs them (12 MB)
Tables     OpenHD2\items.toml   the item for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with this item added
           FpvAnims.sav          the game's own table with its animations added. Everybody needs it
           With other mods of this repository take the files in mods/Tables_All instead
Text       31445 in every language. Also in mods/Weapon_Names

items.sav and FpvAnims.sav are whole files: back up yours. To add the charge to your own instead: python tools/add_hafthohlladung.py YOUR/Tables TO/Tables
In multiplayer everyone needs the same item table. No mission gives the charge to anybody yet: put it into one, or into the equipment.

Real, and not
  A steel cone with a handle, screwed to a plywood plate with three pairs of magnets; 289 mm high with the igniter in the end of the handle
  The yellow knob is an igniter of 7 seconds; the game's charge always takes 15
  Nobody is seen pulling it: the game takes the charge out of the hand at the moment it is placed
  Without the chain and hook for hanging it up
  A charge that already sits on a vehicle looks like a Clam after a saved game is loaded. The game draws it so, and it works all the same

Made by tools/guns/hafthohlladung (the relief and shine with --maps) from photographs of charges in collections. Tried in the game in single player; multiplayer has not been tried.
