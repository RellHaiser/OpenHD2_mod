"""Finishes the original game's item 49, "flak 88", in an item table. The game places the 8.8 cm Flak only as scenery, and its item was never completed:

    python tools/add_flak88.py FROM/Tables/items.sav TO/Tables/items.sav

    the flash at the muzzle   9, "a flak shell bursts in the air"   ->  80, a tank gun's
    where the shell hits      1, blood                              ->  43, a tank gun's shell
    the sound of loading      0                                     ->  80, the PaK 40's
    scatter                   5.0, as no other gun                  ->  0.5, the Tiger's, which is the same gun
    muzzle velocity           1000 m/s                              ->  820 m/s, the real gun's

What the shell does stays: 4000 within 8 m. (The numbers of the effects are places in Tables/effects.def.) For OpenHD2 the same is in
mods/Flak36/Tables/OpenHD2/items.toml.
"""
import struct
import sys

from add_mounted_mg34 import NAME, read_slots

ITEM, PART = 49, 0x8C                        # the item; where a gun's own values begin in its slot
#         in the part  kind  the game's  ours
VALUES = ((0x10, 'i', 0, 37), (0x18, 'i', 9, 80), (0x2C, 'i', 0, 80), (0x34, 'f', 1000.0, 820.0), (0x40, 'f', 5.0, 0.5), (0x50, 'i', 1, 43))


def add(data):
    slots, filler = read_slots(data)
    slot = bytearray(slots[ITEM])
    assert slot[NAME:].startswith(b'flak 88\0'), 'item 49 is another one here'
    for at, kind, old, new in VALUES:
        found = struct.unpack_from('<' + kind, slot, PART + at)[0]
        assert found in (old, new), 'item 49 has been changed: %s at %#x' % (found, at)
        struct.pack_into('<' + kind, slot, PART + at, new)
    slots[ITEM] = bytes(slot)
    return b''.join(slots) + filler


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as f:
        data = f.read()
    made = add(data)
    assert len(made) == len(data)
    with open(sys.argv[2], 'wb') as f:
        f.write(made)
    print('item 49 finished: %d bytes differ' % sum(a != b for a, b in zip(data, made)))


if __name__ == '__main__':
    main()
