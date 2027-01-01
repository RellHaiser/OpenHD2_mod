"""Unit signs of the Second World War as masks for the vehicles' paint scripts, drawn from descriptions and photographs.

They are historical markings on historical vehicles: only where a reference shows them, in the size and place it shows. u to the right and v up, as the one who looks at the vehicle
sees them, in metres from the sign's middle.
"""
import numpy as np

from surf import ss

CROWN = np.array((0.0, 0.33))
# the leaves from the crown to (tip, by way of), and half their width; all against the sign's height
LEAVES = (((-0.43, 0.27), (-0.21, 0.56), 0.036), ((-0.41, 0.13), (-0.20, 0.41), 0.034), ((0.45, 0.30), (0.24, 0.58), 0.036), ((0.43, 0.15), (0.24, 0.42), 0.034), ((-0.17, 0.49), (-0.05, 0.50), 0.028),
          ((-0.16, 0.10), (-0.10, 0.33), 0.026), ((0.24, 0.10), (0.15, 0.33), 0.028))
ARM = 0.155                                              # half the side of the square the swastika fills


def africa_corps(u, v, high):
    """The sign of the German Africa Corps, a palm with the swastika across its trunk, `high` metres from top to bottom: 0 to 1, with a brush's soft edge."""
    shape = np.shape(u)
    u, v = np.ravel(u) / high, np.ravel(v) / high
    out = np.zeros(len(u))
    near = np.flatnonzero((np.abs(u) < 0.55) & (np.abs(v) < 0.56))
    if not len(near):
        return out.reshape(shape)
    a, b = u[near], v[near]
    edge = np.full(len(near), -1.0)                      # how deep inside the sign
    put = lambda e: np.maximum(edge, e)                  # noqa: E731
    t = np.linspace(0, 1, 40)[:, None]
    for tip, by, half in LEAVES:
        line = (1 - t) ** 2 * CROWN + 2 * t * (1 - t) * np.array(by) + t ** 2 * np.array(tip)
        e = np.hypot(a[:, None] - line[:, 0], b[:, None] - line[:, 1])
        i = e.argmin(1)
        s = t[i, 0]
        wide = half * np.sin(np.pi * np.clip(0.12 + 0.86 * s, 0, 1)) ** 0.7
        below = b < line[i, 1]
        wide = wide * np.where(below, 1.15 - 0.55 * ((s * 7) % 1), 0.80)      # (its lower edge is ragged)
        edge = put(wide - e.min(1))
    edge = put(np.minimum.reduce([0.024 - np.abs(a), b + 0.44, 0.34 - b, np.abs(b + 0.075) - 0.232]))      # the trunk, with the gap a stencil leaves
    edge = put(np.minimum(0.030 - np.abs(b + 0.455 - 0.35 * np.abs(a) ** 1.3), 0.110 - np.abs(a)))   # the ground it stands on
    # the swastika stands on a corner, its arms bent clockwise
    c = b + 0.075
    p, q = (a + c) * np.sqrt(0.5), (c - a) * np.sqrt(0.5)
    w = ARM / 5
    full = np.minimum(ARM - np.abs(p), ARM - np.abs(q))
    for _ in range(4):
        arm = np.minimum(w - np.abs(p), q + w)                                              # out from the middle
        hook = np.minimum(q - (ARM - 2 * w), p + w)                                          # and to the right at its end
        edge = put(np.minimum(full, np.maximum(arm, hook)))
        p, q = q, -p
    out[near] = ss(-0.006, 0.008, edge)
    return out.reshape(shape)


def panzer_15(u, v, high):
    """The sign of the 15th Panzer Division: a triangle with an upright through it and a bar across."""
    u, v = u / high, v / high
    line = 0.064                                         # (half a stroke: thick, as the sign is small)
    e = np.maximum(-(v + 0.18), 0.880 * np.abs(u) + 0.475 * (v - 0.50))                       # how far outside the triangle
    out = np.maximum(ss(line + 0.02, line - 0.02, np.abs(e + line)) * (e < line), ss(line + 0.02, line - 0.02, np.abs(u)) * (np.abs(v) < 0.5))
    return out


def strokes(u, v, half, *lines):
    """Brush strokes between points, `half` a stroke's width: 0 to 1."""
    e = np.full(np.shape(u), 9.0)
    for (a, b), (c, d) in lines:
        t = np.clip(((u - a) * (c - a) + (v - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
        e = np.minimum(e, np.hypot(u - a - t * (c - a), v - b - t * (d - b)))
    return ss(half * 1.55, half * 0.45, e)                     # (as wide as a texel or so: a harder edge comes out jagged)


def panzer_3(u, v, high):
    """The sign of the 3rd Panzer Division: a Y upside down, two short uprights at its upper right. Yellow."""
    u, v = u / high + 0.10, v / high
    return strokes(u, v, 0.050, ((0, 0.45), (0, -0.02)), ((0, -0.02), (-0.36, -0.45)), ((0, -0.02), (0.36, -0.45)), ((0.24, 0.45), (0.24, 0.10)), ((0.46, 0.45), (0.46, 0.10)))


def panzer_regiment(u, v, wide):
    """The tactical sign of a tank unit: a leaning rhomboid."""
    u, v = u / wide, v / wide
    corners = ((-0.50, -0.25), (0.28, -0.25), (0.50, 0.25), (-0.28, 0.25))
    return strokes(u, v, 0.045, *zip(corners, corners[1:] + corners[:1]))


def artillery(u, v, high):
    """The tactical sign of motorised artillery as the Kuebelwagen in the Australian War Memorial has it: a bar with its ends bent down over two uprights."""
    u, v = u / high, v / high
    return strokes(u, v, 0.048, ((-0.42, 0.45), (0.42, 0.45)), ((-0.42, 0.45), (-0.42, 0.28)), ((0.42, 0.45), (0.42, 0.28)), ((-0.10, 0.45), (-0.10, -0.45)), ((0.10, 0.45), (0.10, -0.45)))


def dabbed(u, v, wide, high, noise):
    """A patch of another paint under a sign, with a brushed or sprayed edge: 0 to 1. `noise`: 0 to 1 at each place."""
    return ss(1.06, 0.90, np.hypot(u / (wide / 2), v / (high / 2)) + 0.22 * (noise - 0.5))
