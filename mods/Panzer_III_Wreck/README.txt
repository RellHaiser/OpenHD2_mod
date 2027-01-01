The burnt-out Panzer III of Africa 2, whose turret one can still man (item 51, the 3.7 cm KwK 36), and the wrecks round it

Models/la_Pancer_Vez.4ds         the turret as a gun: about 11,000 vertices near, then three coarser levels (15, 31, 62 m)
Models/la_Pancer_Vez_f00_00.5DS  its shot: the barrel jumps back, a little shake
Models/la_PanzRoz.4ds            the wreck without its turret: about 49,800 vertices near, then three coarser levels
Models/la_PanzRoz03.4ds          a turret that lies on the ground: 9,800, then three coarser levels
Maps/la_pz3wt, la_pz3wtl         the turret, near and far
Maps/la_pz3wb, la_pz3wm, la_pz3wl  the wreck: hull, wheels and small things, far
Maps/la_pz3wk, la_pz3wh          the burnt tracks, with sand in them
Maps/*_normal.dds, _specular.dds  normal and specular maps of the turret, the hull, the wheels and small things and the tracks, for OpenHD2 with "Normal and specular maps" on

They replace the game's models under the same names, so Africa 2 needs no change, nor do other missions with these wrecks. No table changes.

What it is
- Our second Panzer III Ausf. E (Panzer_III_E) after a fire: the desert's paint is left in places, the rest is rust, soot and ash, with sand on what is flat.
- The left track has come off and lies behind the tank, a road wheel beside it, a return roller and the box with the left air intake farther off. Over the lost wheel the
  fender is thrown up. Three shots went through the hull and two through the turret.
- Without a turret one looks through its opening into the hull: gearbox, drive shaft, the seats' frames, ammunition bins, some cases.
- The lying turret has lost one of the cupola's two lids, and its gun has come down on the ground.

What stayed the game's
- The gun: item, ammunition, limits (10 degrees down, 15 up, all round), the sight and what one sees through it.
- The places of the pieces. Africa 2 hides or moves some of them by their names: at the wreck with the gun it hides the thrown track, the lost wheel and the muffler.
- What one walks and shoots against at the wrecks: that is in the missions' own files. So the outlines are close to the game's.

Different from the game's
- The turret stands 36 cm farther ahead, over the ring in the hull, where it is on the tank. The game's stood behind that.
- The hull stands up to 10 cm deeper in the sand, and the wheels hang less below it, as the springs have lost their temper.

Test_Range      Africa 2 without its enemies and scripts. Two of the team start beside the wreck with the gun, one at the lying turret, one at the third wreck, with more
                ammunition in the gun. For testing only: remove Missions/AFRICA2 and Scripts/AFRICA2 afterwards, or the mission stays empty.

Built by tools/build_panzer3_wreck.py from the shape of the Panzer III Ausf. E and tools/panzer3_wreck.py.
