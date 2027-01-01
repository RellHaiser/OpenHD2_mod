"""Checks a vehicle's .4ds model and its companion files against what the game looks for (docs/Vehicle_Pipeline.md).

    python tools/vehicle_check.py la_NAME.4ds [la_NAME.4ds ...] [--like OLD.4ds] [--files DIR ...]
                                  [--maps DIR ...] [--max-verts 30000] [-q]

The hit zones (DMla_NAME.4ds), the wreck (Cla_NAME.4ds) and the shadow (sla_NAME.4ds) are looked for beside the model, then in --files.
--like compares with the vehicle this one replaces or was made from: every frame that is no mesh, the wheels' size and the CENTRE box.
What differs there changes how it drives, where people sit, or what it hits.
Exit code 1 when a model has an ERROR: something the game drops, does not find or does not load, or that crashes the original.
A WARN costs an effect, or breaks our own limits.
"""
import argparse
import glob
import math
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h          # noqa: E402
import hd2_5ds as h5         # noqa: E402
import weapon_check as w     # noqa: E402

VERTEX_CAP = 30000           # our own limit for the nearest level of a vehicle without its guns (each gun has the weapons' 30,000)
VIS, DUMMY = w.VIS, w.DUMMY
MAX_AXLES = 12               # the driving values in the missions
STRIP_REACH = 0.05           # m: how far from a wheel's centre, along the vehicle, the track's vertices follow it
DEFORM = ('BODY', 'BUMPER', 'GLASS', 'MIRROR', 'LIGHT', 'WING', 'SPZ', 'DOOR', 'ROOF', 'STEPNEY')
SEAT_FLAGS = {0: 'drives', 1: 'sits', 2: 'stands', 3: 'crouches', 4: 'not drawn', 5: 'keeps his weapon', 6: 'lies', 7: 'astride', 8: 'has a gun',
              9: 'gets in from behind'}


def number(text, key):
    """The number right after `key`, as the game reads it (None: none)."""
    at = text.find(key)
    m = re.match(r'\s*([-+]?\d+)', text[at + len(key):]) if at >= 0 else None
    return int(m.group(1)) if m else None


class VehicleChecker(w.Checker):
    def __init__(self, path, files=()):
        super().__init__(path)
        self.files = [os.path.dirname(os.path.abspath(path))] + list(files)
        self.world = self.matrices(self.frames)

    # ---- geometry --------------------------------------------------------------------------

    @staticmethod
    def matrices(frames):
        """Of each frame: its axes (with its scale and its parents') and its place in the model."""
        out = []
        for f in frames:
            axes, pos = [[c * s for c in row] for row, s in zip(h5.quat_matrix(f['rot']), f['scale'])], f['pos']
            if f['parent']:
                above, base = out[f['parent'] - 1]
                axes, pos = [w.turned(a, above) for a in axes], [a + b for a, b in zip(w.turned(pos, above), base)]
            out.append((axes, pos))
        return out

    @staticmethod
    def points(f, place, level=0):
        axes, pos = place
        for v in struct.iter_unpack('<3f20x', f['lods'][level]['vertices']):
            yield [a + b for a, b in zip(w.turned(v, axes), pos)]

    def extent(self, numbers):
        """The box, in the model, about the meshes of these frames (None: they have none)."""
        p = [q for i in numbers if self.frames[i - 1].get('lods') for q in self.points(self.frames[i - 1], self.world[i - 1])]
        return ([min(c) for c in zip(*p)], [max(c) for c in zip(*p)]) if p else None

    def named(self, start, types):
        return [i for i, f in enumerate(self.frames, 1) if f['type'] in types and f['name'].upper().startswith(start)]

    def parent(self, i):
        above = self.frames[i - 1]['parent']
        return self.frames[above - 1]['name'] if above else ''

    # ---- the parts -------------------------------------------------------------------------

    def size(self, nearest, cap):
        guns = {}
        for i in self.named('HORT', DUMMY):
            seat = self.frames[i - 1]['name'][4:6]
            guns[seat] = sum(len(self.frames[k - 1]['lods'][0]['vertices']) // 32 for k in self.below(i) if self.frames[k - 1].get('lods'))
        own = nearest - sum(guns.values())
        text = '%d vertices in the nearest level' % nearest
        if guns:
            text += ': the vehicle %d, %s' % (own, ', '.join('gun or turret %s %d' % g for g in sorted(guns.items())))
        over = [own] + list(guns.values())
        (self.warn if max(over) > cap else self.info)(text + (', over the cap of %d for each' % cap if max(over) > cap else ''))

    def see_through(self, model, what=''):
        """Most of the vehicle must be solid paint: what has an opacity map is blended and sorted like glass."""
        faces, clear = 0, 0
        for f in model['frames']:
            for g in f['lods'][0]['groups'] if f.get('lods') else ():
                n = len(g['faces']) // 6
                faces += n
                if g['material'] and model['materials'][g['material'] - 1]['flags'] & 0xC0000000:
                    clear += n
        if clear * 2 > faces:
            self.warn('%s%d of the %d triangles are drawn as see-through (material flag 0x40000000 or 0x80000000): only glass and flares should be' % (what, clear, faces))

    def near_cuts(self):
        """The game draws nothing nearer to a camera than 0.1 m. A mesh that reaches through that plane inside the picture is cut open there, and one looks into it."""
        near, w, h_ = 0.1, 0.112, 0.063                  # (half the picture's size at that distance: 80 degrees at 4:3, 16:9 with it)
        for i in [k for k, f in enumerate(self.frames, 1) if f['name'].upper().startswith('CAMERAFPV')]:
            axes, eye = self.world[i - 1]
            size = [math.sqrt(sum(v * v for v in a)) for a in axes]
            cut = []
            for k, f in enumerate(self.frames, 1):
                if not f.get('lods') or f['name'].upper().startswith('BILL'):
                    continue
                P = [[sum((p[n] - eye[n]) * a[n] for n in range(3)) / s for a, s in zip(axes, size)] for p in self.points(f, self.world[k - 1])]
                for g in f['lods'][0]['groups']:
                    if any(self.crosses([P[n] for n in t], near, w, h_) for t in struct.iter_unpack('<3H', g['faces'])):
                        cut.append(f['name'])
                        break
            if cut:
                self.warn('camera "%s" cuts open what is nearer than %.1f m: %s' % (self.frames[i - 1]['name'], near, ', '.join(cut)))

    def shots(self):
        """A shot (*_fNN_NN.5DS) sets the whole place of what it moves: it has to begin and end with the part as the model has it, or the gun stays askew after the first shot."""
        for path in sorted(glob.glob(glob.escape(os.path.splitext(self.path)[0]) + '_f[0-9][0-9]_[0-9][0-9].5DS')):
            name, anim = os.path.basename(path), h5.load(path)
            for o in anim['objects']:
                f = next((f for f in self.frames if f['name'] == o['name']), None)
                if f is None:
                    self.error('%s moves "%s", which the model does not have' % (name, o['name']))
                    continue
                for kind, (when, at) in h5.tracks(anim, o).items():
                    n = {'rot': 4, 'pos': 3, 'scale': 3}[kind]
                    for k, moment in ((0, 'begins'), (len(when) - 1, 'ends')):
                        q = struct.unpack_from('<%df' % n, anim['raw'], at + k * 4 * n)
                        if kind == 'rot':
                            off = math.degrees(2 * math.acos(min(1.0, abs(sum(a * b for a, b in zip(q, f['rot']))))))
                            if off > 2.0:
                                self.error('%s %s with "%s" turned by %.0f degrees against the model' % (name, moment, f['name'], off))
                        elif kind == 'pos' and math.dist(q, f['pos']) > 0.01:
                            self.warn('%s %s with "%s" %.0f mm from its place in the model' % (name, moment, f['name'], math.dist(q, f['pos']) * 1000))

    @staticmethod
    def crosses(t, near, w, h_):
        """Whether a triangle, seen from a camera, goes through the plane at `near` inside the rectangle."""
        if max(p[2] for p in t) < near or min(p[2] for p in t) > near:
            return False
        ends = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if (a[2] - near) * (b[2] - near) < 0:
                u = (near - a[2]) / (b[2] - a[2])
                ends.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        if len(ends) < 2:
            return False
        low, high = 0.0, 1.0                             # (what is left of the line between the ends)
        for n, half in ((0, w), (1, h_)):
            o, d = ends[0][n], ends[1][n] - ends[0][n]
            if abs(d) < 1e-9:
                if abs(o) > half:
                    return False
                continue
            u, v = sorted(((-half - o) / d, (half - o) / d))
            low, high = max(low, u), min(high, v)
        return low <= high

    def vehicle(self):
        body = self.find('BODY', VIS + DUMMY)
        if not body:
            self.error('no "BODY": the game does not take it as a vehicle')
        names = {}
        for i, f in enumerate(self.frames, 1):
            if f['type'] == h.FRAME_VISUAL:
                names.setdefault(f['name'].lower(), []).append(i)
        for name, twice in names.items():
            if len(twice) > 1:
                self.warn('%d meshes are named "%s": the wreck and an animation find one of them only' % (len(twice), name))
        self.centre(body)
        self.see_through(self.model)
        self.near_cuts()
        self.wheels()
        self.tracks()
        self.axles()
        self.seats()
        self.volumes()
        self.parts()
        self.lamps()
        self.shots()
        for start, loss in (('EXHAUST', 'exhaust smoke'), ('SMOKE_MOTOR', 'smoke of a damaged engine')):
            found = [i for i in self.named(start, VIS + DUMMY if start == 'EXHAUST' else DUMMY)]
            if not found:
                self.info('no "%s": no %s' % (start, loss))
            for i in found:
                if self.frames[i - 1]['parent'] != body:
                    self.warn('"%s" is not right below BODY: its place is wrong' % self.frames[i - 1]['name'])

    def centre(self, body):
        i = self.find('CENTRE', DUMMY)
        if not i:
            self.error('no dummy "CENTRE": the game does not take it as a vehicle')
            return
        if self.frames[i - 1]['parent'] != body:
            self.warn('"CENTRE" is not right below BODY: its box is in the wrong place')
        low, high = self.box_of(i)
        self.info('CENTRE box %s m, from y %.2f to %.2f' % (' x '.join('%.2f' % (b - a) for a, b in zip(low, high)), low[1], high[1]))

    def box_of(self, i):
        axes, pos = self.world[i - 1]
        b = struct.unpack('<8f', self.frames[i - 1]['bbox'])
        corners = [[a + c for a, c in zip(w.turned(v, axes), pos)] for v in (b[:3], b[4:7])]
        return [min(c) for c in zip(*corners)], [max(c) for c in zip(*corners)]

    def wheel_list(self):
        """{(side, axle): (frame number, radius)}, as the game reads the names. The radius is that of the mesh alone: the game leaves out the frame's own scale."""
        out = {}
        for i in self.named('WH', VIS + DUMMY):
            name = self.frames[i - 1]['name']
            m = re.match(r'\d+', name[3:])
            box = self.extent([i] + self.below(i))
            out.setdefault((name[2:3].upper(), int(m.group()) if m else 0), []).append((i, (box[1][1] - box[0][1]) / 2 / self.frames[i - 1]['scale'][1] if box else 0.0))
        return out

    def wheels(self):
        wheels = self.wheel_list()
        count = sum(map(len, wheels.values()))
        if count < 4 or count % 2:
            self.error('%d wheels ("WHL00", "WHR00" ...): the game needs an even number, 4 or more' % count)
        for (side, axle), found in sorted(wheels.items()):
            i, radius = found[0]
            f = self.frames[i - 1]
            if len(found) > 1:
                self.error('%d wheels on side %s of axle %d' % (len(found), side, axle))
            if side not in 'LR' or not side:
                self.error('"%s": the side is neither L nor R; every frame whose name begins with WH is a wheel' % f['name'])
            if not re.match('DWH[LR]', self.parent(i)):
                self.error('"%s" is not below a "DWHL" or "DWHR" dummy (in capitals): the game does not take it as a vehicle' % f['name'])
                continue
            holder = self.frames[f['parent'] - 1]
            if self.parent(i)[3] != side:
                self.warn('"%s" is below "%s"' % (f['name'], holder['name']))
            if holder['parent']:
                self.warn('"%s" is not at the top of the model: the suspension is wrong' % holder['name'])
            if not number(holder['params'], '['):
                self.info('"%s" has no "[width in cm]": the width of the mesh counts' % holder['name'])
            if radius < 0.05 and f['type'] == h.FRAME_DUMMY:
                self.info('"%s" is a wheel without a mesh (the motorbike has one beside its front wheel)' % f['name'])
            elif radius < 0.05:
                self.error('"%s" has no mesh with a height: its radius is %.2f m' % (f['name'], radius))
        axles = count // 2
        for axle in range(axles):
            both = [wheels.get((side, axle)) for side in 'LR']
            if not all(both):
                self.error('axle %d has not both wheels: the axles are numbered from 00 without a gap' % axle)
            elif min(both[0][0][1], both[1][0][1]) > 0.05 and abs(both[0][0][1] - both[1][0][1]) > 0.01:
                self.warn('axle %d: the radius is %.3f m on the left and %.3f m on the right' % (axle, both[0][0][1], both[1][0][1]))
        if axles > MAX_AXLES:
            self.error('%d axles: a mission holds the values of %d' % (axles, MAX_AXLES))
        if wheels:
            self.info('%d wheels, radius %s m, their lowest point at y %.2f' % (
                count, ', '.join(sorted({'%.3f' % r for v in wheels.values() for _, r in v})),
                min(self.world[i - 1][1][1] - r for v in wheels.values() for i, r in v)))

    def tracks(self):
        wheels = self.wheel_list()
        belts = {}
        for side in 'LR':
            strips = self.named('STRIP' + side, VIS)
            for i in strips:
                f = self.frames[i - 1]
                if not f.get('lods'):
                    self.error('"%s" is not a mesh of its own' % f['name'])
                    continue
                if f['parent']:
                    self.warn('"%s" is not at the top of the model: it does not follow the wheels' % f['name'])
                if len(f['lods']) > 1:
                    self.warn('"%s" has %d levels: only the nearest moves with the wheels' % (f['name'], len(f['lods'])))
                points = list(self.points(f, self.world[i - 1]))
                belts.setdefault(side, []).extend(points)
                still = ['%02d' % axle for (s, axle), v in sorted(wheels.items()) if s == side
                         for at in [self.world[self.frames[v[0][0] - 1]['parent'] - 1][1]]
                         if not any(abs(p[2] - at[2]) < STRIP_REACH and p[1] < at[1] for p in points)]
                if still:
                    self.info('"%s" has no vertex below wheel %s (within 5 cm along the vehicle): it does not rise and sink with it' % (
                        f['name'], ', '.join(still)))
        # The game puts the belt's highest vertex near a wheel's middle below the holder by the radius that it reads, without the frame's scale. So a road wheel (not the sprocket or the idler) has to be
        # drawn with its lowest point there, and the belt has to be laid as deep as the wheel hangs; otherwise it has a kink beside the wheel.
        ran = []
        for (side, axle), v in sorted(wheels.items()):
            i, radius = v[0]
            box = self.extent([i] + self.below(i))
            holder = self.frames[i - 1]['parent']
            at = self.world[holder - 1][1] if holder else None
            under = [p[1] for p in belts.get(side, ()) if abs(p[2] - at[2]) < STRIP_REACH and p[1] < at[1]] if box and holder else []
            if under:
                ran.append((side, axle, i, box[0][1], at[1] - radius, max(under)))
        ran = [r for r in ran if r[3] < min(q[3] for q in ran) + 0.05]
        if ran:
            self.info('the tracks are laid for wheels that hang on their springs by (mm): ' + ', '.join('%s%02d %.0f' % (r[0], r[1], (r[4] - r[5]) * 1000) for r in ran))
        for side, axle, i, drawn, told, _ in ran:
            if abs(drawn - told) > 0.015:
                self.warn('wheel %s%02d is drawn %.0f mm %s than where the game puts the track below it: a kink beside it, unless the track has horns that high there (the scale of its frame is %.3f, '
                          'which the game does not count)' % (side, axle, abs(drawn - told) * 1000, 'lower' if drawn < told else 'higher', self.frames[i - 1]['scale'][1]))
        if bool(self.named('STRIPL', VIS)) != bool(self.named('STRIPR', VIS)):
            self.warn('a track on one side only')

    def axles(self):
        count = sum(map(len, self.wheel_list().values())) // 2
        for i in self.named('AXIS', VIS):
            f = self.frames[i - 1]
            m = re.match(r'AXIS([0LR])(\d+)', f['name'], re.I)
            if not m or int(m.group(2)) >= count:
                self.warn('"%s" belongs to no axle: AXIS0<axle> between two wheels, AXISL<axle> and AXISR<axle> for one' % f['name'])
                continue
            if f['parent']:
                self.warn('"%s" is not at the top of the model: it does not follow the wheels' % f['name'])
            z = [v[2] for v in struct.iter_unpack('<3f20x', f['lods'][0]['vertices'])] if f.get('lods') else [0.0]
            if abs(min(z)) > 0.05 or abs(max(z) - 1) > 0.05:
                self.warn('"%s" runs from %.2f to %.2f along its z: the game stretches it, so it has to be 0 to 1 m' % (f['name'], min(z), max(z)))

    def seats(self):
        seats = sorted(self.named('SEAT', DUMMY), key=lambda i: int((re.match(r'\d+', self.frames[i - 1]['name'][4:]) or [0])[0]))
        if not seats:
            self.error('no "SEAT" dummy: the game does not take it as a vehicle')
            return
        if [self.frames[i - 1]['name'][4:] for i in seats] != ['%02d' % n for n in range(len(seats))]:
            self.error('the seats are %s, not SEAT00 and on without a gap' % ', '.join(self.frames[i - 1]['name'] for i in seats))
        guns = {f['name'][6:8] for f in self.frames if f['type'] == h.FRAME_VISUAL and re.match(r'BARREL\d\d_00', f['name'], re.I)}
        told = []
        for n, i in enumerate(seats):
            f = self.frames[i - 1]
            m = re.match(r'SEAT(\d*)', f['params'])
            flags = {int(c) for c in m.group(1)} if m else set()
            nn = '%02d' % n
            told.append('%s %s' % (nn, ' and '.join(SEAT_FLAGS[c] for c in sorted(flags)) or 'nothing'))
            if not m:
                self.error('"%s" has no "SEAT<digits>" at the start of its properties' % f['name'])
            if not re.search(r'name\d+', f['params']):
                self.warn('"%s" has no "name<text>": the menu for getting in has no text for it' % f['name'])
            if (n == 0) != (0 in flags):
                self.error('"%s" %s: the game drives from SEAT00 only' % (f['name'], 'drives' if n else 'does not drive (no digit 0)'))
            if 8 in flags and nn not in guns:
                self.error('"%s" has a gun (digit 8), but there is no "BARREL%s_00"' % (f['name'], nn))
            if nn in guns and 8 not in flags:
                self.error('"BARREL%s_00": "%s" has not the digit 8, so the gun does not work' % (nn, f['name']))
            if n == 0 or flags & {4, 8}:                # (the others look out of the soldier's own eyes)
                for camera in ('CAMERAFPV', 'CAMERA3RD'):
                    if camera == 'CAMERA3RD' and 'NO3RD' in f['params']:
                        continue
                    if not self.find(camera + '*', DUMMY, i) and not self.find(camera + '*', DUMMY, f['parent']):
                        self.warn('"%s" has no dummy "%s" below it' % (f['name'], camera))
            if n == 0 and 4 not in flags and len({self.parent(k) for k in (self.find('LWC', DUMMY + VIS), self.find('RWC', DUMMY + VIS)) if k}) != 1:
                self.info('no "LWC" and "RWC" on one part (the steering wheel): the driver\'s hands hold nothing')
        self.info('seats: %s' % ', '.join(told))
        if guns:
            self.seat_guns()

    def seat_guns(self):
        """The weapons' own check, without what it says about a gun that stands alone."""
        self.box = lambda: None
        super().seat()

    def cut_open(self, camera):
        """Only for a gunner who is seen: the others look out of a closed hull, whose back faces are not drawn."""
        i = self.find(camera, DUMMY)
        while i and not self.frames[i - 1]['name'].upper().startswith('SEAT'):
            i = self.frames[i - 1]['parent']
        digits = re.match(r'SEAT(\d*)', self.frames[i - 1]['params']) if i else None
        if digits and '8' in digits.group(1) and '4' not in digits.group(1):
            super().cut_open(camera)

    def volumes(self):
        for name, what in (('SPECCOLL', 'what soldiers, shots and other vehicles meet'), ('BODYCOL', 'what it hits the world with')):
            found = self.named(name, DUMMY)
            if not found:
                self.warn('no "%s" dummy: %s' % (name, 'the whole CENTRE box is %s' % what if name == 'SPECCOLL' else 'it drives through walls'))
            for i in found:
                f = self.frames[i - 1]
                if not f['name'].startswith(name):
                    self.warn('"%s" has to be in capitals' % f['name'])
                turn = max(max(map(abs, row)) / (sum(c * c for c in row) ** 0.5 or 1.0) for row in self.world[i - 1][0])
                skew = min(max(map(abs, row)) / (sum(c * c for c in row) ** 0.5 or 1.0) for row in self.world[i - 1][0])
                if min(turn, skew) < 0.99:
                    self.warn('"%s" is turned: its box stays along the axes of the vehicle, or of the part it is on' % f['name'])
                if name == 'BODYCOL' and not any(g['parent'] == i and g['type'] == h.FRAME_DUMMY for g in self.frames):
                    self.warn('"%s" has no dummies right below it: these are the points that touch' % f['name'])

    def parts(self):
        count = {}
        for f in self.frames:
            m = re.search(r'\[(\+?)DEFORM\s*([^\]]*)', f['params'], re.I)
            if not m or f['type'] != h.FRAME_VISUAL:
                continue
            kind = m.group(2).split()[0] if m.group(2).split() else ''
            if kind not in DEFORM or not re.search(r'\[\+?DEFORM [A-Z][^\]]*\]', f['params']):
                self.warn('"%s": the game knows no "%s"' % (f['name'], f['params'].strip()))
            else:
                count[kind] = count.get(kind, 0) + 1
        if count:
            self.info('parts that dent or come off: %s' % ', '.join('%d %s' % (n, k) for k, n in sorted(count.items())))
        else:
            self.warn('no part has a "[DEFORM ...]": nothing dents, breaks or comes off')

    def lamps(self):
        for i in self.named('PROJECTOR', DUMMY):
            f = self.frames[i - 1]
            below = [k for k in self.below(i) if self.frames[k - 1]['name'].upper().startswith('LIGHT')]
            if len(below) != 2:
                self.warn('"%s" has %d lamps below it, not 2: they shine on nothing' % (f['name'], len(below)))
            if not re.search(r'\[[^,\]]+,[^,\]]+,[^,\]]+\]', f['params']):
                self.warn('"%s" does not name its three textures: [both,left,right]' % f['name'])
        for i in self.named('LIGHT', VIS + DUMMY):
            f = self.frames[i - 1]
            if f['name'][5:7].upper() in ('RE', 'IN', 'BI', 'LI', 'BR', 'BA') and not self.find('BILLBOARD*', VIS, i):
                self.info('"%s" has no "BILLBOARD" below it: nothing is seen to glow' % f['name'])

    # ---- the companion files ---------------------------------------------------------------

    def companion(self, start, ending='.4ds'):
        name = (start + os.path.splitext(os.path.basename(self.path))[0] + ending).lower()
        for folder in self.files:
            for n in os.listdir(folder):
                if n.lower() == name:
                    return os.path.join(folder, n)
        return None

    def companions(self):
        path = self.companion('DM')
        if path:
            self.zones(path)
        else:
            self.error('no "DM%s": nothing can hurt it, and the original game crashes when the mission starts' % os.path.basename(self.path))
        path = self.companion('C')
        if path:
            self.wreck(path)
        else:
            self.error('no "C%s": the original game crashes when it blows up' % os.path.basename(self.path))
        path = self.companion('S', '.6ds')
        if path:
            self.shadow(path)
        else:
            self.info('no "s%s.6ds": no shadow%s' % (os.path.splitext(os.path.basename(self.path))[0], " (the game does not read the .4ds)" if self.companion('S') else ''))

    def shadow(self, path):
        """The shadow file: its parts follow the frames of the same names."""
        with open(path, 'rb') as fp:
            d = fp.read()
        if d[:6] != b'6DS\0\x0c\0':
            return self.error('%s is no shadow file' % os.path.basename(path))
        vertices, indices, parts = struct.unpack_from('<3H', d, 14)
        at, names = 20 + 16 * vertices + 2 * indices, []
        for _ in range(parts):
            n = d[at + 8]
            names.append(d[at + 9:at + 9 + n].decode('latin1'))
            at += 9 + n
        if at != len(d):
            self.error('%s has %d bytes, not %d' % (os.path.basename(path), len(d), at))
        lost = sorted(set(names) - {f['name'] for f in self.frames})
        if lost:
            self.warn('the shadow has parts without a frame here, which cast nothing: %s' % ', '.join(lost))
        self.info('shadow: %d parts, %d vertices' % (parts, vertices))

    @staticmethod
    def refused(model):
        """Why the engine would not load a model: it takes none of a file with one such fault, and says so nowhere."""
        out, have = [], len(model['materials'])
        for i, f in enumerate(model['frames']):
            if f['parent'] > i:
                out.append('"%s" comes before its parent' % f['name'])
            for lod in f.get('lods') or []:
                count = len(lod['vertices']) // 32
                for g in lod['groups']:
                    if g['material'] > have:
                        out.append('"%s" uses material %d of %d' % (f['name'], g['material'], have))
                    if max(memoryview(g['faces']).cast('H'), default=-1) >= count:
                        out.append('"%s": a face uses a vertex that it does not have' % f['name'])
        return out

    def loads(self, path, without):
        """A companion that the engine refuses is as good as missing."""
        for text in self.refused(h.load(path)):
            self.error('%s: %s. The game does not load this file: %s' % (os.path.basename(path), text, without))

    def zones(self, path):
        self.loads(path, 'nothing can destroy the vehicle')
        name, frames = os.path.basename(path), h.load(path)['frames']
        world = self.matrices(frames)
        zones = [i for i, f in enumerate(frames) if 'D_ZONE' in f['name'] and not ('HOR' in f['name'] or 'VERT' in f['name'])]
        if not zones:
            self.error('%s has no "D_ZONE": nothing can destroy it' % name)
        for i in zones:
            f = frames[i]
            if number(f['params'], 'HP') is None:
                self.warn('%s: "%s" has no "HP": any hit that goes through its material destroys the vehicle' % (name, f['name']))
            if number(f['params'], 'matid') is None:
                self.warn('%s: "%s" has no "matid": it stops nothing' % (name, f['name']))
        for f in frames:
            if 'EXPL_D' in f['name'] and number(f['params'], 'EXPL') is None:
                self.info('%s: "%s" has no "EXPL<seconds>"' % (name, f['name']))
            if ('HOR' in f['name'] or 'VERT' in f['name']) and not self.find(f['name'], VIS + DUMMY):
                self.warn('%s: "%s" is not in the vehicle, so it does not turn with it' % (name, f['name']))
        effects = next((f for f in frames if f['type'] == h.FRAME_DUMMY and f['name'].lower().startswith('particle')), None)
        if not effects:
            self.info('%s has no "PARTICLE": fire and smoke of the wreck are the usual ones, without a bang' % name)
        elif (number(effects['params'], 'SID') or 0) < 1:
            self.info('%s: "%s" names no sound (SID): the wreck makes no bang' % (name, effects['name']))
        boxes = {f['name'].upper() for f in frames if f['type'] == h.FRAME_VISUAL}
        for i in self.named('SEAT', DUMMY):
            f = self.frames[i - 1]
            digits = re.match(r'SEAT(\d*)', f['params'])
            if digits and '4' not in digits.group(1) and f['name'].upper() not in boxes:
                self.warn('%s has no mesh "%s": whoever sits there cannot be hit' % (name, f['name'].upper()))
        # The zones have to lie on the vehicle.
        p = [q for i in zones if frames[i].get('lods') for q in self.points(frames[i], world[i])]
        body = self.extent(range(1, len(self.frames) + 1))
        if p and body:
            low, high = [min(c) for c in zip(*p)], [max(c) for c in zip(*p)]
            off = max(max(a - b for a, b in zip(body[0], low)), max(a - b for a, b in zip(high, body[1])))
            if off > 0.3:
                self.warn('%s: the zones reach %.2f m out of the vehicle' % (name, off))
        self.info('%s: %d zones with %s HP' % (name, len(zones), ', '.join(map(str, sorted({number(frames[i]['params'], 'HP') or 0 for i in zones})))))

    def wreck(self, path):
        self.loads(path, 'the wreck keeps the unburnt look')
        name, model = os.path.basename(path), h.load(path)
        frames = model['frames']
        self.see_through(model, name + ': ')
        burnt = {f['name'].lower(): f for f in frames if f['type'] == h.FRAME_VISUAL and f.get('lods')}
        own = {f['name'].lower(): f for f in self.frames if f['type'] == h.FRAME_VISUAL and f.get('lods')}
        lost = [f['name'] for n, f in burnt.items() if n not in own]
        if lost:
            self.warn('%s: %s %s not in the vehicle and never shown' % (name, ', '.join(lost), 'is' if len(lost) == 1 else 'are'))
        whole = [f['name'] for n, f in own.items() if n not in burnt]
        if whole:
            self.info('%s: %d parts keep their unburnt look: %s' % (name, len(whole), ', '.join(whole[:12]) + (' ...' if len(whole) > 12 else '')))
        guns = [f['name'] for n, f in own.items() if n not in burnt and re.match(r'barrel\d\d_\d\d', n)]
        if guns:
            self.warn('%s has no mesh "%s": the gun looks new on the wreck' % (name, '", "'.join(guns)))
        # A pane that cracks gets another texture in its first material: on the wreck, all that shares the material turns into cracked glass with it.
        glass = {f['name'].lower() for f in self.frames if 'DEFORM GLASS' in f['params'].upper()}
        users = {}
        for n, f in burnt.items():
            for g in (g for l in f['lods'] for g in l['groups']):
                users.setdefault(g['material'], set()).add(n)
        for n in sorted(glass & set(burnt)):
            groups = burnt[n]['lods'][0]['groups']
            others = users[groups[0]['material']] - glass if groups else ()
            if others:
                self.error('%s: the pane "%s" shares its material with %d other parts, which turn into cracked glass when it cracks' % (
                    name, burnt[n]['name'], len(others)))
        # The game notes the numbers of the track's vertices that follow the wheels once, in the living mesh, and moves the same numbers in the wreck's.
        for side in 'LR':
            for i in self.named('STRIP' + side, VIS):
                n = self.frames[i - 1]['name'].lower()
                if n not in burnt or not self.frames[i - 1].get('lods'):
                    continue
                points = list(self.points(self.frames[i - 1], self.world[i - 1]))
                holders = [self.world[self.frames[v[0][0] - 1]['parent'] - 1][1] for (s, _), v in self.wheel_list().items() if s == side]
                follow = [k for k, p in enumerate(points) if any(abs(p[2] - at[2]) < STRIP_REACH and p[1] < at[1] for at in holders)]
                there = len(burnt[n]['lods'][0]['vertices']) // 32
                out = [k for k in follow if k >= there]
                if out:
                    self.error('%s: "%s" has %d vertices, but the game moves number %d of it with the wheels: it writes outside the mesh' % (name, burnt[n]['name'], there, max(out)))
                    continue
                now = list(self.points(burnt[n], self.world[i - 1]))
                off = max((math.dist(points[k], now[k]) for k in follow), default=0)
                if off > 0.05:
                    self.warn('%s: "%s" has other vertices under the numbers that follow the wheels (%.2f m off): the track is torn' % (name, burnt[n]['name'], off))
        # The game takes only the wreck's mesh, and puts it on the vehicle's own frame.
        places, moved = self.matrices(frames), []
        for i, f in enumerate(frames):
            n = f['name'].lower()
            if n not in own or burnt.get(n) is not f:
                continue
            if max(max(c) - min(c) for c in zip(*self.points(f, places[i]))) < 0.001:
                continue                                 # (a part that has burnt away)
            there = self.world[next(k for k, g in enumerate(self.frames) if g is own[n])]
            middles = [[(min(c) + max(c)) / 2 for c in zip(*self.points(f, place))] for place in (places[i], there)]
            if math.dist(*middles) > 0.25:
                moved.append('%s %.2f m' % (f['name'], math.dist(*middles)))
        if moved:
            self.warn('%s: the game puts these meshes on the vehicle\'s own frames, away from where this file has them: %s' % (name, ', '.join(moved)))

    # ---- against another vehicle -----------------------------------------------------------

    def like(self, path):
        old = VehicleChecker(path)
        name = os.path.basename(path)
        mine = {(f['type'], f['name'].lower()): i for i, f in enumerate(self.frames, 1)}
        same = 0
        for i, f in enumerate(old.frames, 1):
            k = mine.get((f['type'], f['name'].lower()))
            if not k:
                self.warn('"%s" of %s is missing' % (f['name'], name))
                continue
            g = self.frames[k - 1]
            if g['params'] != f['params']:
                self.warn('"%s": the properties are %r, not %r' % (f['name'], g['params'], f['params']))
            if old.parent(i).lower() != self.parent(k).lower():
                self.warn('"%s" is below "%s", not "%s"' % (f['name'], self.parent(k), old.parent(i)))
            if f['type'] != h.FRAME_DUMMY:
                continue
            a, b = old.world[i - 1], self.world[k - 1]
            off, turn = math.dist(a[1], b[1]), max(math.dist(x, y) for x, y in zip(a[0], b[0]))
            c, d = (struct.unpack('<3f4x3f4x', x['bbox']) for x in (f, g))         # (the fourth numbers mean nothing)
            box = max(abs(x - y) for x, y in zip(c, d)) > 0.001
            if off > 0.001 or turn > 0.01 or box:
                self.warn('"%s": %s' % (f['name'], ', '.join(t for t in (off > 0.001 and 'moved by %.0f mm' % (off * 1000), turn > 0.01 and
                                                                        'turned or scaled', box and 'another box') if t)))
            else:
                same += 1
        path = self.companion('C')
        if path:
            burnt = {f['name'].lower() for f in h.load(path)['frames'] if f.get('lods')}
            before = {f['name'].lower() for f in old.frames}
            new = [f['name'] for f in self.frames if f.get('lods') and f['name'].lower() not in before | burnt and not f['name'].upper().startswith('VIEW')]
            if new:
                self.warn('%s has no mesh for new parts, which look new on the wreck: %s' % (os.path.basename(path), ', '.join(new)))
        a, b = old.wheel_list(), self.wheel_list()
        for key in sorted(set(a) & set(b)):
            if abs(a[key][0][1] - b[key][0][1]) > 0.002:
                self.warn('wheel %s%02d: the radius is %.3f m, not %.3f: it stands higher or lower and drives faster or slower' % (
                    key + (b[key][0][1], a[key][0][1])))
        self.info('like %s: %d dummies are where they were' % (name, same))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('models', nargs='+')
    ap.add_argument('--like', metavar='OLD.4ds')
    ap.add_argument('--files', nargs='+', default=[], metavar='DIR')
    ap.add_argument('--maps', nargs='+', default=[], metavar='DIR')
    ap.add_argument('--max-verts', type=int, default=VERTEX_CAP)
    ap.add_argument('-q', '--quiet', action='store_true', help='only errors and warnings')
    a = ap.parse_args()
    failed = False
    for path in a.models:
        c = VehicleChecker(path, a.files)
        c.common(a.max_verts, a.maps)
        c.vehicle()
        c.companions()
        if a.like:
            c.like(a.like)
        errors = sum(level == 'ERROR' for level, _ in c.found)
        failed |= errors > 0
        print('%s: %s' % (os.path.basename(path), '%d error(s)' % errors if errors else 'ok'))
        for level, text in c.found:
            if level != 'info' or not a.quiet:
                print('  %-5s %s' % (level, text))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
