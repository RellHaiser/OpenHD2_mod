"""build_lee_enfield.py VARIANT... [--paint-only | --world-only | --shape-only | --render-only | --graft-only] : the rifles from shape to pack and their check pictures in work/.
VARIANT = no4 no4t no5 smle delisle (one or more; each runs in a process of its own, one after the other)."""
import os, shutil, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT), str(HERE)]
import config; config.setup_sys_path()
ALL = ("no4", "no4t", "no5", "smle", "delisle"); todo = [a for a in sys.argv[1:] if a in ALL]; VAR = os.environ.get("LE_VARIANT") or (todo[0] if len(todo) == 1 else "no4"); os.environ["LE_VARIANT"] = VAR
import hd2_4ds as h4, lee_enfield as E, sculta as SC, weapon_kit as wk
W = HERE / "work"; PM, PT = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"; W.mkdir(exist_ok=True)
# first person, carried, textures, the game's rigs, muzzle (m), front sight
f_, w_, TF, TW, DF, DW, MUZ = {"no4": ("w_LeeFPV", "w_lee", "W_LEEFPV.BMP", "W_LEEW.BMP", "w_LeeFPV", "w_lee", .7665), "no4t": ("w_LeesFPV", "w_lees", "W_LEESFPV.BMP", "W_LEESW.BMP", "w_LeesFPV", "w_lees", .7665),
    "no5": ("w_no5fpv", "w_no5", "W_NO5FPV.BMP", "W_NO5W.BMP", "w_LeeFPV", "w_lee", .6306), "smle": ("w_smlefpv", "w_smle", "W_SMLEFPV.BMP", "W_SMLEW.BMP", "w_LeeFPV", "w_lee", .7600), "delisle": ("w_delisFPV", "w_delisle", "W_DLFPV.BMP", "W_DLW.BMP", "w_delisFPV", "w_delisle", .5540)}[VAR]
FPV, WLD = PM / (f_ + ".4ds"), PM / (w_ + ".4ds")
SHIFT = (0.0, 0.0, 0.0700 if VAR == "delisle" else 0.1050)                              # carried model: real size, hands of the stock w_lee
only = {a for a in sys.argv[1:]}


def run(*c, log=None):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    if log: (W / log).write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode or "Error" in r.stdout + r.stderr: sys.exit(r.stdout[-1500:] + r.stderr[-2500:])
    return r.stdout.strip()


def shape():
    for n, s in [(VAR, E.script())] + [(VAR + "_lod%d" % k, E.script_world(k)) for k in range(4)]:
        rc, o = SC.run(s, str(W / (n + ".glb"))); assert rc == 0, o; print(n, sum(len(f) for _, _, f in SC.load(str(W / (n + ".glb")))), "triangles")


def bake(kind, size):
    print(kind, [l for l in run(config.BLENDER_EXE, "-b", "--factory-startup", "-t", 8, "-P", config.PIPELINE_DIR / "bake.py", "--", HERE / "lee_enfield.py", W / f"{VAR}_{kind}.npz", W / f"{VAR}_{kind}_maps.npz", size, kind, log=f"{VAR}_bake_{kind}.log").splitlines() if l.startswith("BAKED")])


def paint(kind, tex): print(run(sys.executable, config.PIPELINE_DIR / "paint.py", HERE / "lee_enfield.py", W / f"{VAR}_{kind}_maps.npz", PT / tex))


def check(p):
    a = p.read_bytes(); t = W / (VAR + "_rt.tmp"); h4.save(h4.load(str(p)), str(t)); b = t.read_bytes(); t.unlink(); assert a == b, p


def graft():
    y = E.BORE * 1e-3
    n = wk.graft_fpv(stock_fpv_4ds=wk._find_ci(config.UNPACKED_MODELS_DIR, DF + ".4ds"), npz_path=W / f"{VAR}_fpv.npz", tex_name=TF, out_4ds=FPV, clip_base="#FPVDeisleIdle1", drop_envmap=True, part_overrides={"gunlock01": wk.rel_pose("#FPVDeisleIdle1", 0)[0]["gunlock"]} if VAR == "no4t" else None,
                     dummies={"blsdum": (-MUZ - .0335, E.Y_CTR, y), "flash": (-MUZ - .0195, E.Y_CTR, y), "shdum": (.0495, E.Y_CTR, y)}); 
    if VAR == "delisle":                                                 # the game's model has a second bolt that no clip moves
        rig = h4.load(str(FPV))
        for f in rig["frames"]:
            if f["name"].lower() == "gunlock01": f["instance"], f["lods"] = 0, []
        h4.save(rig, str(FPV))
    check(FPV); print("first person", n, sum(v for v, _ in n.values()), "vertices", sum(t for _, t in n.values()), "triangles")
    z = np.load(W / f"{VAR}_world.npz"); X = np.eye(4); X[3, :3] = SHIFT; D = (25., 144., 625., 0.); rig = h4.load(str(wk._find_ci(config.UNPACKED_MODELS_DIR, DW + ".4ds")))
    m = rig["materials"][0]; m["diffuse_map"] = TW
    if m["flags"] & h4.MTL_ENVMAP: m["flags"] &= ~h4.MTL_ENVMAP; m.pop("env_ratio", None); m.pop("env", None)
    get = lambda q, k: (wk.xform_verts(z[f"v|{q}|{k}"].astype(float), X), z[f"f|{q}|{k}"].astype(int)); root = rig["frames"][0]; root["name"] = w_; root["instance"] = 0
    G = [get(w_, k) for k in range(4)]; M = [get("mag1", k) for k in range(4)]; c = (M[0][0][:, :3].min(0) + M[0][0][:, :3].max(0)) / 2; root["lods"] = [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip(D, G)]
    dum = {"blsdum": (0, y, MUZ), "flash": (0, y, MUZ + .0335), "cardum": (.014, .052, .065), "shdum": (0, y, -.010), "butt": (0, E.T(42, 310)[1] * 1e-3, E.zx(E.BX0) * 1e-3 - .007)}
    for f in rig["frames"][1:]:
        k = f["name"].lower()
        if k == "mag1":
            f["pos"], f["rot"], f["scale"], f["instance"] = tuple(map(float, c)), (0., 0., 0., 1.), (1., 1., 1.), 0
            for v, _ in M: v[:, :3] -= c
            f["lods"] = [wk._pack_lod(d, v, t, 1) for d, (v, t) in zip(D, M)]
        elif k in dum: f["pos"] = tuple(float(q) for q in np.array(dum[k]) + SHIFT)
    h4.save(rig, str(WLD)); check(WLD); print("carried", [(len(a[0]) + len(b[0]), len(a[1]) + len(b[1])) for a, b in zip(G, M)])


def pictures():
    V = wk.render_view; tf, tw = PT / TF, PT / TW; A = dict(with_hands=True, W=760, Hh=520); aim = ("#FPVLeeODaim", 1) if VAR == "no4t" else ("#FPVLeeAim", 10)
    wk.save_sheet([V(FPV, tf, mode="hip", clip_base=c, frame=f, **A) for c, f in (("#FPVDeisleIdle1", 0), aim, ("#FPVDeisleShot", 16), ("#FPVDeisleShot", 18), ("#FPVDeisleReload", 30), ("#FPVDeisleReload", 38))], W / f"{VAR}_in_hands.png", 2)
    m = {"no5": "35:15:0:40:530:260", "smle": "35:15:0:40:700:260"}.get(VAR, "35:15:0:45:660:260"); more = ["205:30:0:50:60:380"] if VAR == "no4t" else ["210:35:0:50:110:380"] if VAR == "smle" else ["215:35:0:40:20:300"]
    print(run(sys.executable, config.PIPELINE_DIR / "close.py", HERE / "lee_enfield.py", W / f"{VAR}_fpv.npz", tf, W / f"{VAR}_closeups.png", "0:0:0:0:200:1180", "180:0:0:0:200:1180", "0:4:0:10:40:330", "180:4:0:10:40:330", *more, m))
    wk.save_sheet([V(WLD, tw, yaw=y, pitch=p, lod=k, W=760, Hh=300) for y, p, k in ((0, 0, 0), (180, 0, 0), (35, 20, 0), (215, 20, 0), (0, 0, 1), (0, 0, 2), (0, 0, 3))], W / f"{VAR}_world_lods.png", 2)


if __name__ == "__main__":
    if len(todo) > 1:
        for v in todo: r = subprocess.run([sys.executable, __file__, v, *[a for a in sys.argv[1:] if a not in ALL]], env={k: q for k, q in os.environ.items() if k != "LE_VARIANT"}); assert r.returncode == 0, v
        sys.exit()
    assert todo, "which rifle? " + " ".join(ALL)
    if not only & {"--paint-only", "--render-only", "--graft-only"}:
        shape()
        if "--shape-only" in only: sys.exit()
        if "--world-only" not in only: bake("fpv", 2048)
        bake("world", 1024)
    if not only & {"--render-only", "--graft-only"}:
        if "--world-only" not in only: paint("fpv", TF)
        paint("world", TW)
    if "--render-only" not in only: graft()
    if "--render-only" not in only and "--no-clips" not in only:
        import lee_clips; print("clips", *lee_clips.make(PM))                                        # hands, bolt, aiming; the same for all five
    if "--graft-only" not in only: pictures()
    print("done", VAR)
