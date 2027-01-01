Twin .50 Browning on the Mark 17 mount: a new model for the "Browning M1919 Twin" on the PT boats of Arctic 3 and 4 (item 35)

The turrets of the US Navy's PT boats had two .50 aircraft Brownings in a ring mount, the Mark 17, and this is it: ring, support tube, spring cradle,
ring sight, two trough-shaped ammunition boxes with belts, back rest and counterweight.
Same names and item as the game's gun: every mission that has it shows the new one, and no table changes. It hits as hard as before.

Models/la_BoatGun.4ds                 the gun and the upper end of its tub: 29,971 vertices near, then three coarser levels (8, 22, 55 m)
Models/la_BoatGun_f00_00.5DS, _01     a shot of the left gun and one of the right: the gun jumps back, its belt moves on by a round, a little shake
Models/belt_mk17.4ds                  a round of its belts, for OpenHD2, which hangs both belts from the guns over the guides to the boxes. They move up with the
                                      shots, each with its own gun's, and run out. Without this file, and in the original game, they are fixed
Models/sla_BoatGun.6ds                what throws the shadow. The game's gun had none
Maps/la_mk171 to 175                  the nearest level: guns, cradle, mount (2048), tub (1024), cartridge (256)
Maps/la_mk17a to c                    the other levels (1024, 512, 256)
Maps/la_mk17*_normal.dds, *_specular.dds  relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                      renderer; the far levels have the specular map only. Nothing else needs them (25 MB)
Text/<language>/PTBOATGUN.txt         the name: "Browning .50 Twin". The game takes the first text it finds for a number, and reads this file before its
                                      own TEXTY.txt

What is different in the game:
- The two guns fire in turn, at the rate of fire that the item has. No cases are seen: the real gun's fall down and are collected.
- The guns point up to 30 degrees up instead of 15, and 30 down as before.
- The tub stands still: only the ring turns, with the gunner and the ammunition.

Not as the real gun: the gunner sits low inside the ring instead of standing in the tub, which the game's boat has closed with a lid. The support tube is
25 mm lower, for the 30 degrees down.

To go back to the game's gun, delete these files: it is in models.dta.
Built by tools/build_mk17.py (the relief and shine with --maps) from source_models/Mk17_0 to 3, the moving belts by tools/build_belts.py after it.
