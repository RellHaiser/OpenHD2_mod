"""hafthohlladung_hands.py : lays the player's right hand on the handle, with the tools made for the Breda Mod. 30 (../breda30/breda30_solid.py and breda30_hands.py).
    blender -b --factory-startup -P hafthohlladung_hands.py -- solid      distances to the charge -> work/solid_charge.npz
    hafthohlladung_hands.py lib                                            finger poses of the game's own clips -> work/handlib.npz
    hafthohlladung_hands.py fit                                            -> hold_handle.json
The axes are those of the first-person model: y from the igniter to the magnets, 0 in the middle of the grip."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "breda30"), str(HERE.parents[1])]
import numpy as np

HOLDS = {"handle": dict(s="r", k="charge", x=(-.45, -.10, .88), z=(-.88, .06, -.45), at=(0, 0, 0), h=(84, 4, 38), tips=("0", "1", "2", "3", "4"), sig=.30, palm=1)}

if "solid" in sys.argv:
    import breda30_solid as BS
    import hafthohlladung as M
    P = [(n, M._fpv(v, v)[0] * 1e3, f) for n, v, f in M.pieces()]
    o, d = BS.field(P, (-105, -96, -105), (105, 228, 105)); np.savez(HERE / "work" / "solid_charge.npz", at=o, d=d); print("FIELD", d.shape, d.min())
else:
    import breda30_hands as BH
    BH.HERE, BH.HOLDS = HERE, HOLDS

if __name__ == "__main__" and "solid" not in sys.argv:
    if sys.argv[1] == "lib": BH.lib()
    else: BH.fit("handle")
