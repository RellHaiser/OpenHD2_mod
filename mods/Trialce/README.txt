Moto Guzzi Trialce: a new Italian motor tricycle, for missions to place

Models/la_Trialce.4ds         the Italian army's tricycle of 1940 to 1943 with a bench for two and a chest behind it, in sand with brown and green: 49,900 vertices near, then three coarser levels
Models/cla_Trialce.4ds        its wreck
Models/DMla_Trialce.4ds       its hit zones
Models/sla_Trialce.6ds        its shadow
Maps/la_trialceb.bmp          body, tank, shields and mudguards (2048); m: engine, frame, fork, wheels and seats; l: the far levels
Maps/la_trialce*_normal.dds, la_trialce*_specular.dds
                              relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on; without them it looks right too
Maps/cla_trialce.bmp          the wreck
Test_Range                    Africa 1 with this vehicle, see below. For testing only.

Nothing of the game is replaced: it stands only where a mission places it. It needs no tables and no other mod. In a multiplayer game everyone needs the same files.

What the game gets from it
    The rig is that of the game's motorcycle with sidecar, made symmetrical. Three seats: the rider (0) and two passengers side by side on the bench (1 and 2), who keep their weapons in their hands. It has no gun of its own.
    Its one headlamp throws a beam, which the motorcycle's does not.
    The hit zones are our own. The tank is as strong as the motorcycle's; the body takes two to three times as much as the sidecar, as it is much easier to hit.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_Trialce --set steering=40 spring0=45 bump0=1500 rebound0=1400 spring1=72 bump1=2200 rebound1=2600
    makes the BMW motorcycle called NAME in a mission this vehicle. Leave centre_x at the motorcycle's 0.35, which is the middle here. With more than 40 degrees of steering the fork goes through the leg shields.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The Trialce stands before the team, and the BMW R 75 beside it.
    Remove both folders after testing.

Insignia
    Plates of the Royal Army (R.E. in red, black number) on the front mudguard and behind. The number 21836 is made up.
    The camouflage is that of a restored one which has the marks of a unit of 1944; those are left out.

Built by tools/build_trialce.py (measures in tools/trialce_source.py, parts in trialce_parts.py, paint in trialce_paint.py), on top of tools/build_bmw.py.
