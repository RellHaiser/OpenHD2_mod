TK vz. 37: a new model for the Czechoslovak heavy machine gun in the bunkers of Czech 6 (item 40, "ZB vz. 37")

Two versions of the same gun. They differ in what the player looks through:

Models/la_m_Bunkr01.4ds             with its telescope: a round picture with a cross. About 30,000 vertices near, then three coarser levels (6, 15, 32 m)
Models/la_m_Bunkr02.4ds             without the telescope, aimed over the iron sights: about 27,000. No mission has this name; it is for placing beside the other
Iron_Sights/Models/la_m_Bunkr01.*   the version with the iron sights under the name that the missions use: copy it over the other to have it in Czech 6
Models/*_f00_00.5DS                 the shot: a small recoil, the belt moves on by a round, a little shake
Models/belt_tk37.4ds                a round of its belt, for OpenHD2, which moves the belt itself: it comes up out of the box, where the rounds go down with the shots, and
                                    its end runs out. Without this file, and in the original game, the belt is fixed
Maps/la_tk37gun, la_tk37mnt         (2048) the gun and the mount; la_tk37map the sketch of the terrain; la_tk37loda, b, c the coarser levels
Maps/la_tk37*_normal.dds, *_specular.dds
                                    relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                    renderer; the coarser levels have the specular map only. Nothing else needs them (18 MB)
Maps/la_tk37view, viewo             the telescope's picture and how solid it is

The name, the item and the limits of aim are the game's, so every mission that has the gun shows the new one. No table changes.

Which one to take
- The telescope needs OpenHD2 with NearPortalDistance at 100, which is what it has unless settings.ini says otherwise. The player's eye is outside, before the opening, where
  the original engine does not draw the bunker: there the view is free, but without the black mask and the cross.
- The iron sights work in OpenHD2 and in the original engine. The eye is in the bunker, behind the gun, and looks out through the opening.
- Neither has a third-person view, as the game's gun (NO3RD on SEAT00). The key for it leaves the camera at the sights, but the game then shows the gunner's body: with the
  iron sights his arms come into the picture's lower corners. With the telescope he is behind the eye.

Different from the game's gun
- As long as the real one (1.10 m), on its real mount: cradle, toothed arc, rail, handwheel, belt box, a hose for the empty cases.
- Above it the sketch of the terrain, which moves with the gun behind a fixed pointer: with it the crew found their targets in the dark.
- The bore is 3.6 cm lower and the gun turns about a point 7 cm farther out. So the iron sights look through all five openings of the two maps at every aim.
- The telescope is on the gun's left, where it was on the real one.

The empty cases fall down through the hose and out of its end, as on the real one. The gunner hears them, but the gun hides them from his eye.
Not as the real gun: the player's telescope does not enlarge.
When the gun points far up, the gunner's hands do not quite reach the grips, as with the game's gun.

Test_Range      a Tutorial with both in the yard ahead of the start, its scripts off and the range's doors open. For testing only; there is no wall about them.

Built by tools/build_tkvz37.py (the relief and shine with --maps) from source_models/TKvz37_0 to 3, the moving belt by tools/build_belts.py after it.
