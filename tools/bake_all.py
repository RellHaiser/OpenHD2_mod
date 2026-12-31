"""Shapes and bakes of several models at once, three Blenders side by side; the build script's --paint-only does the rest.
    py -3 tools/bake_all.py p08 p08sil n14:fpv ...      (:fpv or :world for one half only)"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT)]
import config
import sculta as SC

JOBS = {"p08": ("guns/p08/p08.py", "p08", {"P08_SILENCED": "0"}), "p08sil": ("guns/p08/p08.py", "p08sil", {"P08_SILENCED": "1"})}
JOBS.update({v: ("guns/pistols/pistols.py", "pis_" + v, {"PISTOL": v}) for v in ("p38", "b34", "hp35", "m35a")})
JOBS.update({"colt": ("guns/colt1911/colt1911.py", "colt1911", {}), "tok": ("guns/tokarev/tokarev.py", "tokarev", {})})
JOBS["n14"] = ("guns/taisho14/nambu14.py", "n14", {})
JOBS["web"] = ("guns/flaregun/webley.py", "web", {})
JOBS["no2"] = ("guns/enfield_no2_revolver/revolver.py", "no2", {})
JOBS.update({"th_" + v: ("guns/thompson/thompson.py", "th_" + v, {"TH_VARIANT": v}) for v in ("m1a1", "m1928")})
JOBS.update({"st_" + v: ("guns/sten/sten.py", "st_" + v, {"ST_VARIANT": v}) for v in ("mk2", "mk2s", "mk5", "mk6s")})
JOBS.update({"mills36": ("guns/mills36/mills36.py", "mills36", {"MILLS_VARIANT": "no36a"}), "mills36b": ("guns/mills36/mills36.py", "mills36b", {"MILLS_VARIANT": "no36b"}), "no69": ("guns/no69/no69.py", "no69", {}), "type97": ("guns/type97/type97.py", "type97", {}), "sth24": ("guns/stielhandgranate/stielhandgranate.py", "sth24", {})})
JOBS.update({v: ("guns/grenades/new_grenades.py", "gren_" + v, {"GREN_VARIANT": v}) for v in ("srcm35", "mk2", "f1", "m39egg")})
JOBS.update({v: ("guns/explosives/explosives.py", "expl_" + v, {"EXPL_VARIANT": v}) for v in ("smine", "tmine", "limpet", "clam", "dynamite", "bag")})
JOBS.update({v: ("guns/launchers/launchers.py", "lau_" + v, {"LAUNCH_VARIANT": v}) for v in ("bazooka", "pschreck", "pfaust")})
JOBS.update({"mp40": ("guns/mp40/mp40.py", "mp40", {}), "ppsh": ("guns/ppsh41/ppsh41.py", "ppsh", {}), "pps": ("guns/pps43/pps43.py", "pps", {})})
JOBS.update({"cb_" + v: ("guns/carbine/carbine.py", "cb_" + v, {"CB_VARIANT": v}) for v in ("m1", "m1a1", "m2")})
JOBS.update({"k98_" + v: ("guns/k98k/k98k.py", "k98_" + v, {"K98_VARIANT": v}) for v in ("k98", "zf")})
JOBS.update({"le_" + v: ("guns/lee_enfield/lee_enfield.py", v, {"LE_VARIANT": v}) for v in ("no4", "no4t", "no5", "smle", "delisle")})
JOBS.update({"sp_" + v: ("guns/springfield/springfield.py", "sp_" + v, {"SP_VARIANT": v}) for v in ("m1903", "unertl", "a3", "a4", "a1", "a1un")})
JOBS.update({"mos": ("guns/mosin/mosin.py", "mos", {"MOS_VARIANT": "m9130"}), "mos_pu": ("guns/mosin/mosin.py", "mos_pu", {"MOS_VARIANT": "pu"})})
JOBS["g43"] = ("guns/g43/g43.py", "g43", {})
JOBS["mas"] = ("guns/mas36/mas36.py", "mas", {})
JOBS["bar"] = ("guns/bar/bar.py", "bar", {})
JOBS["dp"] = ("guns/dp28/dp28.py", "dp", {})
JOBS["zb"] = ("guns/zb26/zb26.py", "zb", {})
JOBS["dri"] = ("guns/drilling/drilling.py", "dri", {})
JOBS["gar"] = ("guns/garand/garand.py", "gar", {})
JOBS.update({"ar_" + v: ("guns/arisaka/arisaka.py", "ar_" + v, {"AR_VARIANT": v}) for v in ("t38", "t97")})
JOBS["mp44"] = ("guns/mp44/mp44.py", "mp44", {})
JOBS.update({"br_" + v: ("guns/bren/bren.py", "br_" + v, {"BREN_VARIANT": v}) for v in ("mk1", "mk3")})
JOBS.update({"kn_" + v: ("guns/knives/knives.py", "kn_" + v, {"KNIFE": v}) for v in ("fs", "ger")})
JOBS["t100"] = ("guns/japan/type100.py", "t100", {})
JOBS["t99"] = ("guns/japan/type99.py", "t99", {})
JOBS["fm"] = ("guns/french/fm2429.py", "fm", {}); JOBS["m38"] = ("guns/french/mas38.py", "m38", {})
JOBS["b38"] = ("guns/beretta/beretta.py", "b38", {}); JOBS["car"] = ("guns/carcano/carcano.py", "car", {}); JOBS["carsn"] = ("guns/carcano/carcano.py", "carsn", {"CAR_VARIANT": "amigues"})
JOBS["car91"] = ("guns/carcano/carcano.py", "car91", {"CAR_VARIANT": "m91"}); JOBS["car91s"] = ("guns/carcano/carcano.py", "car91s", {"CAR_VARIANT": "m91sn"})
JOBS["svt"] = ("guns/svt40/svt40.py", "svt40", {}); JOBS["m3g"] = ("guns/m3_grease/m3.py", "m3", {})
JOBS.update({v: ("guns/grenades/more_grenades.py", "gren_" + v, {"GREN2_VARIANT": v}) for v in ("f1fr", "rgd33", "rgd33j")})
JOBS["b30"] = ("guns/breda30/breda30.py", "b30", {})


def shapes(job):
    """The .glb files of one model, in a process of its own (the scripts read their variant from the environment)."""
    path, tag, env = JOBS[job]
    code = ("import sys;sys.path[:0]=[%r,%r,%r];import config;config.setup_sys_path();import %s as m,sculta as SC\n"
            "for k in range(-1,4):\n f=%r+('' if k<0 else '_lod%%d'%%k)+'.glb';rc,o=SC.run(m.script() if k<0 else m.script_world(k),f)\n assert rc==0,o[-600:]"
            % (str(ROOT), str(ROOT), str((ROOT / path).parent), Path(path).stem, str((ROOT / path).parent / "work" / tag)))
    r = subprocess.run([sys.executable, "-B", "-c", code], env={**os.environ, **env}, capture_output=True, text=True)
    return job, r.returncode, r.stderr[-700:]


def bake(q):
    job, half = q
    path, tag, env = JOBS[job]
    w, t = (ROOT / path).parent / "work", time.time()
    out = [w / f"{tag}_{half}.npz", w / f"{tag}_{half}_maps.npz"]
    try:
        r = subprocess.run([str(config.BLENDER_EXE), "-b", "--factory-startup", "-t", "4", "-P", str(ROOT / "bake.py"), "--", str(ROOT / path), *map(str, out),
                            "2048" if half == "fpv" else "1024", half], env={**os.environ, **env}, capture_output=True, text=True, errors="replace", timeout=900)
    except subprocess.TimeoutExpired:
        return job, half, False, "over 15 minutes"
    (w / f"{tag}_bake_{half}.log").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    ok = r.returncode == 0 and all(f.exists() and f.stat().st_mtime > t for f in out)
    return job, half, ok, "%.0f s %s" % (time.time() - t, " ".join(l for l in r.stdout.splitlines() if l.startswith("BAKED")) if ok else r.stderr[-500:])


if __name__ == "__main__":
    want = [a.split(":") for a in sys.argv[1:]]
    bad = 0
    with ThreadPoolExecutor(3) as ex:
        for job, rc, err in ex.map(shapes, [w[0] for w in want]):
            print("shape", job, "ok" if rc == 0 else err, flush=True)
            bad += rc != 0
        if bad:
            sys.exit(1)
        for job, half, ok, note in ex.map(bake, [(w[0], h) for w in want for h in (w[1:] or ("fpv", "world"))]):
            print("bake", job, half, "ok" if ok else "FAILED", note, flush=True)
            bad += not ok
    sys.exit(bad > 0)
