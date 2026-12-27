"""mips.py [--check] FOLDER... : switches on the smaller copies of the textures (mipmaps) in every .4ds of these folders whose texture is 512 pixels or larger. The game's own guns and hands go without (their textures are small);
ours are 1024 and 2048 and look jagged without them (seen in the game 12-27: `texture 2048x2048, 1 levels` in LS3DF_render.log). Flag 0x800000 of a material (ls3df material.cpp); not for materials with opacity or a colour key.
Run it after every build of a pack; running it again changes nothing."""
import os
import struct
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import fmt_4ds as Q
from PIL import Image

MIP, NOT = 0x800000, 0x20000000 | 0x40000000 | 0x1000000 | 0x80000000                      # opacity in its several forms, colour key
Image.MAX_IMAGE_PIXELS = None


def patch(path, big, check=False):
    d = bytearray(path.read_bytes())
    m = Q.parse(bytes(d))["materials"]
    p, n = 16, 0                                                                            # magic 4, version 2, time 8, count 2
    for x in m:
        name = x.get("diffuse") or ""
        f, = struct.unpack_from("<I", d, p)
        assert f == x["flags"], (path.name, hex(p))
        if big(name) and not f & (MIP | NOT):
            struct.pack_into("<I", d, p, f | MIP)
            n += 1
        r = Q.R(bytes(d))
        r.p = p
        Q.material(r)
        p = r.p
    if n and not check:
        path.write_bytes(d)
        assert [y["flags"] & ~MIP for y in Q.parse(bytes(d))["materials"]] == [y["flags"] & ~MIP for y in m]
    return n


if __name__ == "__main__":
    check = "--check" in sys.argv
    for folder in [Path(a) for a in sys.argv[1:] if a != "--check"]:
        size = {f.name.lower(): Image.open(f).size for f in (folder / "Maps").iterdir() if f.suffix.lower() in (".bmp", ".tga")}
        big = lambda n: max(size.get(n.lower(), (0, 0))) >= 512
        k = [(f.name, patch(f, big, check)) for f in sorted((folder / "Models").glob("*.4ds")) if not f.name.startswith(("#", "d_#"))]
        print(folder, "models:", len(k), "changed:" if not check else "without:", sum(bool(n) for _, n in k))
