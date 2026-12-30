"""Adds the 5 cm guns of the Panzer III Ausf. J (tools/build_panzer3j.py) to an item table of the original game: the short KwK 38 L/42, the long KwK 39 L/60
and the shell of both.

    python tools/add_kwk5cm.py FROM/Tables/items.sav TO/Tables/items.sav

The guns are the game's tank gun "KwK 36 (Panzer)" (51) with a name, a shell, a hit and a speed of their own: they reload and sound the same. Their hits lie between
the 4.7 cm guns (2400 and 2500) and the 7.5 cm ones (3450 to 3600) of the older HD2_ItemMod_NWM; the short gun's is what the original game gives the Panzer III's.
The shell is the Panzer III's (214) under a number of its own. That is below 256, because the original sends a vehicle's store to other players with 8 bits for an item
(docs/Weapon_Pipeline.md). The game's own table has "AMMO Flammewer" there, which no gun shoots and no mission holds; HD2_ItemMod_NWM's has nothing. The table
keeps its size.
"""
import struct
import sys

from add_mounted_mg34 import NAME, NAME_SIZE, TEXT, WEIGHT, read_slots

SHELL = 207
#        number  name                 short name   metres a second   the hit of its shell
GUNS = ((365, b'5 cm KwK 38 L/42', b'kwk5k', 250.0, 3250.0),
        (366, b'5 cm KwK 39 L/60', b'kwk5l', 300.0, 3400.0))
SHELL_NAME, UNUSED = b'AMMO 5 cm KwK', b'AMMO Flammewer'
SHELL_WEIGHT = 4.0
PANZER, PANZER_SHELL = 51, 214
AMMO, SHORT_NAME, SPEED, HIT = 340, 172, 0xC0, 0xE4     # of a gun that shoots projectiles


def add(data, guns=GUNS, shell=(SHELL, SHELL_NAME, UNUSED, SHELL_WEIGHT)):
    ammo, ammo_name, unused, weight = shell
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1, 'something follows the slots'
    for number, names in ((ammo, (ammo_name, unused)), *((g[0], (g[1],)) for g in guns)):
        assert len(slots[number]) == 4 or any(slots[number][NAME:].startswith(n + b'\0') for n in names), 'slot %d is taken' % number

    def copied(number, name, of):
        slot = bytearray(slots[of])
        slot[NAME:NAME + NAME_SIZE] = name.ljust(NAME_SIZE, b'\0')
        struct.pack_into('<I', slot, TEXT, 31000 + number)
        return slot

    gun = slots[PANZER]
    assert gun[NAME:].startswith(b'KwK 36 (Panzer)') and struct.unpack_from('<I', gun, AMMO)[0] == PANZER_SHELL
    assert struct.unpack_from('<f', gun, SPEED)[0] == 250 and struct.unpack_from('<f', gun, HIT)[0] in (2900, 3250)
    for number, name, short, speed, hit in guns:
        slot = copied(number, name, PANZER)
        slot[SHORT_NAME:SHORT_NAME + 8] = short.ljust(8, b'\0')
        struct.pack_into('<I', slot, AMMO, ammo)
        struct.pack_into('<f', slot, SPEED, speed)
        struct.pack_into('<f', slot, HIT, hit)
        slots[number] = bytes(slot)
    slot = copied(ammo, ammo_name, PANZER_SHELL)
    struct.pack_into('<f', slot, WEIGHT, weight)
    slots[ammo] = bytes(slot)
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
    print('items %s and %d added' % (', '.join(str(g[0]) for g in GUNS), SHELL))


if __name__ == '__main__':
    main()
