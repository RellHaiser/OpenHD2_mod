Leichter Panzerspaehwagen Sd.Kfz. 222: a new vehicle, for missions to place (items 364 and 255)

Models/la_kfz222.4ds       for Europe: dark yellow with green and brown camouflage, a rolled camouflage net and blankets, covered lamps
Models/la_kfz222af.4ds     for Africa: sand, with two more cans and a rolled tarpaulin, open lamps
Models/la_kfz222gr.4ds     in the early war's grey, with a tow rope on the bumper, a cover on the spare wheel and a folded tarpaulin
                           All three: about 120,000 vertices near, then three coarser levels (from 14, 28 and 55 m; the machine gun changes
                           at 5 m already)
Models/cla_, DMla_*.4ds    their wrecks and hit zones
Models/sla_*.6ds           their shadows. Each part follows the frame of its name: turret, guns and wheels move in the shadow too
Models/*_f02_00.5DS        the shot of the 2 cm gun: the barrel slides back in its cradle
Models/*_f01_00.5DS        the shot of the machine gun
Maps/la_kfz222.bmp         the hull (2048); la_kfz222t: the turret (2048); la_kfz222m: inside, guns, wheels, tools (2048);
                           la_kfz222l: the three far levels (1024); cla_kfz222: the wreck; the same with "af" and "gr"
Maps/la_kfz222g.bmp        the machine gun of all three: our MG 34's (mod MG34_Lafette), at half its size
Maps/*_normal.dds, _specular.dds
                           normal and specular maps of the near level (hull, turret, inside and wheels, the machine gun), for OpenHD2 with
                           "Normal and specular maps" on. Without them everything looks as before

Tables/items.sav           the game's own table (PatchX01.dta) with items 364, the gun, and 255, a magazine of 10 rounds
Tables/OpenHD2/items.toml  the same for OpenHD2
Text/<language>/TEXTY_KWK38.txt    their names

Crew       three, all to be seen and hit: the driver behind his visor, the commander at the 2 cm gun on the right of the turret, who
           turns it, and the loader at the machine gun on the left
Guns       2 cm KwK 38: the game's 2 cm Flak 38 (item 46) with a magazine of 10 rounds instead of 20. All around, 5 degrees down, 75 up.
           MG 34: the game's tank MG 34 (item 48, belts 211). It turns with the turret, and by itself 5 degrees to each side, 6 down, 45 up.
Armour     every plate is a hit zone: 30 mm in front, 8 mm elsewhere, as built from 1942. A 2 cm shell destroys the car with the second hit in
           front, from the side and rear mostly with the first; machine guns can do it from there too, close by and with patience.
           The turret is open: the anti-grenade screens stand open.

In a mission    a car with one of the three models, magazines (255) and belts (211) in its store, and driving values as in the Test_Range:
                an Opel's from Africa 1 with 4,800 kg, all wheels driven and a longer last gear, about 80 km/h
                (tools/place_vehicle.py prints and sets them).
Limit           The original game lets only one seated gunner of a vehicle hold his gun: here the commander. The loader aims and shoots as
                usual, with his hands in his lap. In OpenHD2 both hold theirs.
Test_Range      a Tutorial with the first two in the yard ahead of the start, its scripts off and the range's doors open. For testing only.

The numbers on the plates are made up.
Insignia   The one for Africa has the Africa Corps' sign, a palm with the swastika, on both side plates ahead of the cross: about 20 cm high,
           white on a patch of the old dark grey, as on an Sd.Kfz. 222 described from a photograph. Ahead of it is the small red sign of the
           15th Panzer Division. They are there as historical markings and for nothing else.
Nothing of the game is replaced: all names are new.

Built by tools/build_sdkfz222.py (the shape is in tools/sdkfz222_source.py, sdkfz222_parts.py, sdkfz222_outside.py and
sdkfz222_kit.py, the paint in tools/sdkfz222_paint.py, the signs in tools/insignia.py) and
tools/add_kwk38.py.
