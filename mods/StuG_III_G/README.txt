Sturmgeschuetz III Ausf. G: three new vehicles, for missions to place (items 368 and 208)

Models/la_StugIIIG_E.4ds     the winter of 1942: dark grey, mantlet of plates, 30 mm bolted to the front
Models/la_StugIIIG_W.4ds     the same under worn whitewash
Models/la_StugIIIG_S.4ds     1944: cast mantlet, Zimmerit, side skirts, dark yellow with green and red brown; after the one at Bovington, number 802
                             50,200 to 51,000 vertices near, then three coarser levels (from 15, 31 and 62 m)
Models/cla_*                 their wrecks
Models/DMla_*                their hit zones
Models/sla_*.6ds             their shadows
Models/*_f02_00.5DS          their shot
Maps/la_stuge.bmp            hull (2048); t: casemate and gun (2048); m: wheels and small things (2048); l: the far levels; k, h: the tracks
                             the same with w for the winter and s for the one with skirts
Maps/cla_stug*.bmp           the wrecks; k, their tracks, is shared
Maps/*_normal.dds, *_specular.dds
                             relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on.
Tables/items.sav             the game's own table (PatchX01.dta) with item 368, the gun, and 208, its shell: the same as in Panzer_IV_G
Tables/OpenHD2/items.toml    the same for OpenHD2
Text/<language>/TEXTY_KWK40.txt     their names
Test_Range                   Africa 1 as a driving range, see below. For testing only.

Nothing of the game is replaced: a StuG of these stands only where a mission places it.

The gun
    368, the 7.5 cm gun L/48 of the late Panzer IV, with its shell 208 (a hit of 3700, 300 m/s). It turns 10 degrees to either side and goes from -6 to +20 degrees: to aim further, the driver has to turn the vehicle.
    There is no machine gun, as on the StuG of the first Hidden & Dangerous.
    Without the tables the vehicles have no gun. In a multiplayer game everyone needs the same.

What the game gets from it
    The rig and the seats are those of the game's Panzer III. What hangs on the turret there hangs on the hull here.
    Four seats: driver (0), loader (1), gunner (2), commander (3). The loader has no weapon and looks out through a periscope.
    Hit zones as large as this hull and this casemate: 80 mm in front, 30 mm at the sides, 50 mm behind. The skirts are only seen, they stop nothing.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_StugIIIG_E --set mass=23900 power=306 inertia_yaw=49000 inertia_roll=36800 inertia_pitch=30600 spring0=184 bump0=12250 rebound0=24500 spring1=184 bump1=12250 rebound1=24500 spring2=184 bump2=12250 rebound2=24500 spring3=184 bump3=12250 rebound3=24500 spring4=184 bump4=12250 rebound4=24500 spring5=184 bump5=12250 rebound5=24500 spring6=184 bump6=12250 rebound6=24500 spring7=184 bump7=12250 rebound7=24500
    makes the Panzer III called NAME in a mission this vehicle. The springs go with the weight: with the Panzer III's it would sit too low in its tracks.
    Its shells are item 208 (items.dat). The game's Panzer III has shells 214 in their place, which this gun cannot load, and belts 211 for its machine guns, which the StuG has no use for.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. Side by side, the team behind them, from left to right: grey, winter, the one with skirts.
    Remove both folders after testing.

The numbers 213 and 322 are made up.

Built by tools/build_stug3g.py (measures in tools/stug3g_source.py, parts in stug3g_parts.py and stug3g_tracks.py, paint in stug3g_paint.py), on top of tools/build_panzer3j.py.
