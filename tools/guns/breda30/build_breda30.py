"""build_breda30.py : the finished Breda Mod. 30 in build/pack (w_breda30(FPV), textures, clips #FPVBreda30), on the rig of the ZB vz. 26.
Before it: tools/bake_all.py b30, tools/paint.py for both halves, breda30_solid.py and breda30_hands.py lib and fit (the holds are kept in hold_*.json: only after a change of the shape)."""
import copy
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import breda30 as M
import breda30_clips as C
import config
import hd2_4ds as h4
import numpy as np
import weapon_kit as wk

W, SRC, STEM, MUZ = HERE / "work", config.UNPACKED_MODELS_DIR, M.TAG, M.MUZ
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW, RIG, RIGW = "w_breda30FPV.4ds", "w_breda30.4ds", "W_BREDA30FPV.BMP", "W_BREDA30W.BMP", "w_26ZBfpv.4ds", "w_26ZB.4ds"
PORT, OUT = (-31.0, M.AX - 6, 300.0), (0.0, 0.0, -.500, .866)            # where the cases leave, and which way: to the left and up, where the player sees them (the real ones fall down to the left)
clip = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


def same(f):
    t = W / ("rt_%s.tmp" % STEM); h4.save(h4.load(str(f)), str(t)); assert t.read_bytes() == f.read_bytes(), f; t.unlink()


def plain(rig, tex):
    for m in rig["materials"]:
        if m["diffuse_map"].upper().startswith(("00", "FLASH")): continue
        m["diffuse_map"] = tex
        if m["flags"] & h4.MTL_ENVMAP: m["flags"] &= ~h4.MTL_ENVMAP; m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    (MA / TF).write_bytes((W / (STEM + "_fpv.bmp")).read_bytes()); print("clips", C.BASE, *C.make(MO))
    # the ZB's rig with two parts more of its kind: gunlock01 becomes the cartridges, a copy of gunlock the magazine
    rig = h4.load(str(wk._find_ci(SRC, RIG))); F = rig["frames"]; f = lambda n: next(q for q in F if q["name"].lower() == n)
    f("gunlock01")["name"] = "rounds"; q = copy.deepcopy(f("gunlock")); q["name"] = "magbox"; F.append(q); t = W / "rig.4ds"; h4.save(rig, str(t)); out = MO / FPV
    c = wk.graft_fpv(t, W / (STEM + "_fpv.npz"), TF, out, C.BASE + "Idle1", models_dir=MO, part_overrides=C.REST, dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 30), "cardum": clip(*PORT), "shdum": clip(0, M.AX, -30.0)})
    t.unlink(); rig = h4.load(str(out)); plain(rig, TF); next(q for q in rig["frames"] if q["name"].lower() == "cardum")["rot"] = OUT
    h4.save(rig, str(out)); same(out); print(STEM, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))


def world():
    (MA / TW).write_bytes((W / (STEM + "_world.bmp")).read_bytes()); rig = h4.load(str(wk._find_ci(SRC, RIGW))); plain(rig, TW)
    z = np.load(W / (STEM + "_world.npz")); root = rig["frames"][0]; root["name"] = M.ROOT; at = np.array([0.0, 111.5 - M.AX, 4.0]) * 1e-3; X = np.eye(4); X[3, :3] = at; n = []      # the game's bore, our grip where its is
    for name, fr in ((M.ROOT, root), ("mag2", next(f for f in rig["frames"] if f["name"] == "mag2"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag2":
            a = L[0][0][:, :3]; c = (a.min(0) + a.max(0)) / 2
            for v, _ in L: v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]; n.append([len(v) for v, _ in L])
    low = lambda a, z0: a[(np.abs(a[:, 2] - z0) < .02) & (np.abs(a[:, 0]) < .03)][:, 1].min()
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": PORT, "flash": (0, M.AX, MUZ + 140), "shdum": (0, M.AX, -30.0)}.get(fr["name"].lower())
        if p: fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
        if fr["name"].lower() == "cardum": fr["rot"] = OUT
        if fr["name"] == "LW": fr["pos"] = (fr["pos"][0], fr["pos"][1] + LEFT_UP, fr["pos"][2] + LEFT_ON)
        if fr["name"] == "RW": fr["pos"] = (fr["pos"][0], fr["pos"][1] + RIGHT_UP, fr["pos"][2])
    out = MO / WORLD; h4.save(rig, str(out)); same(out); print(STEM, "carried: gun", n[0], "charger", n[1])


LEFT_UP, LEFT_ON, RIGHT_UP = .022, .046, .010                              # the soldier's left hand: our receiver is slimmer below than the ZB's, and its flat front lies further on; the right one: our grip and trigger sit higher

if __name__ == "__main__":
    MO.mkdir(parents=True, exist_ok=True); MA.mkdir(parents=True, exist_ok=True)
    for half in ("fpv", "world"): assert (W / f"{STEM}_{half}.bmp").stat().st_mtime > (W / f"{STEM}_{half}_maps.npz").stat().st_mtime, f"paint {STEM}_{half} first"
    fpv(); world()
