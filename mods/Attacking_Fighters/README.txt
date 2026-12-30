The two attacking fighters: new models for the planes that strafe the player's soldiers

Models/la_ma200_let.4ds      Macchi C.200 Saetta (Africa 1, Sicily 2): about 23,000 vertices near, then three coarser levels (from 35, 70 and 150 m)
Models/la_Bf109Let.4ds       Messerschmitt Bf 109 F-4/trop (Africa 2): about 19,000 vertices near, the same levels
Maps/la_mcnb.bmp             the Macchi's body (2048); w: its wings (2048); m: engine, cockpit, pilot, wheel (2048); l: the far levels (2048)
Maps/la_mcng.bmp, la_mcnga   its glass and how clear that is; p, pa: the turning propeller
Maps/la_m9n*.bmp             the same for the Bf 109
Test_Range                   Africa 5 with both planes over it, see below. For testing only.

Both keep the names, the size and the places of the frames of the game's own: the missions, the flying and the hit box are unchanged.
They fly with their wheels up. In each cockpit sits a pilot, with seat, stick, panel and sight.
The propeller's blades are there, but the game hides them in flight and turns the disc instead.
The muzzle flashes stand at the guns: both of the Macchi's on the cowling, the Bf 109's two on the cowling and its cannon in the spinner.
    The game's Bf 109 is an E with two cannons in the wings. The F-4 has none there, so there are no flashes at the wings.
The Bf 109 has no swastika on its tail.
Shot down, the game lets them smoke and fly on. They have no wreck and no shadow, in the original neither.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Both planes circle over the team and take turns strafing an empty car in front of it.
    Keep away from the car: the shots are real.
    Remove both folders after testing.

Built by tools/build_fighters.py (shapes in macchi_source.py, bf109_source.py and fighter_shapes.py, paint in fighter_paint.py).
