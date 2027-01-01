US Jeep: new model and textures for the game's Jeep without a gun (la_jeepuvj), wherever a mission has one

Models/la_jeepuvj.4ds    the Jeep: about 33,000 vertices near, then three coarser levels (from 10, 22 and 45 m)
Models/cla_jeepuvj.4ds   its wreck
Models/sla_jeepuvj.6ds   its shadow, made from its simplest level (tools/own_shadow.py)
Maps/la_usjeep.bmp       body, windscreen, wings (2048)
Maps/la_usjeepm.bmp      wheels, seats, instruments, engine, chassis (2048)
Maps/la_usjeepl.bmp      the three far levels (1024)
Maps/cla_usjeep.bmp      the wreck (1024)
Maps/la_usjeep_normal.dds, la_usjeep_specular.dds, la_usjeepm_normal.dds, la_usjeepm_specular.dds
                         relief and highlights, for the near level: joints, edges, the tyres' sides, seams, mud. OpenHD2 shows them with
                         "Normal and specular maps" switched on; without that the Jeep looks as before. Models and pictures are unchanged.

The game's own and unchanged: frames, driving, seats, hit zones (DMla_jeepuvj), window panes and lamps' glow. The game's
Jeep has a longer wheelbase than the real one (2.29 m instead of 2.03 m) and wheels of 0.68 m; the new body is drawn to that.

The Jeep with the M2HB (la_jeepM2H in the mod M2HB) has this body too and needs these maps. The SAS Jeep
(la_Jeepsas in the mod M1919, la_JeepsM2 in M2HB) is built from the same source, with a sand-coloured body and maps of its own.

Whoever had these Jeeps before 2026-12-31: delete the old textures' caches from the game's Maps folder (la_usjeep*, cla_usjeep*,
la_sasjeep*, cla_sasjeep* that end in .DX1, .DX3, .DX5 or .565). The game makes them again.
Tried in the game's Tutorial and Africa 5.

Built by tools/build_jeep.py from source_models/JeepMB.sculta and JeepMB_moving.sculta.
