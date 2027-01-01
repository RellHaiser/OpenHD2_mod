# Source models

The models the weapons in [`mods`](../mods) are made from, at full detail.

| Model | What it is | Used by |
|---|---|---|
| `MG34` | The gun | `MG34`, `MG34_Lafette`, `MG34_Ground` |
| `MG42` | The gun | `MG42` |
| `Gurttrommel34` | Belt drum | `MG34`, `MG42` |
| `Gurt34` | Belt | `MG34`, `MG34_Lafette`, `MG34_Ground`, `MG42` |
| `Lafette34`, `Lafette42` | Tripod mounts | `MG34_Lafette`; `MG42` |
| `M1919A4`, `M1919Mounts`, `Belt1917` | Gun, its mounts, belt | `M1919` |
| `M2HB` | Browning M2HB on the M3 tripod, with its belt | `M2HB` |
| `M31` | The Jeep's M31 pedestal, and the fork of the gun on it | `M2HB` |
| `JeepMB`, `JeepMB_moving` | Willys MB; its wheel, steering wheel and axle, each about its own middle | `US_Jeep`, `M2HB` |
| `Breda37_0` to `Breda37_3` | Breda M37 on its tripod, laid flat and on a mast, at four levels of detail | `BredaM37` |
| `Breda30` | Breda Mod. 30 | `Breda30` |
| `Type92_0` to `Type92_3` | Type 92 on its tripod and on a pillar, at four levels of detail | `Type92` |
| `TKvz37_0` to `TKvz37_3` | TK vz. 37 on its mount in a bunker's opening, with its telescope, at four levels of detail | `TKvz37` |
| `PaK40_0` to `PaK40_3` | 7.5 cm PaK 40 at four levels of detail | `PaK40` |
| `LeFH18_0` to `LeFH18_3` | 10.5 cm leFH 18/40 at four levels of detail | `leFH18_40` |
| `Mk17_0` to `Mk17_3` | Twin .50 aircraft Brownings on the US Navy's Mark 17 ring mount, at four levels of detail | `PT_Boat_Gun` |
| `Flak38_0` to `Flak38_3` | 2 cm Flak 38 on its platform, with shield and sight, at four levels of detail | `Flak38` |
| `Flakvierling_0` to `Flakvierling_3` | 2 cm Flakvierling 38 with shields and sight, on three feet and on a ship's socket, at four levels of detail. One of its four guns: the script mirrors it | `Flakvierling38` |
| `Flak88_0` to `Flak88_3` | 8.8 cm Flak 36 on its platform, with shield, dials and sight, at four levels of detail | `Flak36` |
| `M1911A1`, `TT33`, `P08`, `P08_silenced`, `EnfieldNo2`, `NambuType14`, `WebleyNo1Mk3` | Pistols | `Pistols` |
| `BerettaM1934`, `P38`, `HiPower`, `Modele1935A` | Pistols | `New_Pistols` |
| `MP40`, `ThompsonM1A1`, `StenMk2`, `StenMk2S`, `PPSh41`, `PPS43` | Submachine guns | `Submachine_Guns` |
| `ThompsonM1928A1`, `StenMk5`, `StenMk6S`, `Type100`, `BerettaM1938A`, `MAS38`, `M3` | Submachine guns | `New_Submachine_Guns` |
| `Karabiner98k`, `Karabiner98k_ZF`, `LeeEnfieldNo4`, `LeeEnfieldNo4T`, `DeLisle`, `M1903A1`, `M1903A1_Unertl`, `Mosin9130`, `ArisakaType38`, `ArisakaType97`, `M1Garand`, `M1Carbine`, `MP44`, `M30Drilling`, `Gewehr43`, `MAS36` | Rifles, and the shotgun | `Rifles` |
| `LeeEnfieldNo5`, `SMLE`, `M1903A3`, `M1903A4`, `MosinPU`, `M1A1Carbine`, `M2Carbine`, `CarcanoM9138`, `CarcanoM91`, `CarcanoM91_Amigues`, `SVT40` | Rifles | `New_Rifles` |
| `ZB26`, `BrenMk1`, `DP28`, `BAR_M1918` | Light machine guns | `Light_Machine_Guns` |
| `Type99`, `BrenMk3`, `FM2429` | Light machine guns | `New_Light_Machine_Guns` |
| `FairbairnSykes`, `Nahkampfmesser42` | Knives | `Knives` |
| `Stielhandgranate24`, `MillsNo36`, `GrenadeNo69`, `GrenadeType97` | Grenades | `Grenades` |
| `SRCM35`, `GrenadeMk2`, `GrenadeF1` (Soviet), `GrenadeF1French`, `Eihandgranate39`, `RGD33`, `RGD33_Jacket` | Grenades | `New_Grenades` |
| `GammonNo82` | No. 82 Gammon bomb with its fuze, the cap on | `Gammon_Bomb` |
| `Hafthohlladung3` | Hafthohlladung 3 kg with its magnets and igniter | `Hafthohlladung` |
| `SMine35`, `Tellermine42`, `Limpet`, `Clam`, `Dynamite`, `ExplosivesBag` | Mines and charges | `Explosives` |
| `BazookaM9`, `Panzerschreck`, `Panzerfaust60` | Anti-tank weapons, with their rockets | `Launchers` |

- `icon_background.bmp` is the empty background of our inventory pictures, 256 x 128: put your gun on it, muzzle to the upper right, with a soft shadow below and to the
  right, and save it as `Maps\wi_<name>.bmp` (weapon) or `ii_<name>.bmp` (ammunition), 24-bit. It is our own and free to use for mods.
- `<model>.glb` is the shape as Sculta wrote it, without textures.
- `<model>_textured.glb` is the same with texture coordinates, and its base colour, ORM (occlusion, roughness, metal) and normal map inside.

The Jeep has no textured model. Its shapes are written in `JeepMB.sculta` and `JeepMB_moving.sculta`, which `tools/build_jeep.py` reads for each level. `JeepSAS.sculta` has
what the SAS Jeep has more: cut grille, condenser, cans, rolls and sun compass.

The pistols, submachine guns, rifles, light machine guns, knives, grenades, explosives and launchers have no textured model: their scripts in [`tools/guns`](../tools/README.md#the-guns-scripts) unwrap, bake and paint them, and write the shape itself too.

The PaK 40 has none either: `tools/pak40_source.py` writes the four shapes, `tools/build_pak40.py` lays out and paints each level. The leFH 18/40, the Breda M37 and the Type 92 are made the same way (`lefh18_source.py`, `build_lefh18.py`; `breda37_source.py`, `build_breda37.py`; `type92_source.py`, `build_type92.py`; `tkvz37_source.py`, `build_tkvz37.py`; `mk17_source.py`, `build_mk17.py`; `flak38_source.py`, `build_flak38.py`; `flakvierling_source.py`, `build_flakvierling.py`), and so is the Citroën 11 (`citroen_source.py`, `citroen_parts.py`, `build_citroen.py`).

The build scripts also read the three textures as loose files. `python source_models/unpack_textures.py` writes them here, where git ignores them. A normal map for DirectX is the
same picture with green inverted.
