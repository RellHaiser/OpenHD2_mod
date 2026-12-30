"""Adds the 2 cm KwK 38 of the Sd.Kfz. 222 (tools/build_sdkfz222.py) to an item table of the original game: the gun and its magazine of 10 rounds.

    python tools/add_kwk38.py FROM/Tables/items.sav TO/Tables/items.sav

The gun is the game's 2 cm Flak 38 (46) with another name and ammunition; its magazine is that of the Flak (209, 20 rounds) with the 10 that the KwK's has.
The magazine's number is below 256, because a vehicle's store is sent to other players with 8 bits for an item (docs/Weapon_Pipeline.md), and it is the
only one there that neither the game's own table nor the older HD2_ItemMod_NWM's uses. The table keeps its size.
"""
import struct
import sys

from add_mounted_mg34 import NAME, NAME_SIZE, TEXT, WEIGHT, read_slots

GUN, MAGAZINE = 364, 255
FLAK, FLAK_MAGAZINE = 46, 209
ROUNDS, AMMO = 176, 340                      # of ammunition; of a gun that shoots projectiles
SHORT_NAME = 172


def add(data):
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1, 'something follows the slots'
    for number, name in ((GUN, b'2 cm KwK 38'), (MAGAZINE, b'AMMO KwK 38')):
        assert len(slots[number]) == 4 or slots[number][NAME:].startswith(name + b'\0'), 'slot %d is taken' % number
    gun, magazine = bytearray(slots[FLAK]), bytearray(slots[FLAK_MAGAZINE])
    assert gun[NAME:].startswith(b'flak 38') and struct.unpack_from('<I', gun, AMMO)[0] == FLAK_MAGAZINE and struct.unpack_from('<f', magazine, ROUNDS)[0] == 20
    for slot, number, name, weight in ((gun, GUN, b'2 cm KwK 38', 110.0), (magazine, MAGAZINE, b'AMMO KwK 38', 5.0)):
        slot[NAME:NAME + NAME_SIZE] = name.ljust(NAME_SIZE, b'\0')
        struct.pack_into('<I', slot, TEXT, 31000 + number)
        struct.pack_into('<f', slot, WEIGHT, weight)
    gun[SHORT_NAME:SHORT_NAME + 8] = b'kwk38'.ljust(8, b'\0')
    struct.pack_into('<I', gun, AMMO, MAGAZINE)
    struct.pack_into('<f', magazine, ROUNDS, 10.0)
    slots[GUN], slots[MAGAZINE] = bytes(gun), bytes(magazine)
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
    print('items %d and %d added' % (GUN, MAGAZINE))


if __name__ == '__main__':
    main()
