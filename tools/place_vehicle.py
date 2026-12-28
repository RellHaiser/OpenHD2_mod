"""Lists the vehicles of a mission, and gives one of them another model, place or driving values (docs/Vehicle_Pipeline.md).

    python tools/place_vehicle.py actors.bin
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME [--model la_NEW] [--at X Y Z] [--turn DEGREES]
                                  [--like OTHER/actors.bin:NAME] [--copy NEW_NAME]

--car    the vehicle's own name in the mission, as the list shows it
--model  the new model's name, without .4ds
--at     its place in metres; --turn: 0 looks along +z, 90 along +x
--like   the driving values (mass, engine, gears, suspension, tyres, sounds) of a vehicle in this or another mission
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mission')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--car')
    ap.add_argument('--model')
    ap.add_argument('--at', nargs=3, type=float)
    ap.add_argument('--turn', type=float)
    ap.add_argument('--like')
    ap.add_argument('--copy')
    a = ap.parse_args()
    root, parts = read(a.mission)
    found = cars(parts)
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
