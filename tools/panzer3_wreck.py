"""The burnt-out Panzer III Ausf. E of Africa 2: what tools/build_panzer3_wreck.py builds, written with the tank's own parts (panzer3_parts.py) and changed where the fire and the bang were at work.

text(LEVEL, KIND) gives Sculta's text of a level: KIND 'turret' (the gun that one can man, and the turret that lies on the ground) or 'hull' (without its turret, open where it stood).
painted(...) is the paint of both: what is left of the sand, rust, soot and ash. `keep` gets what the normal and specular maps are made of.

Millimetres and names as in panzer3_source.py. Pieces that move by themselves have frames of their own here: the cupola's lids (lidR, lidL) with the dark below them (lidhole), the boxes with the
engine's gratings (Box23 right, Box22 the left one, which lies beside the wreck).
"""
import numpy as np

import panzer3_paint as colours
import panzer3_parts as plan
import panzer3_source as s
import panzer3_tracks as tracks
from jeep_paint import askew, mix, spots
from surf import ss
from surface_maps import gloss_of

LOST = ('lampglass', 'glass', 'spadehandle', 'axehandle', 'bottle', 'crowbar', 'clamps', 'jackfeet', 'axe', 'horn', 'lamps', 'visorbolts', 'stays')      # what the fire and the soldiers after it took
GONE = ('Krabice01', 'Krabice02', 'Krabice03', 'Cylinder06', 'BARREL01_00')
SAG = 0.060                                              # the springs have lost their temper: the hull hangs lower between its wheels
RING, RACE = 738.0, 772.0                                # the opening the turret stood on, and the ball race round it
ROOM = (-865, 865, 330, 1396, -560, 1640)                # the room inside: x, y, z
colours.TURRET += ('lidR', 'lidL', 'lidhole')


def hole(at, out, r=27):
    """Where a shot went through: a dark round with a torn lip."""
    return s.turned([(0, -3), (r, -3), (r, 3), (0, 3)], at, out, 10), s.turned([(r - 2, -4), (r + 22, -4), (r + 15, 7), (r + 5, 15), (r - 2, 9)], at, out, 10)


def text(lv, kind=''):
    L = s.c._STATE['L'] = lv
    s.c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/panzer3_wreck.py, level %d, %s' % (L, kind), 'units("mm")', 'smooth(40)']
    count, seen = {}, {}

    def put(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        for x in e:
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s) | unwrap() | mat("%s",color=%s,roughness=0.7)' % (name, i, x, mat, s.MATS[mat]))

    def part(name, mat, *e, **when):
        frame, piece = name.split('__')
        nth = seen[name] = seen.get(name, -1) + 1        # (the right side comes first)
        if frame in GONE or piece in LOST:
            return
        if name == 'poklop__lid':
            put('lidR__lid', mat, e[0], **when)
            return put('lidL__lid', mat, e[1], **when)
        if name == 'poklop__lidhinges':
            put('lidR__handle', mat, e[4], **when)
            put('lidL__handle', mat, e[5], **when)
            e = e[:4]
        if frame in ('Box19', 'Box04'):                  # (the gun has no frames for the roof's two ports)
            name = 'vez__flag' + piece
        if piece in ('airboxes', 'gridframes', 'intakes'):
            name = ('Box23__', 'Box22__')[nth] + piece
        if name == 'Cylinder46__arm':                    # its roller is off
            name = 'telo__stub'
        if name in ('telo__upper', 'telo__tub') and L < 2:
            wide = 5 if name == 'telo__upper' else 0     # (where the two overlap, the tub's wall is the one that is seen)
            e = ['(%s) | cut(%s)' % (e[0], s.box(*(v + wide * k for v, k in zip(ROOM, (-1, 1, 0, 0, -1, 1)))))]
            if name == 'telo__upper':
                e[0] += ' | cut(%s)' % s.turned([(0, -90), (RING + 14, -90), (RING + 14, 60), (0, 60)], (0, s.DECK, s.AXIS), (0, 1, 0), (40, 28)[L])
        if name == 'vez__frames':                        # their inner sides just behind the windows'
            e = ['(%s) | cut(%s)' % (q, s.box(x0 - 2, x1 + 2, s.GUN[1] - 118, s.GUN[1] + 110, s.GUN[2] + 60, s.GUN[2] + 400)) for q, (x0, x1) in zip(e, s.WINDOWS)]
        put(name, mat, *e, **when)
    if kind == 'turret':
        plan.turret(s, L, part, 'desert')
        put('lidhole__dark', 'Dark', s.turned([(0, 260), (300, 260), (300, 272), (0, 272)], (s.CUPOLA[0], s.ROOF, s.CUPOLA[1]), (0, 1, 0), 16), last=1)
        for name, k, z, y in (('front', 1, 430, 1640), ('back', -1, None, 1745)):
            T = s.turret_plate(name, k)
            at = T.on(z=z, y=y) if z else T.at(*(sum(T.uv(p) for p in T.P) / 4)) + (0, 60, 0)
            dark, lip = hole(at, T.at(0, 0, 1) - T.at(0, 0, 0))
            put('vez__shothole', 'Dark', dark, last=1)
            put('vez__shotlip', 'Steel', lip, last=1)
        return '\n'.join(out) + '\n'
    plan.hull(s, L, part, 'desert')
    plan.gear(s, L, part, 'desert')
    inside(L, put)
    return '\n'.join(out) + '\n'


def inside(L, put):
    """What one sees through the turret's opening: the race with its bolts, and what did not burn."""
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    at = (0, s.DECK, s.AXIS)
    put('telo__race', 'Steel', turned([(RING, -62), (RACE, -62), (RACE, 4), (RING, 4)], at, (0, 1, 0), (40, 28, 20, 14)[L]), last=1)
    put('telo__well', 'Dark', turned([(0, -4), (RING, -4), (RING, 4), (0, 4)], at, (0, 1, 0), (0, 0, 16, 12)[L]), first=2)
    turns = np.arange(24) * np.pi / 12
    put('telo__racebolts', 'Steel', *[turned([(0, 0), (9, 0), (8, 8), (0, 9)], (755 * np.sin(q), s.DECK + 3, s.AXIS + 755 * np.cos(q)), (0, 1, 0), 6) for q in turns], last=0)
    put('telo__gearbox', 'Steel', solid([(880, 325), (880, 600), (1080, 690), (1560, 660), (1640, 560), (1640, 325)], -215, 215, 'side'), last=1)
    put('telo__tunnel', 'Steel', solid([(-560, 325), (-560, 470), (880, 470), (880, 325)], -120, 120, 'side'), last=1)
    bins = [(box(k0, k1, 325, top, z0, z1)) for k0, k1, top, z0, z1 in ((560, 868, 760, -540, -80), (600, 868, 640, 10, 420), (-868, -590, 820, -540, -20), (-868, -640, 560, 120, 520))]
    put('telo__bins', 'Steel', *bins, last=1)
    put('telo__binholes', 'Dark', *[box(k0, k1, 700, 764, z0, z1) for k0, k1, z0, z1 in ((600, 830, -500, -120),)], last=1)
    for x in (s.DRIVER, 560):                                               # the two seats' frames, burnt bare
        put('telo__seats', 'Steel', rod([(x - 190, 520, 800), (x - 190, 520, 1130), (x + 190, 520, 1130), (x + 190, 520, 800)], 15, 6), rod([(x - 190, 520, 800), (x + 190, 520, 800)], 15, 6),
            rod([(x - 170, 520, 800), (x - 160, 900, 690), (x + 160, 900, 690), (x + 170, 520, 800)], 14, 6), rod([(x, 325, 960), (x, 520, 960)], 30, 7), last=0)
        put('telo__springs', 'Steel', *[rod([(x - 180, 522, z), (x + 180, 522, z)], 6, 4) for z in (860, 930, 1000, 1070)], last=0)
    put('telo__bars', 'Steel', *[box(-865, 865, 326, 372, z - 24, z + 24) for z in (-420, -130, 160, 450, 740)], last=0)
    put('telo__cases', 'Steel', *[rod([p, q], 24, 8) for p, q in (((250, 395, 250), (430, 352, 430)), ((-300, 352, 610), (-420, 352, 400)), ((330, 352, 640), (560, 352, 600)), ((-380, 398, 260), (-215, 398, 60)),
                                                                  ((290, 352, -40), (460, 398, -190)))], last=0)
    for at, out in (((s.UPPER, 1312, 470), (1, 0, 0)), ((-s.TUB, 700, 1240), (-1, 0, 0)), ((130, 1290, s.front_z(1290)), (0, 0.16, 1))):
        dark, lip = hole(at, out, 29)
        put('telo__shothole', 'Dark', dark, last=1)
        put('telo__shotlip', 'Steel', lip, last=1)


# ---- the tracks -------------------------------------------------------------------------------------------------------

TRAIL = ((-5.26, -0.43), (-4.75, -0.335), (-4.22, -0.225), (-3.72, -0.150), (-3.23, -0.125), (-2.72, -0.175), (-2.19, -0.195), (-1.72, -0.115))        # Z, Y as in the game's wreck: its inner face behind the tank


def thrown(wheels, drop):
    """The left track as (solid, with holes): it has come apart above and lies behind the tank. Y of TRAIL is `drop` below the tank's."""
    P, _ = tracks.path(wheels)
    first = min((i for i in range(len(P)) if P[i][1] < 0.2 and P[i][0] < wheels[6][0] + 0.02), key=lambda i: -P[i][0])
    P = np.roll(P, -first, 0)
    stop = next(i for i in range(len(P)) if P[i][1] > 0.95 and P[i][0] < s.ROLLERS[0][0] / 1e3 + 0.02)
    P = np.array([(z, y + drop) for z, y in TRAIL] + P[:stop + 1].tolist() + [(1.235, 1.028), (1.135, 0.965), (1.075, 0.870), (1.055, 0.765)])
    d = np.diff(P, axis=0)
    way = np.concatenate(([0], np.cumsum(np.linalg.norm(d, axis=1)), [0]))
    n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]
    a, b = np.vstack((n[:1], n)), np.vstack((n, n[-1:]))
    out = (a + b) / (1 + (a * b).sum(1))[:, None]

    def ribbon(*q):
        V, T = tracks.t.ribbon(P, way, out, *q)
        return V[:-2], T[:-2]                            # (without the piece that would close it)
    X0, X1, OUT, BAR = tracks.X0, tracks.X1, tracks.OUT, tracks.BAR
    solid = [ribbon(X0, OUT, X1, OUT, *tracks.FACE, (0, 1)), ribbon(X0, 0.0, X1, 0.0, *tracks.INSIDE, (0, -1))]
    solid += [ribbon(x, OUT, x, 0.0, *tracks.SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    holes = [ribbon(X0, h, X1, h, *(tracks.BARS if h == BAR else tracks.LOWER), (0, 1)) for h in tracks.LAYERS]
    v = [tracks.EDGE[0] + (tracks.EDGE[1] - tracks.EDGE[0]) * (BAR - h) / 0.106 for h in (BAR, OUT - 0.002)]
    holes += [ribbon(x, BAR - 0.0005, x, OUT - 0.002, *v, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    for x in tracks.HORNS:
        holes += [ribbon(x + e, tracks.FOOT, x + e, tracks.HORN, *tracks.TEETH, (-1 if e < 0 else 1, 0)) for e in (-0.022, -0.007, 0.007, 0.022)]
    res = []
    for V, T in (tracks.t.joined(solid), tracks.t.joined(holes)):
        V[:, 0] += 0.045 * np.clip(-V[:, 2] - 1.9, 0, 9) ** 2 * 0.5                    # it lies a little askew
        res.append((V * (-1, 1, 1, -1, 1, 1, 1, 1), T[:, ::-1]))
    return res


# ---- the paint --------------------------------------------------------------------------------------------------------

def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    """The desert's paint where it is left, scorched; bare rust, soot round the openings, white ash and sand on what is flat.
    `keep` (a dict) gets for every texel `light` and `gloss` of the highlight, 0 to 1, and `relief` in metres."""
    c = colours.painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    turret, wheel = np.isin(frame, colours.TURRET), np.isin(frame, colours.WHEELS)
    x, y, z = p.T
    up, ao = np.clip(n[:, 1], 0, 1), np.clip(ao, 0, 1)
    big, mid, fine, grit = noise(p, 2.3, 20), noise(p, 9, 21), noise(p, 60, 22), noise(p, 300, 23)
    lit = (0.34 + 0.66 * ao)[:, None]

    # ---- where it burnt hottest: the engine, round the turret's opening, the turret's roof
    hot = np.where(wheel, 0.52, np.where(turret, 0.42 + 0.20 * ss(1.80, 2.05, y), 0.24 + 0.46 * ss(-0.3, -1.0, z) * ss(0.7, 1.2, y) + 0.30 * ss(1.5, 0.8, np.hypot(x, z - s.AXIS / 1e3)) * ss(1.0, 1.35, y)))
    f = 0.42 * big + 0.34 * mid + 0.16 * fine + 0.08 * grit
    gone = ss(0.60, 0.68, f + 0.34 * (hot - 0.25))
    edge = ss(0.52, 0.60, f + 0.34 * (hot - 0.25)) * (1 - gone)
    metal = ~np.isin(kind, ('Rubber', 'Dark', 'Canvas', 'Wood'))
    c = mix(c * 0.86, c * (0.52, 0.46, 0.42), edge)                          # blistered and brown before it is gone
    rust = np.stack((108 + 34 * (fine - 0.5) + 26 * (mid - 0.5), 73 + 24 * (fine - 0.5) + 20 * (mid - 0.5), 50 + 14 * (fine - 0.5) + 14 * (mid - 0.5)), 1)
    deep = np.array((70.0, 46, 36))
    rust = mix(rust, deep, 0.75 * ss(0.46, 0.66, 0.6 * noise(p, 5, 24) + 0.4 * fine))
    rust = mix(rust, (138, 100, 68), 0.40 * ss(0.62, 0.78, 0.5 * mid + 0.5 * grit))
    c = np.where(metal[:, None], mix(c, rust * lit, 0.94 * gone), c)
    ash = np.where(kind == 'Rubber', ss(0.35, 0.65, 0.5 * mid + 0.5 * fine), 0)
    c = mix(c, np.array((104.0, 98, 90)) * lit, 0.55 * ash)
    # ---- soot: licked up over the openings
    lick = noise(p * (1, 0.25, 1), 9, 25)
    foot = np.minimum(np.abs(y - 1.31) + np.maximum(0, np.abs(z + 1.14) - 0.45), 9)           # the air intakes
    soot = 0.42 * ss(0.56, 0.74, 0.40 * noise(p, 3.4, 26) + 0.30 * lick + 0.20 * fine + 0.10 * grit) + 0.45 * ss(0.30, 0.05, foot) * ~turret * ~wheel
    soot += turret * 0.50 * ss(0.44, 0.72, 0.7 * lick + 0.3 * fine) * (ss(0.20, 0.0, np.abs(y - 1.95)) + np.isin(frame, ('poklop', 'lidR', 'lidL')) * 0.6)
    c = mix(c, (24, 22, 21), np.clip(soot, 0, 0.82) * metal)
    # ---- ash and sand on top
    c = mix(c, np.array((150.0, 144, 134)) * lit, 0.30 * up ** 2 * ss(0.56, 0.74, 0.35 * mid + 0.45 * fine + 0.20 * grit) * gone)
    drift = up ** 3 * ss(0.44, 0.70, 0.55 * big + 0.45 * mid) * (0.35 + 0.65 * ss(1.0, 0.55, ao)) + 0.55 * ss(0.62, 0.30, y) * ss(0.35, 0.65, mid) * ~turret
    drift = np.clip(0.62 * drift, 0, 0.72)
    c = mix(c, np.array((168.0, 141, 98)) * lit * (0.9 + 0.2 * fine)[:, None], drift)
    # ---- inside: black, rust on what stands out
    a, b, e, g, h, i = (v / 1e3 for v in ROOM)
    room = np.isin(frame, ('telo',)) & (x > a - .02) & (x < b + .02) & (y > e - .02) & (y < g + .005) & (z > h - .02) & (z < i + .02) & ~np.isin(piece, ('race', 'racebolts'))
    q = mix(np.tile((40.0, 36, 33), (len(p), 1)), rust * 0.72, 0.75 * ss(0.44, 0.62, 0.5 * mid + 0.5 * fine) + 0.15 * up)
    q = mix(q, (128, 112, 84), 0.42 * up * ss(0.42, 0.68, 0.4 * mid + 0.4 * fine + 0.2 * grit))
    c = np.where(room[:, None], q * (0.42 + 0.58 * ao)[:, None], c)
    k = kind == 'Dark'
    c[k] = (np.array((17.0, 16, 15)) * (0.8 + 0.4 * fine)[:, None])[k]
    k = np.isin(piece, ('shotlip', 'race', 'racebolts'))
    torn = ss(0.4, 0.7, fine)
    c[k] = mix(rust * 0.8, (142, 128, 112), 0.55 * torn)[k]
    if keep is not None:
        paint = np.isin(kind, ('Paint', 'Wheel'))
        dull = np.clip(soot, 0, 0.82) + 1.2 * drift
        # scorched paint has a little of its shine left, rust and soot have none, the lips of the shots are bare steel
        light = np.where(paint, 0.13 * (0.75 + 0.5 * mid) + 0.07 * ss(6.0, 1.0, d * 1e3), np.where(kind == 'Dark', 0.02, 0.11))
        light = light + (0.055 + 0.03 * grit - light) * gone * metal
        light = np.where(k, 0.12 + 0.30 * torn, light) * (1 - 0.85 * np.clip(dull, 0, 1)) * ao ** 0.8
        rough = np.where(k, 0.60 - 0.12 * torn, np.where(paint, 0.62, 0.72) + 0.20 * gone + 0.10 * edge + 0.14 * (fine - 0.5)) + 0.2 * dull
        # what is left of the paint stands above the rust and has blistered at its edges; the rust is pitted; sand fills it again
        relief = paint * (0.00045 * (1 - gone) + 0.00055 * edge * (fine - 0.35)) + metal * gone * (0.0012 * (fine - 0.5) + 0.0007 * (grit - 0.5))
        relief *= 1 - np.clip(1.3 * drift, 0, 1)
        for q, way in colours.turret_joints(p, n, part):
            relief -= 0.0016 * q * ss(0.0062, 0.0022, way)
        q = np.flatnonzero(np.isin(part, ('poklop__drum', 'lidR__lid', 'lidL__lid')) & (n[:, 1] > -0.3))
        if len(q):
            relief[q] += 0.0030 * ss(0.0135, 0.0085, spots(p[q], colours.bolt_places(), 0.03)[0])
        keep.update(light=light, gloss=gloss_of(rough), relief=relief * (kind != 'Dark'))
    return c
