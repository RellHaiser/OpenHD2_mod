"""sights.py GUN OUT.png [back mm] [fov] : what the eye sees along the line of sight of the unbaked shape (red cross = the middle of the picture)."""
import sys, importlib, math
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[1]; sys.dont_write_bytecode = True; sys.path[:0] = [str(H), str(R)]
import config; config.setup_sys_path()
import close as C, look_glb as L
m = importlib.import_module(sys.argv[1]); V, F, t = L.mesh(str(H / 'work' / (m.TAG + '.glb'))); C.smooth = lambda tex, x, y: tex[0, np.clip(np.round(x).astype(int), 0, tex.shape[1] - 1)]
back = float(sys.argv[3]) if len(sys.argv) > 3 else 200; z = m._r[0] - back; e = np.array([m.OFF(0), m.line(z), z]) * 1e-3; a = math.atan2(m.line(100) - m.line(0), 100); c, s = math.cos(-a), math.sin(-a)
M = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); V = V.copy(); V[:, :3] = (V[:, :3] - e) @ M.T if (np.array([0, math.sin(a), math.cos(a)]) @ M.T)[1] ** 2 < 1e-9 else (V[:, :3] - e) @ M; V[:, 3:6] = V[:, 3:6] @ M.T
Image.fromarray(np.vstack([C.through(V, F, t, (0, 0, 0), f) for f in ([float(sys.argv[4])] if len(sys.argv) > 4 else [60, 12])])).save(sys.argv[2])
