Panzerkampfwagen V "Panther" Ausf. G: a new vehicle, for missions to place

Models/la_PantherG_W.4ds     the last winter of the war: worn whitewash over dark yellow, olive green and red-brown, number 214, no Zimmerit
                             60,000 vertices near (10,800 of them in the tracks), then three coarser levels (from 15, 31 and 62 m)
Models/cla_PantherG_W.4ds    its wreck (burnt out, the gun hanging; 8,000 vertices)
Models/DMla_PantherG_W.4ds   its hit zones
Models/sla_PantherG_W.6ds    its shadow
Models/la_PantherG_W_f01_00.5DS, la_PantherG_W_f02_00.5DS
                             its shots
Maps/la_pantgw.bmp           hull (2048); t: turret (2048); m: wheels, spare links and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
Maps/cla_pantgw.bmp          the wreck; cla_pantgk.bmp: its tracks
Maps/la_pantgw*_normal.dds, la_pantgw*_specular.dds
                             relief and highlights for hull, turret, m and k. OpenHD2 shows them with "Normal and specular maps" switched on.
Test_Range                   Africa 1 as a driving range, see below. For testing only.

Nothing of the game is replaced: it stands only where a mission places it. In a multiplayer game everyone needs the same files.

What the Ausf. G has that our Ausf. A (Panther_A) has not
    Hull sides of one plate each, whose lower edge falls in a straight line to the rear, with a shelf along them on which the skirts hang. One skirt is missing on each side.
    No driver's flap in the glacis: the driver looks out through a periscope in the roof. Hinged hatches over driver and radio operator.
    A mantlet with a "chin", the casing of the crew's heater over the left fan, flame dampers on the exhausts, the idler with open spokes that throws out mud and snow.
    Spare links, tools and the tube with the gun's cleaning rods have other places.

What the game gets from it
    Rig, seats, guns (items 48 and 50) and what each hit zone stands are those of the game's Panther; the hit zones are as large as this hull and turret.
    Four seats: driver (0), radio operator with the bow machine gun (1), gunner (2), commander (3). In the driver's view one still looks out through the front, as in the Ausf. A.
    The skirts are only seen, they stop nothing.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_PantherG_W --like OTHER/actors.bin:PANTHER
    gives the vehicle called NAME in a mission this model and the driving values of a Panther in another mission (Czech 6, Normandy 4; Alps 3 has a lighter one). A Panther needs only --model.
    Its shells are item 213, the belts of its machine guns 211 (items.dat).

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The team stands behind two tanks: on the left this one, on the right the game's Panther (with Panther_A installed our Ausf. A), to compare the two.
    Both drive as in Czech 6 and Normandy 4. Remove both folders after testing.

The number 214 is made up. The colours follow the winter Panther of the first Hidden & Dangerous.

Built by tools/build_pantherg.py (measures in tools/pantherg_source.py, parts in pantherg_parts.py, tracks in pantherg_tracks.py, paint in pantherg_paint.py), on top of tools/build_panther.py.
