"""The mount of the MG 34 on the BMW R 75's sidecar and the carrier with two spare drums (tools/build_bmw_mg34.py; bmw_source.py explains the axes and helpers).

The gun turns about (GX, GY, GZ). `telo` is the sidecar's body, `mgfork` turns to the sides, `mgcradle` tilts with the gun.
"""
import numpy as np

GX, GY, GZ = 184.0, 1075.0, 286.0        # a hand's breadth right of the sidecar's middle: the butt has to meet the gunner's right shoulder
BAR = 806.0                              # the bar across the cowl, which the motorcycle has already
TRAY = (-46.0, 722.0, 424.0)             # the drum carrier on the cowl: middle of its bottom
DRUM_R = 68.0                            # a drum's radius
both = (1, -1)


def parts(c, L, let, part):
    box, rod, sheet, cutter, cutter_end, pts, f, CX = c.box, c.rod, c.sheet, c.cutter, c.cutter_end, c.pts, c.f, c.CX

    def turned(P, *q, **k):
        """citroen_source's, with the profile closed over the axis."""
        P = [tuple(p) for p in P]
        P = ([(0, P[0][1])] if P[0][0] else []) + P + ([(0, P[-1][1])] if P[-1][0] else [])
        return c.turned(P, *q, **k)

    def ring(P, *q, **k):
        return c.turned([tuple(p) for p in P] + [tuple(P[0])], *q, **k)

    def ball(at, r):
        return turned([(0.55 * r, -0.84 * r), (r, 0), (0.55 * r, 0.84 * r)] if L else [(0.5 * r, -0.87 * r), (0.87 * r, -0.5 * r), (r, 0), (0.87 * r, 0.5 * r), (0.5 * r, 0.87 * r)], at, (0, 1, 0), 10)

    def lever(a, b, r, knob):
        return [rod([a, b], r, 7), ball(b, knob)]

    Xx, Yy = (1, 0, 0), (0, 1, 0)
    # ---- on the bar: the ring that keeps the collar from sliding, the collar with its clamp, the post
    part('telo__mgring', 'Paint', ring([(23, -40), (30, -40), (31, -38), (31, 36), (30, 38), (23, 38)], (CX, BAR, GZ), Xx, 16), last=1)
    part('telo__mgringbolt', 'Steel', turned([(9, -4), (9, 6), (0, 7)], (CX, BAR + 31, GZ), Yy, 6, exactly=6), last=0)
    part('telo__mgcollar', 'Paint', ring([(23, -46), (33, -46), (35, -43), (35, 43), (33, 46), (23, 46)], (GX, BAR, GZ), Xx, 18), last=2)
    part('telo__mgclamp', 'Paint', *[box(GX - 30, GX + 30, BAR - 62, BAR - 28, z0, z1) for z0, z1 in ((GZ - 13, GZ - 4), (GZ + 4, GZ + 13))], last=1)
    part('telo__mgclampbolt', 'Steel', rod([(GX, BAR - 47, GZ - 22), (GX, BAR - 47, GZ + 26)], 6, 8), *lever((GX - 2, BAR - 47, GZ - 20), (GX - 52, BAR - 60, GZ - 26), 5, 8), last=1)
    part('telo__mgpost', 'Paint', turned([(30, 20), (30, 58), (25, 64), (25, 80), (29, 83), (29, 108), (26, 111)] if L < 2 else [(29, 20), (27, 111)], (GX, BAR, GZ), Yy, 16), last=2)
    part('telo__mgribs', 'Paint', *[cutter_end([(GX + s * 24, BAR + 66), (GX + s * 42, BAR + 30), (GX + s * 38, BAR + 14), (GX + s * 24, BAR + 18)][::s], GZ - 3, GZ + 3) for s in both], last=1)
    part('telo__mglock', 'Steel', turned([(9, -6), (9, 10), (0, 11)], (GX + 28, BAR + 95, GZ), Xx, 8), *lever((GX + 36, BAR + 95, GZ), (GX + 52, BAR + 60, GZ - 10), 5, 8), last=1)

    # ---- the fork: turns on the post
    y0 = BAR + 112
    part('mgfork__hub', 'Paint', turned([(26, y0 - GY), (28, y0 - GY + 2), (28, y0 - GY + 13), (21, y0 - GY + 18), (21, -134)], (GX, GY, GZ), Yy, 16), last=2)
    part('mgfork__yoke', 'Paint', box(GX - 54, GX + 54, GY - 138, GY - 124, GZ - 20, GZ + 20), last=2)
    n = (9, 6, 4)[min(L, 2)]
    top = [(GZ + 17 * np.cos(t), GY + 17 * np.sin(t)) for t in np.linspace(-0.15, np.pi + 0.15, n)]
    part('mgfork__arms', 'Paint', *[cutter([(GZ - 21, GY - 138), (GZ + 21, GY - 138), (GZ + 21, GY - 108), (GZ + 14, GY - 70)] + top + [(GZ - 14, GY - 70), (GZ - 21, GY - 108)], *sorted((GX + s * 53, GX + s * 62))) for s in both], last=2)
    part('mgfork__gussets', 'Paint', *[cutter_end([(GX + s * 53.5, GY - 125), (GX + s * 53.5, GY - 92), (GX + s * 25, GY - 125)][::s], GZ - 3, GZ + 3) for s in both], last=1)
    part('mgfork__bosses', 'Steel', *[ring([(9, -2), (15, -2), (15, 4), (13, 6), (9, 6)], (GX + s * 62, GY, GZ), (s, 0, 0), 12) for s in both], last=1)
    part('mgfork__bolts', 'Steel', *[turned([(6, -2), (6, 5)], (GX + s * 40, GY - 124, GZ + z), Yy, 6, exactly=6) for s in both for z in (-13, 13)], last=0)
    if L == 3:
        part('telo__mgfar', 'Paint', box(GX - 24, GX + 24, 690, GY - 150, GZ - 24, GZ + 24), box(CX - 237, CX + 237, BAR - 22, BAR + 22, GZ - 22, GZ + 22),
             *[box(*sorted((CX + s * 236, CX + s * 246)), 690, BAR + 28, GZ - 34, GZ + 34) for s in both])
        part('mgfork__far', 'Paint', box(GX - 54, GX + 54, GY - 152, GY - 124, GZ - 20, GZ + 20), *[box(*sorted((GX + s * 53, GX + s * 62)), GY - 152, GY + 16, GZ - 17, GZ + 17) for s in both])

    # ---- the cradle: a trough about the receiver's front, its trunnions, the screw that holds the elevation, the catch behind
    wall = [(GZ - 30, GY - 40), (GZ + 30, GY - 40), (GZ + 30, GY - 6), (GZ + 18, GY + 22), (GZ + 12, GY + 27), (GZ - 12, GY + 27), (GZ - 18, GY + 22), (GZ - 30, GY - 6)]
    part('mgcradle__walls', 'Paint', *[cutter(wall, *sorted((GX + s * 34, GX + s * 39))) for s in both], last=2)
    part('mgcradle__floor', 'Paint', box(GX - 38, GX + 38, GY - 43, GY - 38, GZ - 30, GZ + 30), last=2)
    part('mgcradle__trunnions', 'Steel', *[turned([(17, 0), (17, 7), (9, 9), (9, 30), (7, 32)], (GX + s * 38, GY, GZ), (s, 0, 0), 12) for s in both], last=2)
    part('mgcradle__screw', 'Steel', turned([(9, 0), (9, 14), (0, 16)], (GX + 70, GY, GZ), Xx, 8), *lever((GX + 77, GY, GZ), (GX + 84, GY - 44, GZ - 12), 5, 8), last=1)
    part('mgcradle__catch', 'Steel', box(GX - 47, GX - 38, GY - 34, GY - 14, GZ - 40, GZ - 16), rod([(GX - 43, GY - 24, GZ - 36), (GX - 43, GY + 6, GZ - 46)], 4.5, 6), last=1)
    part('mgcradle__rivets', 'Steel', *[turned([(5, -2), (4, 2.5)], (GX + s * 39, GY - 30, GZ + z), (s, 0, 0), 6) for s in both for z in (-22, 0, 22)], last=0)

    # ---- the carrier: a tray on feet, a plate between the drums, a handle, two straps
    tx, ty, tz = TRAY
    part('telo__tray', 'Paint', box(tx - 124, tx + 124, ty, ty + 4, tz - 74, tz + 74), *[box(tx - 124, tx + 124, ty, ty + 24, *sorted((tz + s * 70, tz + s * 74))) for s in both],
         *[box(*sorted((tx + s * 120, tx + s * 124)), ty, ty + 34, tz - 74, tz + 74) for s in both], last=2)
    part('telo__trayfeet', 'Paint', *[box(tx + s * 92 - 12, tx + s * 92 + 12, ty - 40, ty + 2, tz + q * 52 - 12, tz + q * 52 + 12) for s in both for q in both], last=2)
    part('telo__traywall', 'Paint', cutter([(tz - 70, ty + 2), (tz + 70, ty + 2), (tz + 62, ty + 100), (tz + 30, ty + 146), (tz - 30, ty + 146), (tz - 62, ty + 100)], tx - 2.5, tx + 2.5), last=1)
    part('telo__trayhandle', 'Steel', rod([(tx, ty + 138, tz - 40), (tx, ty + 172, tz - 34), (tx, ty + 178, tz - 26), (tx, ty + 178, tz + 26), (tx, ty + 172, tz + 34), (tx, ty + 138, tz + 40)], 6, 7), last=1)

    def strap(x):
        r = DRUM_R + 5
        t = np.linspace(np.radians(-8), np.radians(188), (15, 9)[min(L, 1)])
        P = [(x, ty + 10, tz + 77)] + [(x, ty + 5 + DRUM_R + r * np.sin(a), tz + r * np.cos(a)) for a in t] + [(x, ty + 10, tz - 77)]
        return 'sweep(rect2d(4,26),%s,up=(0,-1,0))' % pts(P)
    part('telo__traystraps', 'Seat', *[strap(tx + s * 60) for s in both], last=1)
    part('telo__traybuckles', 'Steel', *[box(tx + s * 60 - 17, tx + s * 60 + 17, ty + 34, ty + 60, tz + 71, tz + 78) for s in both], last=0)
