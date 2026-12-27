# Source models

The models the weapons in [`mods`](../mods) are made from, at full detail.

| Model | What it is | Used by |
|---|---|---|
| `MG34` | The gun | `MG34`, `MG34_Lafette`, `MG34_Ground` |
| `MG42` | The gun | `MG42` |
| `Gurttrommel34` | Belt drum | `MG34`, `MG42` |
| `Gurt34` | Belt | `MG34_Lafette`, `MG34_Ground`, `MG42` |
| `Lafette34`, `Lafette42` | Tripod mounts | `MG34_Lafette`; `MG42` |
| `M1919A4`, `M1919Mounts`, `Belt1917` | Gun, its mounts, belt | `M1919` |
| `M2HB` | Browning M2HB on the M3 tripod, with its belt | `M2HB` |
| `M31` | The Jeep's M31 pedestal, and the fork of the gun on it | `M2HB` |

- `<model>.glb` is the shape as Sculta wrote it, without textures.
- `<model>_textured.glb` is the same with texture coordinates, and its base colour, ORM (occlusion, roughness, metal) and normal map inside.

The build scripts also read the three textures as loose files. `python source_models/unpack_textures.py` writes them here, where git ignores them. A normal map for DirectX is the
same picture with green inverted.
