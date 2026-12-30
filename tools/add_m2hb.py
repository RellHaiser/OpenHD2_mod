"""Gives the game's Browning M2HB (item 36, which it has without a stationary gun) the gunner's poses of the MG 42, for tools/build_m2hb.py.

    python tools/add_m2hb.py FROM/Tables/items.sav TO/Tables/items.sav

The game takes a gunner's pose from the gun's projectile type: 0 has a machine gunner, standing, crouching and lying.
"""
import struct
import sys

from add_mounted_mg34 import NAME, joined, read_slots

ITEM, PROJECTILE_TYPE = 36, 176


def add(data):
    slots, filler = read_slots(data)
    slot = bytearray(slots[ITEM])
    assert slot[NAME:].startswith(b'Brow.5 - gigant\0') and struct.unpack_from('<I', slot, PROJECTILE_TYPE)[0] in (0, 2), 'item 36 is another one here'
    struct.pack_into('<I', slot, PROJECTILE_TYPE, 0)
    slots[ITEM] = bytes(slot)
    return joined(slots, filler, len(data))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as f:
        data = add(f.read())
    with open(sys.argv[2], 'wb') as f:
        f.write(data)
    print('item %d has the MG 42\'s poses' % ITEM)


if __name__ == '__main__':
    main()
