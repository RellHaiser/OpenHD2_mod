"""Puts the stationary MG 34s (tools/build_mg34_lafette.py, tools/build_mg34_ground.py) into the game: their weapon item, and guns on a map.

    python tools/add_mounted_mg34.py item FROM/Tables/items.sav TO/Tables/items.sav
    python tools/add_mounted_mg34.py place MISSION_FOLDER TO_FOLDER [GUN ...]

item    adds item ITEM, "MG 34" on a mount: the mounted MG 42 (33) with the MG 34's name, picture, weight and sounds. It shares the MG 42's belt (216).
        And DRUM_ITEM, the same gun with the drum, for the lying gunner and for the BMW R 75: its ammunition is the game's MG 34 belt (201), which becomes
        the drum of 50 rounds. Neither is the tank's MG 34 (48) nor the carried one (309): the game takes the gunner's pose from the projectile
        type, and only the MG 42's has a machine gunner, standing, crouching or lying by the model's seat. The table keeps its size: its 500 slots are followed by filler.
place   copies the mission's actors.bin and items.dat with the stationary MG 42s named (by default all of them) turned into
        MG 34s of the same kind (KINDS), and the MG 42 belts stored at the lying ones into the MG 34's drums. Both models' names have the
        same length, so nothing else in the files moves.
"""
import os
import struct
import sys

ITEM, DRUM_ITEM = 361, 369
MG42, TANK_MG34, CARRIED_MG34 = 33, 48, 309
MG42_BELT, MG34_BELT = 216, 201
OLD, NEW = b'w_mg42', b'w_mg34'
KINDS = (b'Crouch', b'Stand', b'Lie', b'MP')          # on the Lafette, on the bipod, on the bipod and prone, on the tripod
SLOTS, FULL = 500, 508
TEXT_MG34, MG34_WEIGHT = 31309, 14.26                # its name (mods/MG34/Text); the gun with its drum
# Offsets in a slot (8 + the record's, src/game/item_defs.cpp).
NAME, NAME_SIZE = 88, 20
IMAGE, TEXT, WEIGHT, SHOT_SOUND, RELOAD_SOUND, AMMO = 28, 108, 112, 156, 180, 332
TEAM, ROUNDS, DRUM_WEIGHT = 132, 176, 2.26


def read_slots(data):
    slots, at = [], 0
    for _ in range(SLOTS):
        size = FULL if struct.unpack_from('<I', data, at)[0] else 4
        slots.append(data[at:at + size])
        at += size
    return slots, data[at:]


def joined(slots, filler, size):
    body = b''.join(slots)
    assert len(body) <= size, 'no room behind the slots'
    return body + (filler[:1] or b'\xcd') * (size - len(body))


def drum(belt):
    """A belt as the Gurttrommel 34: 50 rounds, the Axis'."""
    new = bytearray(belt)
    for offset, kind, value in ((WEIGHT, '<f', DRUM_WEIGHT), (TEAM, '<i', 1), (ROUNDS, '<f', 50.0)):
        struct.pack_into(kind, new, offset, value)
    return bytes(new)


def add_item(data):
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1, 'something follows the slots'
    for item in (ITEM, DRUM_ITEM):
        assert len(slots[item]) == 4 or slots[item][NAME:NAME + 5] == b'MG 34', 'slot %d is taken' % item
    new = bytearray(slots[MG42])
    for offset in (SHOT_SOUND, RELOAD_SOUND):
        new[offset:offset + 4] = slots[TANK_MG34][offset:offset + 4]
    new[IMAGE:IMAGE + 20] = b'wi_ge-mg34'.ljust(20, b'\0')
    struct.pack_into('<I', new, TEXT, TEXT_MG34)
    struct.pack_into('<f', new, WEIGHT, MG34_WEIGHT)
    for item, name, ammunition in ((ITEM, b'MG 34 Lafette', MG42_BELT), (DRUM_ITEM, b'MG 34 drum', MG34_BELT)):
        new[NAME:NAME + NAME_SIZE] = name.ljust(NAME_SIZE, b'\0')
        struct.pack_into('<I', new, AMMO, ammunition)
        slots[item] = bytes(new)
    slots[MG34_BELT] = drum(slots[MG34_BELT])
    return joined(slots, filler, len(data))


def place(actors, items, guns):
    actors, items = bytearray(actors), bytearray(items)
    wanted = {g.lower() for g in guns}
    done, lying, belts = [], set(), 0
    for kind in KINDS:
        model, at = (OLD + kind).lower() + b'\0', 0
        while True:
            at = actors.lower().find(model, at)
            if at < 0:
                break
            # A model's name: chunk 0x2012 (u16 id, u32 size with this header). The object's own is the last chunk 0x0010
            # before its position, chunk 0x0020.
            if struct.unpack_from('<HI', actors, at - 6) == (0x2012, 6 + len(model)):
                pos = actors.rfind(b'\x20\x00\x12\x00\x00\x00', 0, at)
                start = actors.rfind(b'\x10\x00', 0, pos)
                while start + struct.unpack_from('<I', actors, start + 2)[0] != pos:
                    start = actors.rfind(b'\x10\x00', 0, start)
                name = bytes(actors[start + 6:pos - 1])
                if not wanted or name.decode('latin1').lower() in wanted:
                    actors[at:at + len(NEW)] = NEW
                    done.append(name)
                    if kind == b'Lie':
                        lying.add(name.lower())
            at += 1
    missing = wanted - {n.decode('latin1').lower() for n in done}
    assert done and not missing, 'no such MG 42: %s' % ', '.join(sorted(missing) or ['any'])
    at = 4
    while at + 4 < len(items):                           # u32 length, the name and a byte more, container, type, uid, placed
        size, = struct.unpack_from('<I', items, at)
        name = bytes(items[at + 4:at + 4 + size - 1])
        at += 4 + size + 1
        _, kind, _, placed = struct.unpack_from('<4i', items, at)
        if name.lower() in lying and kind == MG42_BELT:
            struct.pack_into('<i', items, at + 4, MG34_BELT)
            belts += 1
        at += 24 + (32 if placed else 0)
    assert at == len(items), 'items.dat is not of version 0x10'
    return bytes(actors), bytes(items), done, belts


def find(folder, name):
    return next(os.path.join(folder, f) for f in os.listdir(folder) if f.lower() == name)


def main():
    if len(sys.argv) < 4 or sys.argv[1] not in ('item', 'place'):
        sys.exit(__doc__)
    source, target = sys.argv[2:4]
    if sys.argv[1] == 'item':
        with open(source, 'rb') as f:
            data = add_item(f.read())
        with open(target, 'wb') as f:
            f.write(data)
        print('items %d and %d added' % (ITEM, DRUM_ITEM))
        return
    files = [find(source, n) for n in ('actors.bin', 'items.dat')]
    actors, items, done, belts = place(*[open(f, 'rb').read() for f in files], sys.argv[4:])
    for path, data in zip(files, (actors, items)):
        with open(os.path.join(target, os.path.basename(path)), 'wb') as f:
            f.write(data)
    print('%d guns (%s), %d belts made drums' % (len(done), ', '.join(n.decode('latin1') for n in done), belts))


if __name__ == '__main__':
    main()
