"""Puts the No. 82 Gammon bomb (tools/guns/gammon82) into the original game's tables.

    python tools/add_gammon82.py FROM/Tables TO/Tables

Adds item GRENADE to items.sav and its first-person animations to FpvAnims.sav, as far as FROM has them. An entry of ours that is there already is made anew. All else stays.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_breda30 import chunk, chunks  # noqa: E402
from add_carried_mg42 import ANIMATIONS, FIRST, FPV_MODEL, MODEL  # noqa: E402
from add_mounted_mg34 import IMAGE, NAME, NAME_SIZE, TEXT, WEIGHT, read_slots  # noqa: E402

GRENADE, NO69 = 444, 60                                   # what is not said below is as at the game's No. 69, which has the same fuze: it goes off when it hits
SHORT_NAME, VELOCITY, IDEAL_RANGE, EFFECT, SOUND, DAMAGE, RADIUS = 172, 192, 196, 220, 224, 228, 232          # a grenade's, not a gun's
WORDS = {IMAGE: 20, MODEL: 20, FPV_MODEL: 20, NAME: NAME_SIZE, SHORT_NAME: 8}
VALUES = {FPV_MODEL: b'w_gammon82FPV', IMAGE: b'wi_br-gammon82', MODEL: b'w_gammon82', NAME: b'No. 82 Gammon', TEXT: 31444, WEIGHT: 1.0, SHORT_NAME: b'No.82',
          VELOCITY: 14.0, IDEAL_RANGE: 30.0,              # three times as heavy as the No. 69 (18 m/s): it flies about 20 m
          EFFECT: 43, SOUND: 2, DAMAGE: 4000.0, RADIUS: 8.0}      # the blast, sound and radius of the 8.8 cm shell
THEIRS, OURS = b'#FPVGnew69', b'#FPVGammon82'


def add_items(data):
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1 and slots[NO69][MODEL:MODEL + 7] == b'w_No69\0' and struct.unpack_from('<iiff', slots[NO69], EFFECT) == (41, 0, 1500.0, 5.0)
    assert len(slots[GRENADE]) == 4 or b'Gammon' in slots[GRENADE][NAME:NAME + NAME_SIZE], 'slot %d is taken' % GRENADE
    new = bytearray(slots[NO69])
    for at, value in VALUES.items():
        if isinstance(value, bytes):
            assert len(value) < WORDS[at]
            new[at:at + WORDS[at]] = value.ljust(WORDS[at], b'\0')
        else:
            struct.pack_into('<f' if isinstance(value, float) else '<i', new, at, value)
    slots[GRENADE] = bytes(new)
    body = b''.join(slots)
    assert len(body) <= len(data), 'no room behind the slots'
    return body + (filler[:1] or b'\xcd') * (len(data) - len(body))


def add_animations(data):
    [(number, body)] = chunks(data)
    assert number == ANIMATIONS, 'not an FpvAnims.sav'
    entries = dict(chunks(body))
    def renamed(events):                                  # the No. 69's entry with our clips' names, and the lengths of all pieces after them
        out = b''
        for event, content in chunks(events):
            pieces = b''
            for number, piece in chunks(content):
                if number == 3000 and piece:              # the clip's name, then how long it is blended in
                    [name, blend] = piece[:-4], piece[-4:]
                    piece = chunk(1000, next(chunks(name))[1].replace(THEIRS, OURS)) + blend
                pieces += chunk(number, piece)
            out += chunk(event, pieces)
        return out

    assert entries[FIRST + NO69].count(THEIRS) == 7, 'not the No. 69 that is expected'
    entries[FIRST + GRENADE] = renamed(entries[FIRST + NO69])
    assert entries[FIRST + GRENADE].count(OURS) == 7
    return chunk(ANIMATIONS, b''.join(chunk(k, entries[k]) for k in sorted(entries)))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    done = 0
    for name, change in (('items.sav', add_items), ('FpvAnims.sav', add_animations)):
        path = os.path.join(sys.argv[1], name)
        if os.path.exists(path):
            with open(path, 'rb') as f:
                data = change(f.read())
            with open(os.path.join(sys.argv[2], name), 'wb') as f:
                f.write(data)
            print(name)
            done += 1
    if not done:
        sys.exit('no table in ' + sys.argv[1])
