The game's own submachine guns, with new models: MP 40, M1A1 Thompson, Sten Mk 2, Sten Mk 2(S), PPSh-41 ("Spagin"), PPS-43

They replace the game's files of the same names; no tables are needed. All were carried, aimed, fired and reloaded in the game in single player.
Not tried: multiplayer, and the guns in other soldiers' hands from close by.

Models     first person: w_40mpfpv, w_thomFPV, w_stenfpv, w_s_stenFPV, w_spaginFPV (PPSh-41), w_PPShFPV (PPS-43).4ds
           carried, four levels each: w_40mp, w_thom, w_sten, w_stensil, w_spagin, w_ppsh.4ds
           #FPVTMP40*, #FPVThom*, #FPVSten*, #FPVSpag*, #FPVPps43*  the game's first-person animations, changed to fit our guns: both hands lie on the gun and
           the finger on the trigger. Models and animations belong together
Maps       first person 2048, carried 1024
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. Nothing else needs them (73 MB)

Must go    in Maps: the game's copies of the old pictures, <name>_<number>.565 and .DX*, of every texture in this folder
Goes with  First_Person_Arms: the hands were fitted to those arms

Real, and not
  Sights     The Thompson and the Stens are held further from the eye than in the game, 135 and 50 mm, and the Thompson's peep hole is 6.8 mm wide, about twice
             the real one: with the true size nobody could be seen through it. They hide less above the aim than the game's guns did
  Bolts      The MP 40 and the PPS-43 now rest with the bolt open, as they do in reality; the game's rested closed. Its PPSh and Stens did so already.
             Not done: with an empty magazine the bolt should stay forward, and the carried models show it closed
  MP 40      steel all over, without the brown grips and fore-end of the real one: a choice

Photos the shapes were drawn from include, from Wikimedia Commons, "MP 40 AYF 2.JPG" and "PPSh-41 from soviet.jpg". None are in this repository.
Made by the scripts in tools/guns from the shapes in source_models, the relief and shine by tools/gun_maps.py.
