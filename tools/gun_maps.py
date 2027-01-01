"""gun_maps.py : normal and specular maps for finished guns of tools/guns, beside the pictures and models they have (docs/Weapon_Pipeline.md, "Normal and specular maps").

    python tools/gun_maps.py b34 p38 ... [--stage shape,bake,paint,maps] [--half fpv|world] [--rounded MM]

The names are those of bake_all.py. No `work` folder of the first build is needed: the shapes are made again, and bake.py takes the texture's layout from the
packaged model. The gun's `paint` paints its picture once more and tells in SHOWN what the maps are made of. The new picture must look like the package's:
`paint` prints how far they are apart (0 to 255) on the gun itself, without the filler between the pieces, and stops at more than SAME (SCRATCHED for guns with a limit of their own). Hairline scratches lie elsewhere (surf.scratches picks them by the number of
texels) and stamps may have another font; wear, dirt and grooves are in the same places. Results in config.BUILD_PACK_DIR/Maps; copy only the .dds files
into the mod: its pictures stay.
First person gets both maps, the carried model a specular one.
"""
import argparse
import os
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT)]
import bake_all                                                              # noqa: E402
import config                                                                # noqa: E402
import hd2_4ds                                                               # noqa: E402

# job: the mod's folder, its first-person and its carried model
GUNS = {"colt": ("Pistols", "w_coltfpv", "w_colt"), "tok": ("Pistols", "w_tokarevfpv", "w_tokarev"), "p08": ("Pistols", "w_paraFPV", "w_para"),
        "p08sil": ("Pistols", "w_parasil_fpv", "w_parasil"), "no2": ("Pistols", "w_enfieldfpv", "w_enfield"), "n14": ("Pistols", "w_taishofpv", "w_taisho"),
        "web": ("Pistols", "w_flaregunfpv", "w_flare")}
GUNS.update({g: ("New_Pistols", "w_%sFPV" % g, "w_" + g) for g in ("p38", "b34", "hp35", "m35a")})
GUNS.update({"mp40": ("Submachine_Guns", "w_40mpfpv", "w_40mp"), "th_m1a1": ("Submachine_Guns", "w_thomFPV", "w_thom"), "st_mk2": ("Submachine_Guns", "w_stenfpv", "w_sten"),
             "st_mk2s": ("Submachine_Guns", "w_s_stenFPV", "w_stensil"), "ppsh": ("Submachine_Guns", "w_spaginFPV", "w_spagin"), "pps": ("Submachine_Guns", "w_PPShFPV", "w_ppsh")})
GUNS.update({j: ("New_Submachine_Guns", "w_%sfpv" % g, "w_" + g) for j, g in {"th_m1928": "thom28", "st_mk5": "stenmk5", "st_mk6s": "stenmk6s", "t100": "type100", "b38": "beretta38", "m38": "mas38", "m3g": "m3"}.items()})
GUNS.update({"zb": ("Light_Machine_Guns", "w_26ZBfpv", "w_26ZB"), "bar": ("Light_Machine_Guns", "w_barFPV", "w_Bar"), "br_mk1": ("Light_Machine_Guns", "w_brenFPV", "w_bren"), "dp": ("Light_Machine_Guns", "w_degFPV", "w_deg"),
             "br_mk3": ("New_Light_Machine_Guns", "w_bren3fpv", "w_bren3"), "t99": ("New_Light_Machine_Guns", "w_type99fpv", "w_type99"), "fm": ("New_Light_Machine_Guns", "w_fm2429fpv", "w_fm2429")})
GUNS.update({j: ("Rifles", f, w) for j, (f, w) in {"k98_k98": ("w_98KFPV", "w_98k"), "k98_zf": ("w_98ksFPV", "w_98ks"), "le_no4": ("w_LeeFPV", "w_lee"), "le_no4t": ("w_LeesFPV", "w_lees"), "le_delisle": ("w_delisFPV", "w_delisle"),
             "sp_a1": ("w_springFPV", "w_spring"), "sp_a1un": ("w_springoFPV", "w_springo"), "mos": ("w_mosnagfpv", "w_mosnag"), "ar_t38": ("w_arisFPV", "w_arisaka"), "ar_t97": ("w_s_arisFPV", "w_s_arisaka"),
             "mas": ("w_masfpv", "w_MAS")}.items()})
GUNS.update({"gar": ("Rifles", "w_garandfpv", "w_garand"), "cb_m1": ("Rifles", "w_m1carabFPV", "w_m1carab"), "g43": ("Rifles", "w_g43fpv", "w_g43"), "mp44": ("Rifles", "w_44mpFPV", "w_44mp"),
             "dri": ("Rifles", "w_sidebysideFPV", "w_sidebyside"), "cb_m1a1": ("New_Rifles", "w_m1a1fpv", "w_m1a1"), "cb_m2": ("New_Rifles", "w_m2carfpv", "w_m2car"), "svt": ("New_Rifles", "w_svt40fpv", "w_svt40")})
GUNS.update({j: ("New_Rifles", f, w) for j, (f, w) in {"le_no5": ("w_no5fpv", "w_no5"), "le_smle": ("w_smlefpv", "w_smle"), "sp_a3": ("w_spr03a3FPV", "w_spr03a3"), "sp_a4": ("w_spr03a4FPV", "w_spr03a4"),
             "mos_pu": ("w_mospuFPV", "w_mospu"), "car": ("w_carcanofpv", "w_carcano"), "car91": ("w_car91fpv", "w_car91"), "car91s": ("w_car91sfpv", "w_car91s")}.items()})
GUNS.update({j: ("Grenades", f, w) for j, (f, w) in {"mills36": ("w_No36aFPV", "w_No36a"), "mills36b": ("w_No36bFPV", "w_No36b"), "no69": ("w_No69FPV", "w_No69"), "type97": ("w_97typeFPV", "w_97type"),
             "sth24": ("w_sthndgrFPV", "w_sthndgr")}.items()})
GUNS.update({j: ("New_Grenades", "w_%sfpv" % g, "w_" + g) for j, g in {"srcm35": "srcm35", "mk2": "m1gran", "f1": "f1gran", "m39egg": "m39egg", "f1fr": "f1fr", "rgd33": "rgd33", "rgd33j": "rgd33j"}.items()})
GUNS.update({"kn_fs": ("Knives", "w_cknifefpv", "w_cknife"), "kn_ger": ("Knives", "w_gerknifeFPV", "w_gerknife"), "bazooka": ("Launchers", "w_bazookFPV", "w_bazooka"),
             "pfaust": ("Launchers", "w_panzerFPV", "w_panzer"), "pschreck": ("Launchers", "w_pschrek_fpv", "w_panschr")})
GUNS.update({j: ("Explosives", f, w) for j, (f, w) in {"smine": ("w_antimanfpv", "w_antiman"), "tmine": ("w_antitankfpv", "w_antitank"), "limpet": ("d_magmineFPV", "d_magmine"), "clam": ("w_chargefpv", "w_charge"),
             "dynamite": ("w_dynamitefpv", "w_dynamite"), "bag": ("d_explbagfpv", "d_explbag")}.items()})
SAME = 2.5
SCRATCHED = {"kn_ger": 3.6}         # its grip fills 40 % of the picture, and the hairline scratches in wood fall elsewhere each time; averaged over 32 texels it is below 1


def paths(job, half):
    """The packaged model, its picture, and the beginning of the names in the gun's `work` folder."""
    mod, fpv, world = GUNS[job]
    model = ROOT.parent / "mods" / mod / "Models" / ((fpv if half == "fpv" else world) + ".4ds")
    m, count = hd2_4ds.load(str(model)), {}
    for f in m["frames"]:
        for g in (g for l in f.get("lods") or [] for g in l["groups"]):
            count[g["material"]] = count.get(g["material"], 0) + len(g["faces"])
    name = m["materials"][max(count, key=count.get) - 1]["diffuse_map"]      # most of the gun has it
    picture = next(p for p in (ROOT.parent / "mods" / mod / "Maps").iterdir() if p.name.lower() == name.lower())
    path, tag, env = bake_all.JOBS[job]
    return model, picture, (ROOT / path).parent / "work" / ("%s_%s" % (tag, half))


def ran(what, r, log):
    log.write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode:
        raise SystemExit("%s failed: %s" % (what, (r.stderr or r.stdout)[-900:]))
    return r.stdout


def bake(job, half):
    model, _, w = paths(job, half)
    path, _, env = bake_all.JOBS[job]
    r = subprocess.run([str(config.BLENDER_EXE), "-b", "--factory-startup", "-t", "5", "-P", str(ROOT / "bake.py"), "--", str(ROOT / path), "%s.npz" % w, "%s_maps.npz" % w,
                        "2048" if half == "fpv" else "1024", half, "--layout", str(model)], env={**os.environ, **env}, capture_output=True, text=True, errors="replace")
    out = ran("bake", r, Path("%s_bake.log" % w))
    if "LAYOUT of" not in out or "BAKED" not in out:
        raise SystemExit("bake %s %s: %s" % (job, half, (r.stderr or out)[-900:]))
    return "layout of " + model.name


def pixels(path):
    d = Path(path).read_bytes()
    at, = struct.unpack_from("<I", d, 10)
    w, h = struct.unpack_from("<ii", d, 18)
    return np.frombuffer(d, "u1", w * h * 3, at).reshape(h, w, 3).astype(int)


def painted(job, half):
    _, picture, w = paths(job, half)
    path, _, env = bake_all.JOBS[job]
    r = subprocess.run([sys.executable, "-B", str(ROOT / "paint.py"), str(ROOT / path), "%s_maps.npz" % w, "%s.bmp" % w, "--maps", "%s_shown.npz" % w], env={**os.environ, **env}, capture_output=True, text=True, errors="replace")
    ran("paint", r, Path("%s_paint.log" % w))
    d = np.abs(pixels("%s.bmp" % w) - pixels(picture)).max(2)
    m = np.load("%s_maps.npz" % w)["mask"]
    k = len(m) // len(d)
    d = d[m.reshape(len(d), k, len(d), k).all((1, 3))[::-1]]                 # the bake is finer, and its first row is the picture's top
    if d.mean() > SCRATCHED.get(job, SAME):
        raise SystemExit("%s %s: painted again it is not %s (mean %.2f of 255)" % (job, half, picture.name, d.mean()))
    return "%s: mean difference %.3f, %.2f%% of the texels by more than 8" % (picture.name, d.mean(), 100 * (d > 8).mean())


def maps(job, half, rounded):
    _, picture, w = paths(job, half)
    r = subprocess.run([str(config.BLENDER_EXE), "-b", "--factory-startup", "-t", "5", "-P", str(ROOT / "hand_maps.py"), "--", "%s.npz" % w, "%s_shown.npz" % w,
                        str(config.BUILD_PACK_DIR.resolve() / "Maps" / picture.stem), *(["--specular-only"] if half == "world" else ["--apart", "--rounded", str(rounded)])], capture_output=True, text=True, errors="replace")
    out = ran("hand_maps", r, Path("%s_dds.log" % w))
    said = [l for l in out.splitlines() if "highlight" in l]
    if not said:
        raise SystemExit("hand_maps %s %s: %s" % (job, half, (r.stderr or out)[-900:]))
    return said[-1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("jobs", nargs="+", choices=list(GUNS))
    p.add_argument("--stage", default="shape,bake,paint,maps")
    p.add_argument("--half", default="fpv,world")
    p.add_argument("--rounded", type=float, default=1.0, help="millimetres, the edges in the normal map")
    a = p.parse_args()
    stages = a.stage.split(",")
    for j in a.jobs:
        ((ROOT / bake_all.JOBS[j][0]).parent / "work").mkdir(exist_ok=True)
    if "shape" in stages:
        for j in a.jobs:
            _, code, err = bake_all.shapes(j)
            if code:
                sys.exit("shape %s: %s" % (j, err))
            print("shape", j, flush=True)
    steps = {"bake": bake, "paint": painted, "maps": lambda j, h: maps(j, h, a.rounded)}

    def one(q):
        try:
            for s in ("bake", "paint", "maps"):
                if s in stages:
                    t = time.time()
                    said = steps[s](*q)
                    print("%-5s %s %s, %.0f s: %s" % (s, *q, time.time() - t, said), flush=True)
        except SystemExit as e:
            print("FAILED", *q, e, flush=True)
            return 1
        return 0
    with ThreadPoolExecutor(3) as ex:
        sys.exit(sum(ex.map(one, [(j, h) for h in a.half.split(",") for j in a.jobs])) > 0)


if __name__ == "__main__":
    main()
