"""Puts the carried MG 42 (tools/build_mg42.py) into the original game's tables.

    python tools/add_carried_mg42.py FROM/Tables TO/Tables

Adds item ITEM to items.sav and its first-person animations to FpvAnims.sav: the carried MG 34 (tools/add_carried_mg34.py) with the MG 42's own name, picture, text,
sound, speed and weight, and a reload of its own. Item DRUM is its ammunition, the game's MG 42 belt (216) as a drum of 50 rounds. The belt itself, which the
stationary MG 42s and the aircraft's guns use, stays, and so does all else. The MG 34 does not have to be there.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add_carried_mg34 as mg34  # noqa: E402
from add_carried_mg34 import ANIMATIONS, FIRST, FPV_MODEL, MODEL, SHORT_NAME, TEAM, VELOCITY, WORDS  # noqa: E402,F401 (others take them from here)
from add_mounted_mg34 import AMMO, IMAGE, MG42, MG42_BELT, NAME, NAME_SIZE, SHOT_SOUND, TEXT, WEIGHT, drum, joined, read_slots  # noqa: E402

ITEM, DRUM = 362, 446
POUCH = 68                                           # in a slot, of ammunition
GUN_AND_DRUM, MUZZLE_VELOCITY = 13.83, 755.0


def add_item(data):
    slots, filler = read_slots(data)
    for item, name in ((ITEM, b'MG 42\0'), (DRUM, b'AMMO MG 42 drum\0')):
        assert len(slots[item]) == 4 or slots[item][NAME:].startswith(name), 'slot %d is taken' % item
    new = bytearray(read_slots(mg34.add_item(data))[0][mg34.ITEM])
    for offset, size in ((IMAGE, 20), (TEXT, 4), (SHOT_SOUND, 4)):
        new[offset:offset + size] = slots[MG42][offset:offset + size]
    for offset, text in ((NAME, b'MG 42'), (MODEL, b'w_mg42'), (FPV_MODEL, b'w_mg42FPV'), (SHORT_NAME, b'mg42')):
        new[offset:offset + WORDS[offset]] = text.ljust(WORDS[offset], b'\0')
    for offset, value in ((WEIGHT, GUN_AND_DRUM), (VELOCITY, MUZZLE_VELOCITY)):
        struct.pack_into('<f', new, offset, value)
    struct.pack_into('<I', new, AMMO, DRUM)
    slots[ITEM] = bytes(new)
    full = bytearray(drum(slots[MG42_BELT]))
    full[NAME:NAME + NAME_SIZE] = b'AMMO MG 42 drum'.ljust(NAME_SIZE, b'\0')
    struct.pack_into('<I', full, TEXT, 31000 + DRUM)
    struct.pack_into('<I', full, POUCH, 1)           # as the MG 34's: a soldier has room for it
    slots[DRUM] = bytes(full)
    return joined(slots, filler, len(data))


def add_animations(data):
    return mg34.add_animations(data, ITEM, b'#FPVmg42Reload.I3D\0')


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for name, change in (('items.sav', add_item), ('FpvAnims.sav', add_animations)):
        with open(os.path.join(sys.argv[1], name), 'rb') as f:
            data = change(f.read())
        with open(os.path.join(sys.argv[2], name), 'wb') as f:
            f.write(data)
        print('%s: item %d' % (name, ITEM))


if __name__ == '__main__':
    main()
