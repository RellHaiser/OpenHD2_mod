"""shape.py GUN [level ...] : writes and runs a gun's Sculta text (work/TAG.glb, TAG_lodK.glb) without baking; lists every faulty part. -1 = first person."""
import subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[1]; sys.dont_write_bytecode = True; sys.path[:0] = [str(H), str(R)]
import config; config.setup_sys_path()
import importlib, sculta as SC
TAG = {'type100': 't100', 'type99': 't99'}
g = sys.argv[1]; m = importlib.import_module(g)
for k in [int(a) for a in sys.argv[2:]] or [-1]:
    f = str(H / 'work' / (TAG[g] + ('' if k < 0 else '_lod%d' % k) + '.glb')); rc, o = SC.run(m.script() if k < 0 else m.script_world(k), f)
    if rc: print(k, 'FAILED', o[-300:]); subprocess.run([sys.executable, '-B', str(R / 'tools/check_parts.py'), f[:-4] + '.sculta'])
    else: P = SC.load(f); print(k, 'ok', len(P), 'parts', sum(len(t) for _, _, t in P), 'triangles')
