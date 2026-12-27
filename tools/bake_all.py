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
JOBS["n14"] = ("guns/taisho14/nambu14.py", "n14", {})
JOBS["web"] = ("guns/flaregun/webley.py", "web", {})
JOBS["no2"] = ("guns/enfield_no2_revolver/revolver.py", "no2", {})
JOBS.update({"th_" + v: ("guns/thompson/thompson.py", "th_" + v, {"TH_VARIANT": v}) for v in ("m1a1", "m1928")})
JOBS.update({"st_" + v: ("guns/sten/sten.py", "st_" + v, {"ST_VARIANT": v}) for v in ("mk2", "mk2s", "mk5", "mk6s")})
JOBS.update({"mp40": ("guns/mp40/mp40.py", "mp40", {}), "ppsh": ("guns/ppsh41/ppsh41.py", "ppsh", {}), "pps": ("guns/pps43/pps43.py", "pps", {})})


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
