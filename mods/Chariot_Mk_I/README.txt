Chariot Mk I: a new model for the game's mini-submarine

Models/la_minipon.4ds        a Chariot Mk I, the British two-man torpedo of 1942: about 26,700 vertices near, then three coarser levels (from 15, 32 and 70 m)
Models/sla_minipon.6ds       its shadow. The game's own had none: its shadow model is of a kind that the game never reads
Maps/la_charioth.bmp         hull, warhead and tail (2048); t: breakwater, ballast tank, locker and side plates (2048); m: instruments, valves, propeller (1024); l: the far levels (1024)
Maps/la_chariot?_normal.dds, la_chariot?_specular.dds
                             for the first three: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the boat looks right too

The missions Norway and Normandy have two of them each. Nothing in the missions is changed.

The game's own and unchanged: the two seats, the eyes and the cameras, how it dives and steers, its sounds.
What is changed besides the looks
    It is as long as the real one, 6.8 metres. Without the warhead the game's was so already; its warhead was a metre too short.
    Three more of the balls that the boat hits walls with cover the longer warhead.
    The propeller sits 6 mm lower, on the hull's axis.
There is no wreck and there are no hit zones: nothing in the game damages this boat.
In a multiplayer game everyone should have the same files.

Built by tools/build_chariot.py (curves in tools/chariot_source.py, parts in chariot_parts.py, paint in chariot_paint.py), on top of tools/build_opel.py and tools/build_jeep.py.
