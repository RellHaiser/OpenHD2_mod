"""Read-only parser for LS3D .4ds model files, version 41 (HD2). F-0019: read order per the LS3DF.dll
parser 0x1005d970 (SHA-256 12c61eed2aec0c45) HIGH; field names partly from tools/mafia-formats 4ds.bt (MEDIUM).

File: "4DS\0", u16 ver (41 only), FILETIME(8), u16 n_mtl, materials, u16 n_node, nodes, u8 tail
(tail != 0 iff a companion .5ds exists; value ~ its entry count). Strings are u8 length + bytes.
Ids (material, parent, instance, target links) are 1-based; 0 = none.
Usage: python -I fmt_4ds.py <file.4ds> [...] [--cap LINES]
"""
import argparse
import struct
import sys
from typing import Dict, List, Optional

MTL_DIFFUSETEX = 1 << 18
MTL_REFLECTIONTEX = 1 << 19
MTL_IMAGEALPHA = 1 << 24
MTL_OPACITYTEX_ANIM = 1 << 25
MTL_DIFFUSETEX_ANIM = 1 << 26
MTL_OPACITYTEX = 1 << 30

FRAME = {1: "visual", 2: "light", 3: "camera", 4: "sound", 5: "sector", 6: "dummy", 7: "target",
         8: "user", 9: "model", 10: "joint", 11: "volume", 12: "occluder", 13: "scene", 14: "area",
         15: "landscape"}
VISUAL = {0: "object", 1: "litobject", 2: "singlemesh", 3: "singlemorph", 4: "billboard", 5: "morph",
          6: "lens", 7: "projector", 8: "mirror", 9: "emitor", 10: "shadow", 11: "landpatch"}


class R:
    def __init__(self, data: bytes) -> None:
        self.d, self.p = data, 0

    def take(self, fmt: str):
        v = struct.unpack_from("<" + fmt, self.d, self.p)
        self.p += struct.calcsize("<" + fmt)
        return v if len(v) > 1 else v[0]

    def skip(self, n: int) -> None:
        if self.p + n > len(self.d):
            raise ValueError("skip past end at 0x%x" % self.p)
        self.p += n

    def s8(self) -> str:
        n = self.take("B")
        v = self.d[self.p:self.p + n]
        if len(v) != n:
            raise ValueError("string past end at 0x%x" % self.p)
        self.p += n
        return v.decode("latin-1")


def _alpha(r: R, flags: int) -> Optional[str]:
    # F-0019 1002bdb6: alpha name only with bit 30 and none of bits 24/29/31
    if flags & MTL_OPACITYTEX and not flags & 0xA1000000:
        return r.s8()
    return None


def material(r: R) -> Dict:
    flags = r.take("I")
    m: Dict = {"flags": flags}
    r.skip(4 * 16 + 4)  # ambient/diffuse/specular/emissive rgba + shininess
    m["opacity"] = r.take("f")
    if flags & MTL_REFLECTIONTEX:
        r.skip(4)  # reflection level (0x4c block, 1002bccc)
        m["env"] = r.s8()
    m["diffuse"] = r.s8()  # always read, not gated by bit 18 (1002bd68)
    if m["diffuse"]:
        a = _alpha(r, flags)
        if a is not None:
            m["alpha"] = a
    if flags & MTL_DIFFUSETEX_ANIM:  # only bit 26 selects the animated class (1002be30)
        m["frames"] = r.take("BB")
        r.skip(16)
    return m


def obj(r: R, lods: List[List[int]]) -> List[int]:
    """Mesh reader 0x1005ddd0. Returns per-LOD vertex counts; lods[i] = counts of node i+1."""
    inst = r.take("H")
    if inst:
        if not 0 < inst <= len(lods):
            raise ValueError("instance id %d at 0x%x" % (inst, r.p - 2))
        return lods[inst - 1]
    nlod = r.take("B")
    if nlod > 10:
        raise ValueError("%d LODs at 0x%x" % (nlod, r.p - 1))
    counts: List[int] = []
    for _ in range(nlod):
        r.skip(4)  # clipping range
        extra = r.take("I")
        nv = r.take("H")
        if nv == 0xFFFF:  # shares LOD0 geometry, UVs only (1005defd)
            if not counts:
                raise ValueError("0xFFFF LOD without LOD0 at 0x%x" % r.p)
            nv = counts[0]
            r.skip(nv * 8)
        else:
            r.skip(nv * 32)
        r.skip(extra * nv * 4)  # per-vertex extra size MEDIUM; no corpus file has extra != 0 checked
        counts.append(nv)
        for _ in range(r.take("B")):
            nf = r.take("H")
            r.skip(nf * 6 + 2)
    return counts


def singlemesh(r: R, counts: List[int]) -> None:
    # 0x10053900: everything after the bone count is skipped when it is 0
    nb = r.take("B")
    if not nb:
        return
    r.skip(32 + nb + nb * (64 + 32))
    for _ in counts:
        r.skip(r.take("I") * 2)


def morph(r: R) -> None:
    nt = r.take("B")
    if not nt:
        return
    nch, nl = r.take("BB")
    for _ in range(nl):
        for _ in range(nch):
            nv = r.take("H")
            if nv:
                r.skip(nv * nt * 24)
                if r.take("B"):
                    r.skip(nv * 2)
    r.skip(32 + 12 + 4)


COMMON_ONLY = {3, 4, 8, 9, 11, 13, 15}  # slot 0x70 = base frame reader 0x1001ec40 only


def node(r: R, lods: List[List[int]]) -> Dict:
    ft = r.take("B")
    n: Dict = {"frame": FRAME.get(ft, ft), "at": r.p - 1}
    vt = None
    mesh: List[int] = []
    if ft == 1:
        vt, n["render"] = r.take("BH")
        n["visual"] = VISUAL.get(vt, vt)
    n["parent"] = r.take("H")
    if n["parent"] > len(lods):
        raise ValueError("parent %d not an earlier node at 0x%x" % (n["parent"], n["at"]))
    r.skip(12 + 16 + 12 + 4)  # pos, quat xyzw, scale, f32 (scale.w slot)
    n["cull"] = r.take("B")
    n["name"] = r.s8()
    n["props"] = r.s8()
    if ft == 1:
        if vt in (0, 1):
            mesh = obj(r, lods)
        elif vt in (2, 3):
            mesh = obj(r, lods)
            if mesh:
                singlemesh(r, mesh)
            if vt == 3:
                morph(r)
        elif vt == 4:
            mesh = obj(r, lods)
            r.skip(5)
        elif vt == 5:
            mesh = obj(r, lods)
            morph(r)
        elif vt == 6:
            r.skip(r.take("B") * 10)
        elif vt == 7:
            r.skip(4)
        elif vt == 8:
            r.skip(0x30 + 0x5c - 8)
            nv, nf = r.take("II")
            r.skip(nv * 16 + nf * 6)
        elif vt == 9:  # inline texture record (0x1003d6c0)
            fl = r.take("I")
            if r.s8():
                _alpha(r, fl)
        elif vt != 11:
            raise ValueError("visual type %r at 0x%x" % (vt, n["at"]))
    elif ft == 2:
        r.skip(96)
    elif ft == 5:
        r.skip(8)
        nv, nf = r.take("II")
        r.skip(32 + nv * 16 + nf * 6)
        for _ in range(r.take("B")):
            pv = r.take("B")
            r.skip(16 + 16 + pv * 16)
    elif ft == 6:
        r.skip(32)
    elif ft == 7:
        r.skip(2)
        r.skip(r.take("B") * 2)
    elif ft == 10:
        r.skip(4)
    elif ft == 12:
        nv, nf = r.take("II")
        r.skip(nv * 16 + nf * 6)
    elif ft not in COMMON_ONLY:
        raise ValueError("frame type %r at 0x%x" % (ft, n["at"]))
    lods.append(mesh)
    return n


def parse(data: bytes) -> Dict:
    if data[:4] != b"4DS\0":
        raise ValueError("bad magic %r" % data[:4])
    r = R(data)
    r.skip(4)
    ver, ft = r.take("HQ")
    if ver != 41:  # loader rejects other versions (0x80000013)
        raise ValueError("version %d (only 41 accepted)" % ver)
    out: Dict = {"ver": ver, "filetime": ft}
    out["materials"] = [material(r) for _ in range(r.take("H"))]
    lods: List[List[int]] = []
    out["nodes"] = [node(r, lods) for _ in range(r.take("H"))]
    out["tail"] = r.take("B")
    out["trailing"] = len(data) - r.p
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--cap", type=int, default=60, help="max output lines")
    a = ap.parse_args(argv)
    lines: List[str] = []
    rc = 0
    for f in a.files:
        try:
            m = parse(open(f, "rb").read())
        except (ValueError, struct.error) as e:
            lines.append("FAIL %s: %s" % (f, e))
            rc = 1
            continue
        lines.append("OK %s: %d materials, %d nodes, tail=%d, trailing=%d"
                     % (f, len(m["materials"]), len(m["nodes"]), m["tail"], m["trailing"]))
        for n in m["nodes"]:
            lines.append("  %-10s %-12s parent=%d %s" % (n["frame"], n.get("visual", ""), n["parent"], n["name"]))
    for ln in lines[:a.cap]:
        print(ln)
    if len(lines) > a.cap:
        print("... %d more lines" % (len(lines) - a.cap))
    return rc


if __name__ == "__main__":
    sys.exit(main())
