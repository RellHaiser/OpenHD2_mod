# Tools for weapons and models

Run the scripts from the repository root. Each file's header has its usage. [Making weapons](../docs/Weapon_Pipeline.md) explains the steps.

Most need the unpacked game. `bake.py` and the `build_*.py` scripts of the MG 34s, MG 42s and M1919A4s run in Blender. `paint.py`, `surf.py`, `hands.py`,
`shapes.py`, `sculta.py` and `weapon_kit.py` need numpy, some of them Pillow too (`python -m pip install numpy pillow`). Paths under `src/` and `ls3df/` in the
comments are in [OpenHD2_game](https://github.com/RellHaiser/OpenHD2_game).

| Script | What it does |
|---|---|
| `hd2_4ds.py`, `hd2_5ds.py` | Read and write the game's models and animations. The other scripts use them |
| `dump4ds.py`, `render4ds.py` | List a model's parts; draw it |
| `weapon_check.py` | Checks a weapon's model for the frames, names and limits the game needs |
| `gun_clearance.py`, `roof_contact.py` | Measure where a mounted gun touches its mount or vehicle |
| `sculta.py`, `shapes.py`, `bake.py`, `paint.py`, `surf.py`, `hands.py`, `weapon_kit.py` | Make a weapon from a script: shape, texture, models on a donor's rig, check pictures ([With the scripts](../docs/Weapon_Pipeline.md#with-the-scripts)) |
| `build_mg34.py`, `build_mg34_reload.py`, `build_mg34_lafette.py`, `build_mg34_ground.py` | The MG 34s: carried, its reload, on the Lafette, on the bipod and the tripod |
| `build_mg42.py` | The MG 42s, stationary and carried |
| `build_m1919.py` | The Browning M1919A4s, on tripods and on the SAS Jeep |
| `build_m2hb.py` | The Browning M2HBs, on the M3 tripod in three heights and on two Jeeps |
| `add_mounted_mg34.py`, `add_carried_mg42.py` | Add those guns to the game's item tables, and place the MG 34 in a mission |
| `build_m1919_sight.py`, `build_bunker_sight.py`, `build_halftrack_mg42.py` | Changes to the game's own models: the Browning's front sight, the bunker gun's sight, a halftrack with an MG 42 |
| `build_shadows.py` | Shadow models |
