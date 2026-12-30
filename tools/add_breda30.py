"""Puts the carried Breda Mod. 30 (tools/guns/breda30) into the original game's tables.

    python tools/add_breda30.py FROM/Tables TO/Tables

Adds to those of items.sav, FpvAnims.sav and IngameSounds.def that FROM has: item GUN and its chargers AMMO, the gun's first-person animations,
and the sound of its reload, number SOUND of the weapons' handling. An entry of ours that is there already is made anew. All else stays.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_mounted_mg34 import AMMO as AMMO_ITEM, FULL, IMAGE, NAME, NAME_SIZE, RELOAD_SOUND, SHOT_SOUND, TEXT, WEIGHT, read_slots  # noqa: E402
from add_carried_mg42 import ANIMATIONS, FIRST, FPV_MODEL, MODEL, SHORT_NAME, VELOCITY  # noqa: E402

GUN, AMMO, SOUND = 438, 439, 85                          # the sound: the first number that is free in the game's own table
ZB26, ZB26_AMMO = 19, 188                                 # what is not said below is as at the game's ZB vz. 26
DAMAGE, DELAY, RELOAD_TIME, TEAM, ROUNDS = 152, 160, 184, 132, 176
WORDS = {IMAGE: 20, MODEL: 20, FPV_MODEL: 20, NAME: NAME_SIZE, SHORT_NAME: 8}
VALUES = {
    GUN: {FPV_MODEL: b'w_breda30FPV', IMAGE: b'wi_it-breda30', MODEL: b'w_breda30', NAME: b'Breda Mod. 30', TEXT: 31438, WEIGHT: 10.6, DAMAGE: 450.0,
          DELAY: 125.0, RELOAD_SOUND: SOUND, RELOAD_TIME: 4900.0, VELOCITY: 618.0, SHORT_NAME: b'Breda30', AMMO_ITEM: AMMO, TEAM: 1},
    AMMO: {IMAGE: b'ii_it-breda30-m', NAME: b'AMMO Breda 30', TEXT: 31439, WEIGHT: 0.6, ROUNDS: 20.0, TEAM: 1}}
CLIPS = 'Idle1 IdleE Shot ShotE AimShot AimShotE Reload - Arm Disarm DisarmE Aim Daim'.split()     # by the event's number; E: no cartridge left in the window
NAME_CHUNK, GROUP, CHAPTER, TABLE = 0x456, 0x4B0, 0x44C, 0x3E8


def chunk(number, body):
    return struct.pack('<HI', number, 6 + len(body)) + body


def chunks(data, at=0):
    while at < len(data):
        number, size = struct.unpack_from('<HI', data, at)
        assert 6 <= size <= len(data) - at, 'a broken table'
        yield number, data[at + 6:at + size]
        at += size


def add_items(data):
    slots, filler = read_slots(data)
    assert len(set(filler)) <= 1 and slots[ZB26][MODEL:MODEL + 7] == b'w_26ZB\0' and slots[ZB26][AMMO_ITEM:AMMO_ITEM + 4] == struct.pack('<I', ZB26_AMMO)
    for item, source in ((GUN, ZB26), (AMMO, ZB26_AMMO)):
        assert len(slots[item]) == 4 or b'reda' in slots[item][NAME:NAME + NAME_SIZE], 'slot %d is taken' % item
        new = bytearray(slots[source])
        for at, value in VALUES[item].items():
            if isinstance(value, bytes):
                assert len(value) < WORDS[at]
                new[at:at + WORDS[at]] = value.ljust(WORDS[at], b'\0')
            else:
                struct.pack_into('<f' if isinstance(value, float) else '<i', new, at, value)
        slots[item] = bytes(new)
    body = b''.join(slots)
    assert len(body) <= len(data), 'no room behind the slots'
    return body + (filler[:1] or b'\xcd') * (len(data) - len(body))


def add_animations(data):
    [(number, body)] = chunks(data)
    assert number == ANIMATIONS, 'not an FpvAnims.sav'
    entries = dict(chunks(body))
    entries[FIRST + GUN] = b''.join(chunk(2000 + i, b'' if clip == '-' else chunk(3000, chunk(1000, b'#FPVBreda30%s.I3D\0' % clip.encode()) + struct.pack('<i', 100)))
                                    for i, clip in enumerate(CLIPS))
    return chunk(ANIMATIONS, b''.join(chunk(n, entries[n]) for n in sorted(entries)))


def add_sound(data):
    [(number, body)] = chunks(data)
    assert number == TABLE, 'not an IngameSounds.def'
    out = []
    for number, body in chunks(body):
        if number == CHAPTER and body.startswith(chunk(NAME_CHUNK, b'Weapon Manipulation\0')):
            parts = list(chunks(body))
            groups = [b for n, b in parts if n == GROUP]
            [zb26] = [b for b in groups if b'zb26_r.wav' in b]
            assert len(groups) == SOUND or b'breda30_r.wav' in groups[SOUND], 'the next free sound is %d' % len(groups)
            groups[SOUND:SOUND + 1] = [renamed(zb26)]
            body = b''.join(chunk(n, b) for n, b in parts if n != GROUP) + b''.join(chunk(GROUP, b) for b in groups)
        out.append(chunk(number, body))
    return chunk(TABLE, b''.join(out))


def renamed(group):
    """The ZB 26's sound with our name and file: as loud and heard as far."""
    out = []
    for number, body in chunks(group):
        if b'zb26_r.wav' in body:
            body = b''.join(chunk(n, b'breda30_r.wav\0' if b == b'zb26_r.wav\0' else b) for n, b in chunks(body))
        elif b'ZB26' in body:
            body = b'I Breda 30 Reload\0'
        out.append(chunk(number, body))
    return b''.join(out)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    done = 0
    for name, change in (('items.sav', add_items), ('FpvAnims.sav', add_animations), ('IngameSounds.def', add_sound)):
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


if __name__ == '__main__':
    main()
