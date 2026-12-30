"""Puts the Hafthohlladung (tools/guns/hafthohlladung) into the original game's tables.

    python tools/add_hafthohlladung.py FROM/Tables TO/Tables

Adds item CHARGE to items.sav and its first-person animations to FpvAnims.sav, as far as FROM has them. An entry of ours that is there already is made anew. All else stays.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_breda30 import TEAM, chunk, chunks  # noqa: E402
from add_carried_mg42 import ANIMATIONS, FIRST, FPV_MODEL, MODEL  # noqa: E402
from add_mounted_mg34 import IMAGE, NAME, NAME_SIZE, TEXT, WEIGHT, read_slots  # noqa: E402

CHARGE, CLAM = 445, 66                                    # what is not said below is as at the game's Clam: it sticks to a vehicle and wrecks it after 15 seconds
BEHAVIOUR, STICKS = 220, 11
WORDS = {IMAGE: 20, MODEL: 20, FPV_MODEL: 20, NAME: NAME_SIZE}
VALUES = {FPV_MODEL: b'w_hafthohlFPV', IMAGE: b'wi_ge-hafthohl', MODEL: b'w_hafthohl', NAME: b'Hafthohlladung', TEXT: 31445, WEIGHT: 3.0, TEAM: 1}
CLIPS = {2000: b'Idle1', 2001: b'Idle1', 2008: b'Arm', 2009: b'Disarm', 2010: b'Disarm'}      # by the event's number: held, drawn, put away. The game plays no others of a charge


def add_items(data):
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1 and slots[CLAM][MODEL:MODEL + 9] == b'w_charge\0' and struct.unpack_from('<i', slots[CLAM], BEHAVIOUR)[0] == STICKS
    assert len(slots[CHARGE]) == 4 or b'Hafthohl' in slots[CHARGE][NAME:NAME + NAME_SIZE], 'slot %d is taken' % CHARGE
    new = bytearray(slots[CLAM])
    for at, value in VALUES.items():
        if isinstance(value, bytes):
            assert len(value) < WORDS[at]
            new[at:at + WORDS[at]] = value.ljust(WORDS[at], b'\0')
        else:
            struct.pack_into('<f' if isinstance(value, float) else '<i', new, at, value)
    slots[CHARGE] = bytes(new)
    body = b''.join(slots)
    assert len(body) <= len(data), 'no room behind the slots'
    return body + (filler[:1] or b'\xcd') * (len(data) - len(body))


def add_animations(data):
    [(number, body)] = chunks(data)
    assert number == ANIMATIONS, 'not an FpvAnims.sav'
    entries = dict(chunks(body))
    out = b''
    for event, content in chunks(entries[FIRST + CLAM]):  # the Clam's entry with our clips
        pieces = b''
        for number, piece in chunks(content):
            if number == 3000:                            # the clip's name, then up to which of 100 it is played
                piece = chunk(1000, b'#FPVHafthohl' + CLIPS[event] + b'.I3D\0') + struct.pack('<I', 100) if event in CLIPS else b''
            pieces += chunk(number, piece)
        out += chunk(event, pieces)
    entries[FIRST + CHARGE] = out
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
