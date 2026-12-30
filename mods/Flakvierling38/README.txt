2 cm Flakvierling 38: a new model for the game's four-barrelled anti-aircraft gun (item 47), and three more on their feet, for the desert, for Europe and for the snow

The whole gun without its trailer: the housing with the spring drum ahead of it, the box for the cases, two platforms with the loaders' seats and sixteen stored
magazines, the shields, the seat, both wheels, the pedals, and the reflector sight on its arm. It is as large as the real one.
Same item as the game's, and no table changes. It hits as hard as before, and the four guns fire in turn as before.

Models/la_flak4x38.4ds        dark grey, on a round socket: the game has its only one on the tower of the submarine in Arctic 4
Models/la_flak4x38D.4ds       sand yellow, on its triangular carriage: new, for missions to place. Item 47 like the others
Models/la_flak4x38E.4ds       dark grey, on the carriage: new
Models/la_flak4x38W.4ds       whitewashed, with snow, on the carriage: new
                              29,914 vertices near (27,766 on the socket), then four coarser levels (8, 20, 45, 110 m)
Models/la_flak4x38*_f00_00.5DS to _f00_03   the shot of each gun: it jumps back in its sleigh, and a little shake
Models/cla_flak4x38*.4ds      the wrecks: burnt out. The game had none
Models/sla_flak4x38*.6ds      what throws the shadow
Maps/la_flak4x38*, cla_flak4x38*   the paint: d sand yellow, e grey, w snow
Maps/la_flak38r, ro           the lines on the sight's glass and how solid they are, the same files as the Flak 38's
Maps/la_flak4x38*_normal.dds, *_specular.dds
                              relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL renderer;
                              the far levels have the specular map only, the wrecks none. Nothing else needs them (82 MB). Sand and grey have the
                              same files under two names, as the game goes by the picture's name
Test_Range                    a Tutorial with the three on their feet and a wreck in the yard ahead of the start, its scripts off and the range's doors open. For
                              testing only

What is different in the game:
- The gunner sits behind the guns with his hands on the two wheels and aims through the reflector sight. The shots meet the middle of its cross at 100 m.
- The guns go up to 75 degrees. The game's went up to 30. The real one reached 100, but there the player would look into the housing.
- All four barrels recoil. In the game's model only the first one did: the files for the others had names that the game does not look for.
- When a mission's script destroys the gun, it now looks destroyed.

Not as the real gun: the sight's arm stays level for others when the guns are raised, as the game moves only the guns themselves; the player's own sight goes with
them. The gunner does the loaders' work too. On the submarine there is no room for the three feet, so the gun stands on a plain socket there.

To go back to the game's gun, delete these files: it is in models.dta.
Built by tools/build_flakvierling.py (the relief and shine with --maps) from source_models/Flakvierling_0 to 3.
