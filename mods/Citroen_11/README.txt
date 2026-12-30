Citroen 11 (Traction Avant 11CV): new model and textures for the game's car (la_citroen), wherever a mission has one

Models/la_citroen.4ds      the car: about 144,000 vertices near, then three coarser levels (from 14, 28 and 55 m)
Models/cla_citroen.4ds     its wreck, with two coarser levels
Models/sla_citroen.6ds     its shadow; the game's car has none. Doors and wheels move in it too
Maps/la_citroen11.bmp      body, wings, doors (2048)
Maps/la_citroen11i.bmp     the cabin: lining, seats, dashboard (2048)
Maps/la_citroen11m.bmp     wheels, lamps, grille, bumpers, chassis (2048)
Maps/la_citroen11l.bmp     the three far levels (2048)
Maps/cla_citroen11.bmp     the wreck (2048)

A car as built shortly before the war, worn by the years after: black, Pilote wheels in dull cream, black grille with the double chevron,
flaps in the bonnet's sides, the spare wheel under a cover on the tail, yellow headlamps as French law had them, one mirror on the driver's
side. Its number has the form that Paris gave out until 1950, and is made up. The game's car has louvres in the bonnet and
smooth wheel covers, as on cars from after the war.

The game's own and unchanged: driving, seats, doors, hit zones (DMla_citroen) and the glass of the windows.
Moved: the glow of the rear lamps, to where the new lamps are, and the two axles, to where the game itself puts them. The second mirror and the indicators of the game's car are gone.

Headlamps  In OpenHD2 the driver switches them with a key, L at first. The first version of this mod had only the glow: the car in the game's Patch.dta,
           which it was made from, has the lamps in a place where they make no beam.

Shadow     With OpenHD2's option Detailed shadows the sun shadow comes from the car itself, not from the file. An OpenHD2 without its
           pull request 154 leaves parts of it out; it is whole with that option off.

After an older version of this mod: delete the game's own copies of the textures (la_citroen11*.* and cla_citroen11*.* with other endings
than .bmp in Maps), if there are any.
Tried in the game.

Built by tools/build_citroen.py; the shape is in tools/citroen_source.py, citroen_parts.py (outside) and
citroen_inside.py (cabin, underside, wheels), the paint in tools/citroen_paint.py.
