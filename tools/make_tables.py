"""Builds the tables of the mods with new items from the original game's own, and one set for all of them together (mods/Tables_All).

    python tools/make_tables.py STOCK

STOCK is a folder with the game's own tables, taken out of its archives; a later archive's counts: items.sav (PatchX01.dta), FpvAnims.sav, anim.sav and
mpmaplist.txt (SabreSquadron.dta), IngameSounds.def (Patch.dta). Their sizes and checksums are looked at: a game folder's loose files are often a mod's, and what a mod
has changed there would get into every package.

A package gets the game's own table with its own items and nothing else (BUILT). The other packages' tables are taken as they are (Readher's guns, whose scripts are
elsewhere) and looked at in the same way. Tables_All has what any of them changes. No two may change the same entry differently.
Tables/OpenHD2/*.toml are written by hand.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add_breda30, add_breda37, add_carried_mg34, add_carried_mg42, add_flak88, add_gammon82, add_hafthohlladung, add_kwk38, add_kwk40, add_kwk5cm, add_m2hb, add_mounted_mg34  # noqa: E401,E402
from add_breda30 import chunk, chunks  # noqa: E402

MODS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mods')
STOCK = {'items.sav': '07d347c8fa6c6aadafe6a0e579ec2197', 'FpvAnims.sav': '8044fb5a454c3bd0067efcabf069fe19', 'anim.sav': '883e8a5f2a276ce604e1e408d09e7752',
         'IngameSounds.def': 'd77401445c14190305265d3e03bedd14', 'mpmaplist.txt': 'b4d0ba09afb913af680b57a38fa54c28'}


def kwk40(data):
    return add_kwk5cm.add(data, add_kwk40.GUNS, add_kwk40.SHELL)


def lying(data):
    """The pose of the gunner who lies at a gun of projectile type 1, which the game leaves empty: the one at the MG 42."""
    at = 111608
    assert data[at - 20:at] == b'(mg42lie'.ljust(20, b'\0') and data[at:at + 20] == bytes(20)
    return data[:at] + data[at - 20:at] + data[at + 20:]


BUILT = {
    'M1919': {'anim.sav': lying},
    'MG34': {'items.sav': add_carried_mg34.add_item, 'FpvAnims.sav': add_carried_mg34.add_animations},
    'MG34_Lafette': {'items.sav': add_mounted_mg34.add_item},
    'MG34_Ground': {'items.sav': add_mounted_mg34.add_item},
    'MG42': {'items.sav': add_carried_mg42.add_item, 'FpvAnims.sav': add_carried_mg42.add_animations},
    'M2HB': {'items.sav': add_m2hb.add},
    'BredaM37': {'items.sav': add_breda37.add},
    'Breda30': {'items.sav': add_breda30.add_items, 'FpvAnims.sav': add_breda30.add_animations, 'IngameSounds.def': add_breda30.add_sound},
    'SdKfz_222': {'items.sav': add_kwk38.add},
    'Panzer_III_J': {'items.sav': add_kwk5cm.add},
    'Panzer_IV_G': {'items.sav': kwk40},
    'StuG_III_G': {'items.sav': kwk40},
    'Flak36': {'items.sav': add_flak88.add},
    'Gammon_Bomb': {'items.sav': add_gammon82.add_items, 'FpvAnims.sav': add_gammon82.add_animations},
    'Hafthohlladung': {'items.sav': add_hafthohlladung.add_items, 'FpvAnims.sav': add_hafthohlladung.add_animations},
}
TAKEN = ('New_Pistols', 'New_Submachine_Guns', 'New_Rifles', 'New_Light_Machine_Guns', 'New_Grenades')
# Sets for some of the packages: for those who do not want all
SETS = {'New_Pistols/Tables_with_MGs': ('New_Pistols', 'MG34', 'MG42'),
        'New_Submachine_Guns/Tables_with_MGs_and_pistols': ('New_Submachine_Guns', 'New_Pistols', 'MG34', 'MG42')}


def read(*path):
    with open(os.path.join(*path), 'rb') as f:
        return f.read()


def write(data, *path):
    path = os.path.join(*path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or read(path) != data:
        with open(path, 'wb') as f:
            f.write(data)
        print('written', os.path.relpath(path, MODS))


def entries(name, data):
    if name == 'items.sav':
        return dict(enumerate(add_mounted_mg34.read_slots(data)[0]))
    [(_, body)] = chunks(data)
    return dict(chunks(body))


def changes(name, data, stock):
    old, new = entries(name, stock), entries(name, data)
    assert not set(old) - set(new), 'entries are gone'
    return {k: v for k, v in new.items() if old.get(k) != v}


def together(name, stock, parts):
    """The game's table with the changes of all parts."""
    all_, by = {}, {}
    for package, data in parts.items():
        for k, v in changes(name, data, stock).items():
            assert all_.setdefault(k, v) == v, '%s: %s and %s change %d differently' % (name, by[k], package, k)
            by.setdefault(k, package)
    new = {**entries(name, stock), **all_}
    if name == 'items.sav':
        slots, filler = add_mounted_mg34.read_slots(stock)
        return add_mounted_mg34.joined([new[k] for k in sorted(new)], filler, len(stock)), sorted(all_)
    [(number, _)] = chunks(stock)
    return chunk(number, b''.join(chunk(k, new[k]) for k in sorted(new))), [k - add_carried_mg34.FIRST for k in sorted(all_)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    stock = {}
    for name, checksum in STOCK.items():
        stock[name] = read(sys.argv[1], name)
        if hashlib.md5(stock[name]).hexdigest() != checksum:
            sys.exit('%s is not the game\'s own' % name)
    parts = {'items.sav': {}, 'FpvAnims.sav': {}}
    for package, tables in BUILT.items():
        for name, change in tables.items():
            data = change(stock[name])
            assert len(data) == len(stock[name]) or name != 'items.sav'
            write(data, MODS, package, 'Tables', name)
            if name in parts:
                parts[name][package] = data
            else:
                write(data, MODS, 'Tables_All', name)
    for package in TAKEN:
        for name in parts:
            if os.path.exists(os.path.join(MODS, package, 'Tables', name)):
                parts[name][package] = read(MODS, package, 'Tables', name)
    for name in parts:
        for package, data in parts[name].items():
            print('%-13s %-23s %s' % (name, package, together(name, stock[name], {package: data})[1]))
        data, numbers = together(name, stock[name], parts[name])
        print('%-13s %-23s %s' % (name, 'all', numbers))
        write(data, MODS, 'Tables_All', name)
    for folder, packages in SETS.items():
        write(together('FpvAnims.sav', stock['FpvAnims.sav'], {p: parts['FpvAnims.sav'][p] for p in packages})[0], MODS, folder, 'FpvAnims.sav')


if __name__ == '__main__':
    main()
