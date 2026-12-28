"""Adds the Breda M37 (tools/build_breda37.py) to an item table of the original game: the gun and its strip of 20 rounds.

    python tools/add_breda37.py FROM/Tables/items.sav TO/Tables/items.sav

The gun is the mounted MG 42 (33), whose gunner's poses fit it, with the values of the Japanese Type 92 (30), a gun of the same kind,
where they are not the Breda's own. Both have texts of their own (TEXTY_BREDA.txt). The strip's number is below 256, because the store of
a static gun is sent to other players with 8 bits for an item (docs/Weapon_Pipeline.md). The table keeps its size: its 500 slots are followed
by filler.
"""
import struct
import sys

from add_mounted_mg34 import AMMO, IMAGE, NAME, NAME_SIZE, RELOAD_SOUND, SHOT_SOUND, TEXT, WEIGHT, read_slots

GUN, STRIP = 363, 217
MG42, TYPE92, TYPE92_STRIP = 33, 30, 199
# Offsets in a slot (8 + the record's, src/game/item_defs.cpp), as those of add_mounted_mg34.
DAMAGE, ATTACK_DELAY, RELOAD_TIME, MUZZLE_VELOCITY, IDEAL_RANGE = 152, 160, 184, 188, 192
SHORT_NAME = 216
TEAM, AXIS = 132, 1
ROUNDS = 176                                 # of ammunition


def text(slot, at, value, size):
    slot[at:at + size] = value.encode('ascii').ljust(size, b'\0')


def add(data):
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1, 'something follows the slots'
    for number, name in ((GUN, b'Breda M37'), (STRIP, b'AMMO Breda M37')):
        assert len(slots[number]) == 4 or slots[number][NAME:].startswith(name + b'\0'), 'slot %d is taken' % number

    gun, like = bytearray(slots[MG42]), slots[TYPE92]
    for at in (DAMAGE, SHOT_SOUND, RELOAD_SOUND, RELOAD_TIME, IDEAL_RANGE):
        gun[at:at + 4] = like[at:at + 4]
    text(gun, NAME, 'Breda M37', NAME_SIZE)
    text(gun, IMAGE, 'wi_it-breda37', 20)
    text(gun, SHORT_NAME, 'breda37', 8)
    struct.pack_into('<I', gun, TEXT, 31000 + GUN)
    struct.pack_into('<f', gun, WEIGHT, 19.4)
    struct.pack_into('<f', gun, ATTACK_DELAY, 133.0)                 # milliseconds: 450 rounds a minute
    struct.pack_into('<f', gun, MUZZLE_VELOCITY, 790.0)
    struct.pack_into('<I', gun, AMMO, STRIP)

    strip = bytearray(slots[TYPE92_STRIP])
    text(strip, NAME, 'AMMO Breda M37', NAME_SIZE)
    text(strip, IMAGE, 'ii_it-breda37-m', 20)
    struct.pack_into('<I', strip, TEXT, 31000 + STRIP)
    struct.pack_into('<f', strip, WEIGHT, 0.8)
    struct.pack_into('<f', strip, ROUNDS, 20.0)
    struct.pack_into('<I', strip, TEAM, AXIS)

    slots[GUN], slots[STRIP] = bytes(gun), bytes(strip)
    body = b''.join(slots)
    assert len(body) <= len(data)
    return body + (filler[:1] or b'\xcd') * (len(data) - len(body))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as f:
        data = add(f.read())
    with open(sys.argv[2], 'wb') as f:
        f.write(data)
    print('items %d and %d added' % (GUN, STRIP))


if __name__ == '__main__':
    main()
