Type 92: new models for the Japanese heavy machine gun, the "Type 97" of the game's files (item 30)

Models/w_97Crouch.4ds             on its tripod, the gunner crouches: about 30,000 vertices near, then three coarser levels (6, 15, 32 m)
Models/w_97Stand.4ds              in the opening of a bunker, the gunner stands: about 24,000
Models/w_97*_f00_00.5DS           the shot: a small recoil, the strip moves on by a round, the empty case flies out to the right, a little shake
Models/strip_type92.4ds           for OpenHD2: the strip with a round, which slides through the gun as it fires and shows what is left. The original game
                                  shows a fixed one
Maps/w_type92strip                (1024) its texture, with relief and shine
Maps/w_type92gun, w_type92mnt     (2048) the gun and the mount; w_type92loda, b, c the coarser levels
Maps/w_type92*_normal.dds, *_specular.dds
                                  relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                  renderer; the coarser levels have the specular map only. Nothing else needs them (16 MB)
Maps/wi_jp-tp92                   the gun's picture in the inventory

The names, the item and the limits of aim are the game's, so every mission that has the gun shows the new one. Nothing else changes: no tables.
Before installing, move Maps/WI_JP-TP92_1.* and Maps/W_TYPE92*_1.* away, if there are any: the game's caches of the textures.

The gun is as large as the real one; the game's standing gun was a fifth smaller. The peep and the blade are on the gun's right as in the real one, and the
shots meet their line 40 m ahead.
In Burma 1 the bunkers' openings have a shutter with a slit. The sights look through it at nearly every angle.
The front legs are longer than the real ones, as the game's gunner kneels higher than the real one sat.
The pillar under the standing gun is ours: in the missions it is inside the bunker's wall.
With the muzzle far down the curved bar leaves its housing, as the game lets the gun tilt farther than the real one.

Test_Range      a Tutorial with both in the yard ahead of the start, its scripts off and the range's doors open. For testing only.

Built by tools/build_type92.py and tools/build_strips.py (the relief and shine with --maps).
