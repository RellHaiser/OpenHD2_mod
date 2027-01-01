"""The Sturmgeschuetz's tracks are the Panzer III Ausf. J's; the vertices that the game moves come first, so that the wreck's track can leave out the others (panzer3_tracks.first)."""
import panzer3j_tracks as base
from panzer3_tracks import first, moved  # noqa: F401
from panzer3j_tracks import *            # noqa: F401,F403


def mesh(wheels, side):
    return [first(part, wheels[side]) for part in base.mesh(wheels, side)]
