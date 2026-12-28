"""shape.py [level ...] : writes and runs beretta.py's Sculta text (work/b38.glb, b38_lodK.glb) without baking; lists every faulty part. -1 = first person."""
import subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[1]; sys.dont_write_bytecode = True; sys.path[:0] = [str(H), str(R)]
import config; config.setup_sys_path()
import beretta as M, sculta as SC
for k in [int(a) for a in sys.argv[1:]] or [-1]:
    f = str(H / 'work' / (M.TAG + ('' if k < 0 else '_lod%d' % k) + '.glb')); rc, o = SC.run(M.script() if k < 0 else M.script_world(k), f)
    if rc: print(k, 'FAILED', o[-300:]); subprocess.run([sys.executable, '-B', str(R / 'tools/check_parts.py'), f[:-4] + '.sculta'])
    else: P = SC.load(f); print(k, 'ok', len(P), 'parts', sum(len(t) for _, _, t in P), 'triangles')
