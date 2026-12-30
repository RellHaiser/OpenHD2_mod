"""gammon82_hands.py : lays the player's hands on the Gammon bomb with the tools made for the Breda Mod. 30 (../breda30/breda30_solid.py and breda30_hands.py).
    blender -b --factory-startup -P gammon82_hands.py -- solid      distances to the bomb, to the cap (filled) and to the bomb without it -> work/solid_*.npz
    gammon82_hands.py lib                                           finger poses of the game's own clips -> work/handlib.npz
    gammon82_hands.py fit [bag] [cap]                               -> hold_*.json
bag: the right hand round the bag; it is 94 mm wide, the No. 69 that the game's clip holds only 58. cap: the left one on the screw cap."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "breda30"), str(HERE.parents[1])]
import numpy as np

HOLDS = {
    "bag": dict(s="r", k="bomb", x=(-.35, -.08, .93), z=(-.93, .11, -.34), at=(0, -30, 0), h=(86, 6, 52), tips=("1", "2", "3", "4"), sig=.25, to={"0": (3, 17, -31)}),
    "cap": dict(s="l", k="bomb", x=(.94, .14, .31), z=(.22, -.94, -.25), at=(0, 48, 0), h=(102, 26, 36), tips=("1", "2"), sig=.30, to={"0": (-6, 50, -19.5)}),
}

if "solid" in sys.argv:
    import breda30_solid as BS
    import gammon82 as M
    P = [(n, v * 1e3, f) for n, v, f in M.pieces()]
    for k, w in (("bomb", P), ("cap", [q for q in P if q[0] in ("cap", "fuze", "tape")]), ("body", [q for q in P if q[0] != "cap"])):
        o, d = BS.field(w, (-75, -96, -75), (75, 96, 75)); np.savez(HERE / "work" / ("solid_%s.npz" % k), at=o, d=d); print("FIELD", k, d.shape, d.min())
else:
    import breda30_hands as BH
    BH.HERE, BH.HOLDS = HERE, HOLDS


def fit(n): BH.fit(n)


if __name__ == "__main__" and "solid" not in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    if sys.argv[1] == "lib": BH.lib()
    else:
        with ProcessPoolExecutor(3) as ex: list(ex.map(fit, sys.argv[2:] or list(HOLDS)))
