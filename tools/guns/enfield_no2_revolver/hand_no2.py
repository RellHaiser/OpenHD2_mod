"""hand_no2.py : the right hand on the Enfield No.2 with the common tool (tools/hand_fit.py), since 12-27; grip_fit.py was its first version and still holds the gun's shape. Writes fingers.json for clips.py."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
os.environ["NO2_SHAPE"] = "1"                                                   # only the gun's shape, not its own grid
import grip_fit as GF
import hand_fit as HF
import numpy as np


def spec():
    R = GF.R
    return HF.Spec("#FPVEnfield", GF.still, GF.TR, tuple(GF.PIN), float(np.degrees(GF.PULLED)), half=3.7, touch_y=-8.0, thumb=(float(GF.THUMB[0]), 14.0, -30.0), thumb_pull=1.0, thumb_down=(.28, .55), starts=((0, 0, 0), (4, -4, 4), (4, -10, 2), (6, -14, 0), (8, -6, -4), (2, -12, 6)), wrap=R.GWL, guard=(np.vstack([GF.GU, [GF.PIN]]), 5.2), lo=(-26.0, -92.0, -110.0), hi=(26.0, 56.0, 40.0))


if __name__ == "__main__":
    HF.fit(spec, HERE / "fingers.json")
