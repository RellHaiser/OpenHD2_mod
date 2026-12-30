"""hafthohlladung_picture.py OUT.bmp : the charge's picture for the inventory, 256 x 128, on the cloth of the other new grenades' (mods/New_Grenades/Maps)"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import close as C
import config
import numpy as np
from PIL import Image

a = np.asarray(Image.open(config.REPO / "mods/New_Grenades/Maps/wi_it-srcm35.bmp").convert("RGB"), float)
cloth = a.copy(); t = np.linspace(0, 1, 96)[None, :, None]; cloth[:, 84:180] = a[:, 83::-1][:, np.minimum(np.arange(96), 83)] * (1 - t) + a[:, 180:256][:, ::-1][:, np.clip(np.arange(96) - 20, 0, 75)] * t      # the bare cloth, from both sides
V, F = C.load(str(HERE / "hafthohlladung.py"), str(HERE / "work" / "fpv.npz")); tex = np.asarray(Image.open(config.BUILD_PACK_DIR / "Maps" / "W_HAFTHOHLFPV.BMP").convert("RGB"), float)
big = C.draw(V, F, tex, (246, 12, 0, 145, 0, 1024 / 1.52), W=1024, Hh=512, S=1).astype(float); on = (np.abs(big - (150, 158, 166)).max(-1) > 1.5).astype(float)
small = lambda q: q.reshape(128, 4, 256, 4, -1).mean((1, 3)); m = small(on[..., None]); im = small(big * on[..., None]) * 1.12
sh = np.roll(np.roll(m[..., 0], 3, 1), 2, 0)
for _ in range(3): sh = sum(np.roll(np.roll(sh, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
out = cloth * (1 - .55 * sh[..., None]) * (1 - m) + im
Image.fromarray(np.clip(out, 0, 255).astype("u1")).save(sys.argv[1])
