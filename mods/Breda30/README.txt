Breda Mod. 30, the light machine gun of the Italian squad, carried (overview.jpg). The game has none

Item  What
438   Breda Mod. 30         on the rig of the ZB vz. 26; the German side's. 450 damage, 480 rounds a minute, 618 m/s, 10.6 kg
439   Its charger, 20 rounds

Models     w_breda30, w_breda30FPV   carried, four levels from 4,064 vertices; first person, 29,700
           #FPVBreda30*              its first-person animations
Maps       first person 2048, carried 1024; wi_*, ii_* the pictures for the inventory
           W_BREDA30*_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and
                                     the SDL_GPU or OpenGL renderer; the carried gun has the specular map only. Nothing else needs them (12 MB)
Sounds     breda30_r.wav             the reload, on the animation's moments. Cut and laid out anew from four of the game's own reload sounds
Tables     OpenHD2\items.toml, OpenHD2\sounds.toml   for OpenHD2
           items.sav, IngameSounds.def               the same for the original game: the game's own tables with ours added
           FpvAnims.sav                              the game's own with this gun's animations. Everybody needs it
           With the other mods of this repository take the files in mods/Tables_All
Text       31438 and 31439 in every language. Also in mods/Weapon_Names
Test_Range a Tutorial with three of them and 24 chargers on the ground of the yard ahead of the start, its scripts off and the range's doors open. For testing only

Tables, IngameSounds.def too, are whole files: back up yours. To add the gun to your own instead: python tools/add_breda30.py YOUR/Tables TO/Tables

The reload, as the manual has it
  The box on the right side is no magazine to take off. The right hand presses its catch and swings it forward on its hinge, pushes in a charger with 20 cartridges, draws the
  empty charger out again, swings the box shut and pulls back the cocking handle. It takes 4.9 seconds, twice as long as the Bren's.
  The window in the box shows the cartridges, and after the last shot none.

Like the game's other machine guns it fires only from a man who lies down.

Real, and not
  1,230 mm long. The cases leave to the left and up, where the player sees them; the real ones fell out below to the left
  A soldier seen from outside reloads as with the ZB 26, with the charger in his hand; the box does not swing there

Made by tools/guns/breda30 (the relief and shine with paint.py --maps and hand_maps.py) from photographs, a manual's plates and published measures. Tried in the game in the test Tutorial.
