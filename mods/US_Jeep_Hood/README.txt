US Jeep, hood up: a new model for the game's green Jeep with its hood up (la_JeepK)

Models/la_JeepK.4ds          the Jeep in olive drab: about 36,000 vertices near, then three coarser levels
Models/cla_JeepK.4ds         its wreck: the hood has burnt away, its bows have sagged
Models/sla_JeepK.6ds         its shadow
Maps/la_usjeepk.bmp          body, windscreen, wings (2048); m: wheels, seats, instruments, engine, chassis (2048); h: the hood (2048); l: the far levels (2048)
Maps/la_usjeepk*_normal.dds, la_usjeepk*_specular.dds
                             for body, m and h: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the Jeep looks right too
Maps/cla_usjeepk.bmp         the wreck
Tables/OpenHD2/vehicle_types.toml
                             how it drives when the console's spawnvehicle puts it into a mission (OpenHD2 only)

The game has this model, but no mission of its own uses it: it is for missions to place. It is the winter Jeep (mod US_Jeep_Winter) in other colours, but needs nothing of that mod.
The game's own and unchanged: frames, seats, wheels' size, hit zones (DMla_jeepK) and window panes. The rear window is an open hole, as in the game's.

No textures' caches to delete: the names of the maps are new.

Tried on Africa 5. The numbers on it are made up.

Built by tools/build_jeep.py --jeep hood from source_models/JeepMB.sculta, JeepMB_moving.sculta and JeepWinter.sculta, painted by tools/jeep_paint.py.
