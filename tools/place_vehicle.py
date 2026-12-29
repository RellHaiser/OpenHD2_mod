"""Lists the vehicles of a mission, and gives one of them another model, place or driving values (docs/Vehicle_Pipeline.md).

    python tools/place_vehicle.py actors.bin
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME [--model la_NEW] [--at X Y Z] [--turn DEGREES]
                                  [--like OTHER/actors.bin:NAME] [--axles N] [--set VALUE=NUMBER ...] [--copy NEW_NAME]
    python tools/place_vehicle.py actors.bin --car NAME                                          (its driving values)

--car    the vehicle's own name in the mission, as the list shows it
--model  the new model's name, without .4ds
--at     its place in metres; --turn: 0 looks along +z, 90 along +x
--like   the driving values (mass, engine, gears, suspension, tyres, sounds) of a vehicle in this or another mission
--axles  after --like: makes the values of a tank for one with N axles. The first and the last keep theirs, those between are shared out among the road wheels
--set    single driving values, after both; those whose meaning is known:
         mass (kg), power, top_rpm, limit_rpm, idle_rpm, forward_gears, gear0 (reverse) to gear15 (engine turns for one of the wheel),
         centre_x/y/z (centre of mass in the CENTRE box, 0 to 1 across, up, along), tank (litres), inertia_yaw/roll/pitch,
         steering (the largest angle, degrees), brake (its force; so much that the wheels lock: 50000), grip_ease,
         and for each axle from the front, 0 to 11: spring0 (kN per metre), travel0 (metres), bump0, rebound0 (damping),
         driven0, steered0, handbrake0 (1 or 0), slide0 (degrees)
--copy   leaves the old vehicle as it is and adds a second one under this name (a multiplayer mission's records are not extended)
actors.bin is in the mission's folder in the archives: unpack it first. The mission's scripts and items.dat know a vehicle by its name.
"""
import argparse
import math
import os
import struct

OBJECTS, OBJECT, ACTORS, ACTOR = 0x4000, 0x4010, 0xAE20, 0xAE21
NAME, PLACE, PLACE_TOO, TURN, MODEL = 0x10, 0x20, 0x2C, 0x22, 0x2012          # in an object
TYPE, FRAME, VALUES = 0xAE22, 0xAE23, 0xAE24                                  # in an actor
CAR = 4


def chunks(data):
    at = 0
    while at < len(data):
        number, size = struct.unpack_from('<HI', data, at)
        if size < 6 or at + size > len(data):
            raise ValueError('not a mission file: a chunk of %d bytes at %d' % (size, at))
        yield number, data[at + 6:at + size]
        at += size


def chunk(number, data):
    return struct.pack('<HI', number, len(data) + 6) + data


def text(data):
    return data.split(b'\0')[0].decode('latin1')


def read(path):
    with open(path, 'rb') as f:
        (root, data), = chunks(f.read())
    return root, list(chunks(data))


def is_car(fields):
    return struct.unpack_from('<i', fields.get(TYPE, b'\0' * 4))[0] == CAR


def cars(parts):
    """{name: (object's fields, actor's fields)}"""
    objects = {text(o[NAME]): o for number, d in parts if number == OBJECTS for _, c in chunks(d) for o in [dict(chunks(c))] if NAME in o}
    out = {}
    for number, d in parts:
        for _, c in chunks(d) if number == ACTORS else ():
            actor = dict(chunks(c))
            if FRAME in actor and is_car(actor) and text(actor[FRAME]) in objects:
                out[text(actor[FRAME])] = objects[text(actor[FRAME])], actor
    return out


def unpacked(values):
    """The driving values: {version, size, "COMP", unpacked size, end, escape byte, runs}."""
    data = values[8:]
    if data[:4] != b'COMP':
        return data
    size, end = struct.unpack_from('<II', data, 4)
    out, at = bytearray(), 13
    while at < end:
        if data[at] == data[12]:
            out += data[at + 1:at + 2] * data[at + 2]
            at += 3
        else:
            out.append(data[at])
            at += 1
    return bytes(out[:size]).ljust(size, b'\0')


AXLES, AXLE = 87 * 4, 112                                                     # the axles' values in the block, and the size of one's
ORDER = {'steering': 74, 'mass': 0, 'power': 1, 'top_rpm': 3, 'limit_rpm': 4, 'idle_rpm': 5, 'forward_gears': 19, 'centre_x': 81, 'centre_y': 82, 'centre_z': 83,
         'tank': 85, 'inertia_yaw': 423, 'inertia_roll': 424, 'inertia_pitch': 425}
ORDER.update({'gear%d' % i: 20 + 3 * i for i in range(16)})
PLACES = {'brake': 0x6A8, 'grip_ease': 0x6CD}                                   # after the axles; single bytes lie between them
OF_AXLE = {'spring': (0, '<f'), 'travel': (4, '<f'), 'bump': (8, '<f'), 'rebound': (12, '<f'), 'driven': (88, '<B'), 'steered': (89, '<B'), 'handbrake': (90, '<B'), 'slide': (99, '<f')}


def where(name):
    """(place in the block, format) of a driving value; the order is that of the game's ReadVehicleParams."""
    if name in ORDER:
        return ORDER[name] * 4, '<f'
    if name in PLACES:
        return PLACES[name], '<f'
    key = name.rstrip('0123456789')
    if key in OF_AXLE and name[len(key):] and int(name[len(key):]) < 12:
        at, form = OF_AXLE[key]
        return AXLES + int(name[len(key):]) * AXLE + at, form
    raise ValueError('no driving value "%s"' % name)


def packed(values, block):
    """`values` with the driving values `block`, packed as the game does: runs of 4 to 255 equal bytes, and every escape byte, as {escape, byte, count}."""
    count = [0] * 256
    for x in block:
        count[x] += 1
    escape = count.index(min(count))
    out, at = bytearray(), 0
    while at < len(block):
        n = 1
        while n < 255 and block[at + n:at + n + 1] == block[at:at + 1]:
            n += 1
        if n >= 4 or block[at] == escape:
            out += bytes((escape, block[at], n))
        else:
            out += block[at:at + n]
        at += n
    data = b'COMP' + struct.pack('<IIB', len(block), len(out) + 13, escape) + out
    return values[:4] + struct.pack('<I', len(data)) + data


def with_axles(block, many):
    """The driving values of a tracked vehicle for one with `many` axles. The game reads as many as the model has, so with too few the idler gets none.
    Its first and last axle (sprocket and idler) hardly give; what follows them in the block is left over from other vehicles."""
    one = [block[AXLES + i * AXLE:AXLES + (i + 1) * AXLE] for i in range(12)]
    travel = [struct.unpack_from('<f', a, 4)[0] for a in one]
    old = next((i + 1 for i in range(3, 12) if 0 < travel[i] < travel[1] / 2), 0)
    if not old or travel[0] > travel[1] / 2:
        raise ValueError('these are not the values of a tank with a sprocket and an idler')
    road = [one[1 + round(i * (old - 3) / (many - 3))] for i in range(many - 2)]
    new = [one[0], *road, one[old - 1], *one[many:]]
    return block[:AXLES] + b''.join(new) + block[AXLES + 12 * AXLE:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mission')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--car')
    ap.add_argument('--model')
    ap.add_argument('--at', nargs=3, type=float)
    ap.add_argument('--turn', type=float)
    ap.add_argument('--like')
    ap.add_argument('--axles', type=int, choices=range(4, 13))
    ap.add_argument('--set', nargs='+', default=[], metavar='VALUE=NUMBER')
    ap.add_argument('--copy')
    a = ap.parse_args()
    root, parts = read(a.mission)
    found = cars(parts)
    if a.car and not a.out and VALUES in found.get(a.car, ({}, {}))[1]:
        block = unpacked(found[a.car][1][VALUES])
        axles = [i for i in range(12) if i < 2 or struct.unpack_from('<f', block, where('spring%d' % i)[0])[0]]
        for name in list(ORDER) + list(PLACES) + ['%s%d' % (k, i) for i in axles for k in OF_AXLE]:
            print('%-16s %g' % (name, struct.unpack_from(where(name)[1], block, where(name)[0])[0]))
        return
    if not a.out:
        for name, (o, actor) in sorted(found.items()):
            v = unpacked(actor[VALUES]) if VALUES in actor else b''
            print('%-20s %-20s at %s%s' % (name, text(o.get(MODEL, b'?')), ' '.join('%.2f' % x for x in struct.unpack('<3f', o[PLACE][:12])),
                                           '   %.0f kg' % struct.unpack_from('<f', v) if len(v) >= 4 else '   no driving values'))
        return
    if a.car not in found:
        ap.error('no vehicle "%s"; there are: %s' % (a.car, ', '.join(sorted(found))))
    names = {text(o[NAME]) for number, d in parts if number == OBJECTS for _, c in chunks(d) for o in [dict(chunks(c))] if NAME in o}
    if a.copy in names:
        ap.error('"%s" is in the mission already' % a.copy)
    new_object, new_actor = {}, {}
    if a.copy:
        new_object[NAME] = new_actor[FRAME] = a.copy.encode('latin1') + b'\0'
    if a.model:
        new_object[MODEL] = os.path.splitext(a.model)[0].encode('latin1') + b'\0' if a.model.lower().endswith('.4ds') else a.model.encode('latin1') + b'\0'
    if a.at:
        new_object[PLACE] = new_object[PLACE_TOO] = struct.pack('<3f', *a.at)
    if a.turn is not None:                               # (w first, and the inverse of the usual turn, as in the .4ds)
        half = math.radians(a.turn) / 2
        new_object[TURN] = struct.pack('<4f', math.cos(half), 0.0, -math.sin(half), 0.0)
    if a.like:
        path, _, name = a.like.rpartition(':')
        others = cars(read(path or a.mission)[1])
        if name not in others:
            ap.error('no vehicle "%s" there; there are: %s' % (name, ', '.join(sorted(others))))
        new_actor[VALUES] = others[name][1][VALUES]
    if a.set or a.axles:
        values = new_actor.get(VALUES) or found[a.car][1][VALUES]
        block = bytearray(with_axles(unpacked(values), a.axles) if a.axles else unpacked(values))
        for name, number in (s.split('=') for s in a.set):
            at, form = where(name)
            struct.pack_into(form, block, at, (float if form == '<f' else int)(number))
        new_actor[VALUES] = packed(values, bytes(block))
    out = []
    for number, d in parts:
        key, new = (NAME, new_object) if number == OBJECTS else (FRAME, new_actor)
        if number in (OBJECTS, ACTORS):
            items = []
            for n, c in chunks(d):
                fields = list(chunks(c))
                mine = text(dict(fields).get(key, b'')) == a.car and (number == OBJECTS or is_car(dict(fields)))
                if not mine or a.copy:
                    items.append(chunk(n, c))
                if mine:
                    lost = set(new) - set(dict(fields))
                    if lost - {PLACE_TOO}:
                        ap.error('"%s" has no field %s to change' % (a.car, ', '.join('0x%X' % x for x in lost)))
                    items.append(chunk(n, b''.join(chunk(i, new.get(i, e)) for i, e in fields)))
            d = b''.join(items)
        out.append(chunk(number, d))
    with open(a.out, 'wb') as f:
        f.write(chunk(root, b''.join(out)))
    print('%s: "%s" written to %s' % (os.path.basename(a.mission), a.copy or a.car, a.out))


if __name__ == '__main__':
    main()
