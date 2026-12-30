2 cm Flak 38: a new model for the game's light anti-aircraft gun (item 46), for the desert and for Europe, and a third one for the snow

The gun on its three-armed platform, without the trailer: turntable, shield in five plates, the two large trunnion rings, magazine and three spare ones in
their tray, the net for the cases, the seat, both handwheels, and the reflector sight on its arm. It is as large as the real one.
Same names and item as the game's: every mission that has the gun shows the new one, and no table changes. It hits as hard as before.

Models/la_flak.4ds            sand yellow: Africa2, Africa5, Czech2, Sicily1
Models/la_flakE.4ds           dark grey: Normandy, Czech6
Models/la_flakW.4ds           whitewashed, with snow: new, for missions to place. Item 46 like the others
                              29,949 vertices near, then four coarser levels (8, 20, 45, 110 m)
Models/la_flak*_f00_00.5DS    the shot: the gun jumps back 26 mm in its cradle, and a little shake
Models/cla_flak*.4ds          the wrecks: burnt out, the gun sunk forward. The game had none
Models/sla_flak*.6ds          what throws the shadow
Maps/la_flak38d1 to d5        the nearest level in sand yellow: mount, shield, sight and cradle (2048), platform, gun (1024). e1 to e5 grey, w1 to w5 snow
Maps/la_flak38da to dd        the other levels (1024, 512, 512, 256), and so on
Maps/la_flak38v               the sight as the gunner sees it; la_flak38r, ro the lines on its glass and how solid they are
Maps/cla_flak38a, b, d        the wrecks'
Maps/la_flak38*_normal.dds, *_specular.dds
                              relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL renderer;
                              the far levels have the specular map only, the wrecks none. Nothing else needs them (80 MB). Sand and grey have the
                              same files under two names, as the game goes by the picture's name
Test_Range                    a Tutorial with all three and a wreck in the yard ahead of the start, its scripts off and the range's doors open. For testing only

What is different in the game:
- The gunner sits to the right of the gun, as on the real one, with his hands on the two wheels. In first person he aims through the reflector sight. The shot
  meets the middle of its cross at 80 m; the gun is 33 cm beside his eye.
- In third person the cross and the shots go up and down with the gun. In the game's two models they stay level, whatever the barrel does.
- When a mission's script destroys the gun, it now looks destroyed.

Not as the real gun: the sight's arm stays level for others when the gun is raised, as the game moves only the gun itself; the player's own sight goes with
it. The elevation wheel sits 10 cm higher, within reach of the game's seated soldier. He does all the work alone.
The gun on the Opel truck and the four-barrelled Flakvierling are other models and stay as they are.

To go back to the game's guns, delete these files: they are in models.dta.
Built by tools/build_flak38.py (the relief and shine with --maps) from source_models/Flak38_0 to 3.
