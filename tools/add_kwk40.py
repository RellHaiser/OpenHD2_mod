"""Adds the 7.5 cm guns of the Panzer IV Ausf. G (tools/build_panzer4g.py) to an item table of the original game: the KwK 40 L/43, the longer L/48 and the shell
of both.

    python tools/add_kwk40.py FROM/Tables/items.sav TO/Tables/items.sav

They are made as the Panzer III's 5 cm guns are (tools/add_kwk5cm.py): the game's tank gun with a name, a shell, a hit and a speed of their own. The L/43 hits like
the "7,5 cm KwK 40" of HD2_ItemMod_NWM (3600), the L/48 between that and the PaK 40 (3750); the Tiger's gun has 4000. The shell's number is below 256 for network
games with the original. The game's own table has "AMMO Flamethrow" there, which no gun shoots and no mission holds; HD2_ItemMod_NWM's has nothing.
"""
import sys

from add_kwk5cm import add

SHELL = (208, b'AMMO 7,5 cm KwK', b'AMMO Flamethrow', 6.8)
#        number  name                 short name   metres a second   the hit of its shell
GUNS = ((367, b'7,5 cm KwK 40 L/43', b'kwk40k', 300.0, 3600.0),
        (368, b'7,5 cm KwK 40 L/48', b'kwk40l', 300.0, 3700.0))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as f:
        data = add(f.read(), GUNS, SHELL)
    with open(sys.argv[2], 'wb') as f:
        f.write(data)
    print('items %s and %d added' % (', '.join(str(g[0]) for g in GUNS), SHELL[0]))


if __name__ == '__main__':
    main()
