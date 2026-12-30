8.8 cm Flak 36: a new model for the gun that stands in Brest and Sicily, and three that a soldier can man, for the desert, for Europe and for the snow

The whole gun off its wheels: the platform with its four arms and jacks, pedestal and top carriage, the cradle with its toothed arc, the recuperator above the barrel
and the spring cylinders below, the breech with its loading tray, the fuze setter, the dials, both handwheels and the seats. It is as large as the real one.

Models/la_flak88.4ds          the scenery of Brest and Sicily 1 and their cooperative missions, dark yellow, without a shield like the game's. 58,323 vertices near
Models/la_flak88D.4ds         the gun to man, with its large shield, sand yellow: new, for missions to place. Item 49, ammunition 212
Models/la_flak88E.4ds         dark grey: new
Models/la_flak88W.4ds         whitewashed: new
                              63,126 vertices near, then four coarser levels
Models/la_flak88*_f00_00.5DS  the shot: the barrel runs back 88 cm, the breech opens and throws the case out, and a little shake
Models/cla_flak88*.4ds        the wrecks: burnt out
Models/sla_flak88*.6ds        what throws the shadow
Maps/la_flak88*, cla_flak88*  the paint: d sand yellow, e grey, w snow, y dark yellow; r, ro the lines on the sight's glass and how solid they are
Maps/la_flak88*_normal.dds, *_specular.dds
                              relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL renderer;
                              the far levels have the specular map only, the wrecks none. Nothing else needs them (142 MB). Sand, grey and dark yellow have the same
                              files under three names, as the game goes by the picture's name
Tables/items.sav              for the original game: the game's own table (PatchX01.dta) with item 49 finished (tools/add_flak88.py)
Tables/OpenHD2/items.toml     the same for OpenHD2
Test_Range                    a Tutorial with the three guns and a wreck in the yard ahead of the start, its scripts off and the range's doors open. For testing only

The table is needed for the guns to man. The game has the item, "flak 88", but it was never finished: it flashed like a flak shell that bursts, its shells hit with
blood, it had no sound, and it scattered ten times as much as the Tiger's gun, which is the same one. Now it has a tank gun's flash and blast, the Tiger's sound and scatter, the PaK 40's loading
sound and the real 820 m/s. What the shell does is as it was. In a multiplayer game everyone needs the same table. The scenery needs none.

In the game:
- The gunner sits on the right with his hands on the two wheels and aims through a ring with lines on glass, at the opening in the shield. The shots meet the middle at
  200 m; at 20 m they go 45 cm beside it, as the sight is that far beside the barrel.
- It turns all the way round, and goes from 3 degrees down to 85 up, as the real one.
- Soldiers can step over the platform's arms: only the shield, the carriage, the breech and the gunner's place stop them, a box of about 2 by 2 m. The barrel and the arms
  let them through, and bullets too.
- One man does the work of the whole crew: a shot every four seconds.
- The scenery's collision is in the missions' files and has the shape of the game's old model. The new one is within a few centimetres of it at the platform; its barrel
  is 16 cm shorter.

To go back to the game's scenery, delete la_flak88.4ds: the game's is in SabreSquadron.dta.
Built by tools/build_flak88.py (the relief and shine with --maps) from source_models/Flak88_0 to 3.
