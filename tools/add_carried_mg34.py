"""Puts the carried MG 34 (tools/build_mg34.py) into the original game's tables.

    python tools/add_carried_mg34.py FROM/Tables TO/Tables

Adds item ITEM to items.sav and its first-person animations to FpvAnims.sav: the game's Degtyarev (31), on whose rig the gun is, with the MG 34's own name, weight,
speed, sounds and ammunition, and a reload of its own. The game's MG 34 belt (201), which none of its guns uses, becomes the drum of 50 rounds. All else stays.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_mounted_mg34 import AMMO, CARRIED_MG34, IMAGE, MG34_BELT, MG34_WEIGHT, NAME, NAME_SIZE, RELOAD_SOUND, SHOT_SOUND, TEXT, TEXT_MG34, WEIGHT, drum, joined, read_slots  # noqa: E402

ITEM, DEGTYAREV = CARRIED_MG34, 31
FPV_MODEL, MODEL, TEAM, VELOCITY, SHORT_NAME = 8, 48, 132, 188, 216          # in a slot, as those of add_mounted_mg34.py
WORDS = {IMAGE: 20, MODEL: 20, FPV_MODEL: 20, NAME: NAME_SIZE, SHORT_NAME: 8}
VALUES = {FPV_MODEL: b'w_mg34FPV', IMAGE: b'wi_ge-mg34', MODEL: b'w_mg34', NAME: b'MG 34', TEXT: TEXT_MG34, WEIGHT: MG34_WEIGHT, TEAM: 1, SHOT_SOUND: 34, RELOAD_SOUND: 38,
          VELOCITY: 765.0, SHORT_NAME: b'mg34', AMMO: MG34_BELT}             # the sounds are the game's own of its MG 34
ANIMATIONS, FIRST = 0x3039, 100                      # FpvAnims.sav: its chunk, and the number of item 0's


def add_item(data):
    slots, filler = read_slots(data)
    assert slots[DEGTYAREV][MODEL:].lower().startswith(b'w_deg'), 'no Degtyarev'
    assert len(slots[ITEM]) == 4 or slots[ITEM][MODEL:].startswith(b'w_mg34\0'), 'slot %d is taken' % ITEM
    new = bytearray(slots[DEGTYAREV])
    for at, value in VALUES.items():
        if isinstance(value, bytes):
            new[at:at + WORDS[at]] = value.ljust(WORDS[at], b'\0')
        else:
            struct.pack_into('<f' if isinstance(value, float) else '<i', new, at, value)
    slots[ITEM] = bytes(new)
    slots[MG34_BELT] = drum(slots[MG34_BELT])
    return joined(slots, filler, len(data))


def add_animations(data, item=ITEM, reload=b'#FPVmg34Reload.I3D\0'):
    from add_breda30 import chunk, chunks
    [(number, body)] = chunks(data)
    assert number == ANIMATIONS, 'not an FpvAnims.sav'
    entries, out = dict(chunks(body)), b''
    for event, content in chunks(entries[FIRST + DEGTYAREV]):
        if event == 2006:                                                    # the reload
            (kind, piece), *others = chunks(content)                         # up to four, by chance; the game has one
            [(name, _)] = chunks(piece[:-4])
            content = chunk(kind, chunk(name, reload) + piece[-4:]) + b''.join(chunk(*other) for other in others)
        out += chunk(event, content)
    entries[FIRST + item] = out
    return chunk(ANIMATIONS, b''.join(chunk(n, entries[n]) for n in sorted(entries)))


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
