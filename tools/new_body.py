"""Puts a vehicle's rebuilt body under the guns that a finished model already has.

    python tools/new_body.py MODEL.4ds --old BODY_BEFORE.4ds --new BODY_NOW.4ds --out DIR        writes DIR/<MODEL>.4ds

For a mended body, when the guns on it shall stay as they are: building them again (tools/build_m1919.py, build_m2hb.py) can lay their textures out anew,
and those textures are shared with the guns on tripods. A mesh is changed only where MODEL still has exactly the old body's. All else stays: guns, frames,
places. It stops if the two bodies have different frames. The shots (.5DS) and hit zones (DM..) need nothing; make the shadow again with tools/own_shadow.py.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h             # noqa: E402


def meshes(model):
    """Each frame's levels, with the materials themselves in place of their numbers."""
    return {f['name']: [(l['distance'], l['unk'], l['vertices'], [(g['faces'], repr(model['materials'][g['material'] - 1]) if g['material'] else None) for g in l['groups']])
                        for l in f['lods']] for f in model['frames'] if f.get('lods')}


def rebodied(model, old, new):
    """`model` with the new body's meshes; the names of the frames that got one, and of those that kept another than the old body's."""
    def still(m):
        return [{k: v for k, v in f.items() if k not in ('lods', 'instance')} for f in m['frames']]
    if still(old) != still(new):
        raise SystemExit('the two bodies differ in more than their meshes')
    has, was, now = meshes(model), meshes(old), meshes(new)
    if was.keys() != now.keys():
        raise SystemExit('the two bodies have different parts: %s' % sorted(was.keys() ^ now.keys()))
    number = {repr(m): i for i, m in reversed(list(enumerate(model['materials'], 1)))}
    source = {f['name']: f for f in new['frames']}
    changed, kept = [], []
    for f in model['frames']:
        name = f['name']
        if name not in was or not f.get('lods') or was[name] == now[name]:
            continue
        if has[name] != was[name]:
            kept.append(name)
            continue
        f['lods'] = []
        for l in source[name]['lods']:
            groups = []
            for g in l['groups']:
                k = g['material'] and number.get(repr(new['materials'][g['material'] - 1]))
                if k is None:
                    model['materials'].append(new['materials'][g['material'] - 1])
                    k = number[repr(model['materials'][-1])] = len(model['materials'])
                groups.append(dict(g, material=k))
            f['lods'].append(dict(l, groups=groups))
        changed.append(name)
    return model, changed, kept


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('model')
    p.add_argument('--old', required=True)
    p.add_argument('--new', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    model, changed, kept = rebodied(h.load(a.model), h.load(a.old), h.load(a.new))
    if not changed:
        raise SystemExit('%s: nothing of the old body in it' % a.model)
    os.makedirs(a.out, exist_ok=True)
    h.save(model, os.path.join(a.out, os.path.basename(a.model)))
    print('%s: %d parts from the new body; not the old body\'s, so kept: %s' % (os.path.basename(a.model), len(changed), ', '.join(kept) or 'none'))


if __name__ == '__main__':
    main()
