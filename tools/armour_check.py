"""Shoots at a vehicle's hit zones by the game's rules, and prints how many hits destroy it from the front, the side and the rear.

    python tools/armour_check.py DMla_x.4ds [DMla_other.4ds ...]

The rules are those of OpenHD2_game's src/game/car_parts.cpp (S_CarParts::Hit). A hit meets the first zone that faces it, loses what the zone's material absorbs,
and takes the rest off that zone's health; below 0 the vehicle is destroyed. A shell's direct hit has its "explosion_damage" (items.toml), a bullet its "damage",
less with the distance. Not in it: the blast (which goes to the zone whose frame is nearest) and the difficulty, which can multiply the player's shells.
"""
import argparse
import os
import re
import statistics
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h                     # noqa: E402
import vehicle_check                    # noqa: E402

ABSORBS = {11: 50, 12: 150, 13: 300, 14: 450, 15: 800, 16: 1750, 17: 3500}     # by the material of the game's hdmaterials.def
SHOTS = {'rifle': 450, 'machine gun, light': 480, 'machine gun, heavy': 750, '2 cm shell': 1400, '3.7 cm shell': 2200, '5 cm shell': 3250, '7.5 cm shell': 3600}
FROM = {'front': ((3, 1.9, 40), (0, 1.2, 1.4)), 'side': ((40, 1.9, 3), (0.8, 1.2, -0.3)), 'rear': ((3, 1.9, -40), (0, 1.2, -2.0))}
NEVER = 200


class Target:
    def __init__(self, path):
        model = h.load(path)
        faults = vehicle_check.VehicleChecker.refused(model)
        if faults:
            sys.exit('%s: %s. The game does not load this file, and nothing can destroy the vehicle' % (os.path.basename(path), faults[0]))
        frames = model['frames']
        self.zones, triangles, self.zone = [], [], []
        for f, (axes, at) in zip(frames, vehicle_check.VehicleChecker.matrices(frames)):
            if not f.get('lods') or f['name'].upper().startswith('EXPL'):
                continue
            number = lambda key: (lambda m: int(m[1]) if m else None)(re.search(key + r'(\d+)', f['params']))       # noqa: E731, B023
            self.zones.append((number('HP'), ABSORBS.get(number('matid'), 0)))
            P = np.frombuffer(f['lods'][0]['vertices'], '<f4').reshape(-1, 8)[:, :3] @ np.array(axes) + np.array(at)
            for g in f['lods'][0]['groups']:
                t = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
                triangles.append(P[t])
                self.zone += [len(self.zones) - 1] * len(t)
        T = np.concatenate(triangles)
        self.a, self.e1, self.e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]

    def met(self, eye, way):
        """The first zone on the way whose face looks at the shooter."""
        p = np.cross(way, self.e2)
        det = (self.e1 * p).sum(1)
        ok = det > 1e-9
        det = np.where(ok, det, 1)
        s = eye - self.a
        u, q = (s * p).sum(1) / det, np.cross(s, self.e1)
        v, t = q @ way / det, (self.e2 * q).sum(1) / det
        ok &= (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        return self.zone[int(np.argmin(np.where(ok, t, np.inf)))] if ok.any() else None

    def hits(self, damage, side, chance, spread=0.35):
        """How many shots until it is destroyed."""
        eye, aim = (np.array(p, float) for p in FROM[side])
        health = [z[0] for z in self.zones]
        for k in range(1, NEVER + 1):
            way = aim + chance.normal(0, spread, 3) - eye
            z = self.met(eye, way / np.linalg.norm(way))
            if z is None or health[z] is None or damage <= self.zones[z][1]:
                continue
            health[z] -= damage - self.zones[z][1]
            if health[z] < 0:
                return k
        return NEVER


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('models', nargs='+')
    p.add_argument('--tries', type=int, default=30)
    a = p.parse_args()
    for path in a.models:
        t = Target(path)
        print('%s: hits until it is destroyed, usually (at most)' % os.path.basename(path))
        for name, damage in SHOTS.items():
            line = []
            for side in FROM:
                chance = np.random.default_rng(0)
                k = [t.hits(damage, side, chance) for _ in range(a.tries)]
                line.append('%s %s' % (side, 'never' if min(k) == NEVER else '%d (%s)' % (statistics.median(k), max(k) if max(k) < NEVER else 'never')))
            print('  %-20s %5d  %s' % (name, damage, ', '.join(line)))


if __name__ == '__main__':
    main()
