"""The Panther Ausf. G's tracks: those of the Ausf. A (panther_tracks.py), which run over the same wheels. Only the order of the bars' vertices is new: this wreck's track leaves the bars away, all but the
vertices that the game moves with the wheels, as panzer3_tracks.py explains."""
import panther_tracks as base
from panther_tracks import *            # noqa: F401,F403
from panzer3_tracks import first, moved      # noqa: F401


def mesh(wheels, side):
    solid, bars = base.mesh(wheels, side)
    return [solid, first(bars, wheels[side])]
