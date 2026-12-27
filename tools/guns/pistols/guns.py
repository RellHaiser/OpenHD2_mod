"""guns.py : what belongs to each gun made from photos: places of its moving parts, sight points, magazine angle (pixels of its photo)."""
import numpy as np
from pistol4ds import R0, OLD, U, rel, make_fpv, make_clips, make_world, world_move
import os
N = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'pis_')                                                          # the pistols' shapes and textures since 12-27 (tools/guns/pistols/pistols.py)


class Px:
    """Photo pixels -> the gun's own axes (metres), tilted like the model."""
    def __init__(s, x0, y0, k, sx, tilt): s.a = (x0, y0, k, sx, np.radians(tilt))
    def __call__(s, px, py, x=0.): x0, y0, k, sx, t = s.a; z, y = (px - x0) * k * sx, (y0 - py) * k; return np.array((x, z * np.sin(t) + y * np.cos(t), z * np.cos(t) - y * np.sin(t)))


def turn(deg): c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


# file, short name in clips, pixels, places (gunlock, hammer, cock, pojistka), rear / front sight tops, muzzle, port, degrees between our and the Colt's magazine, hand to magazine floor, share of the hammer's turn (None = drawn cocked)
GUNS = {'hp35': dict(clip='#FPVHipw', px=Px(411, 272, .200 / 749 * 1.04, 1, -1.34), gunlock=(411, 60), hammer=(92, 118), cock=(311, 170), pojistka=(100, 118), rear=(134, 8), front=(729, 9), muzzle=(766, 54), port=(370, 45), well=-5.4, floor=(110, 485), share=None),
        'p38': dict(clip='#FPVWp38', px=Px(650, 428, .216 / 1092 * 1.04, -1, -1.79), gunlock=(650, 150), hammer=(1112, 196), cock=(718, 285), pojistka=(836, 262), rear=(1057, 73), front=(146, 70), muzzle=(88, 146), port=(640, 120), well=-4.9, floor=(1005, 750), share=.80),
        'b34': dict(clip='#FPVBe34', px=Px(498, 516, .152 / 992 * 1.04, -1, -1.34), gunlock=(498, 180), hammer=(1012, 236), cock=(640, 322), pojistka=(660, 268), rear=(930, 95), front=(215, 103), muzzle=(112, 182), port=(560, 160), well=-8., floor=(905, 830), share=.75),
        'm35a': dict(clip='#FPVMl35', px=Px(480, 388, .189 / 809 * 1.04, -1, -1.34), gunlock=(480, 172), hammer=(818, 236), cock=(576, 266), pojistka=(531, 223), rear=(795, 116), front=(139, 127.5), muzzle=(101, 172), port=(480, 150), well=-3.4, floor=(795, 632), share=.85)}
TOK_FLOOR = np.array((0, -.0605, -.0825))                                                                   # where the clips' left hand holds the magazine's lower end


def models(out, g, tex=None):
    d = GUNS[g]; p = d['px']; name = 'w_' + g; places = {k: p(*d[k]) for k in ('gunlock', 'hammer', 'cock', 'pojistka')}; T = tex or name.upper()
    down = rel(U + OLD + 'Idle1')[0]['hammer'][:3, :3] if d['share'] is None else turn(2 * d['share']); dm = dict(blsdum=p(*d['muzzle']), flash=p(*d['muzzle']) + (0, 0, .012), shdum=p(*d['port'], .004), cardum=p(*d['port'], .004))
    n = make_fpv(out, name, N + g + '_fpv.npz', T + 'FPV.BMP', places, dm, down); b = p(*d['floor']) - TOK_FLOOR
    ev = make_clips(out, d['clip'], places, d['well'], (p(*d['rear']), p(*d['front'])), hammer=d['share'] or 1., bottom=b); return n, len(ev), b


def carried(out, g):
    d = GUNS[g]; p = d['px']; return make_world(out, 'w_' + g, N + g + '_world.npz', 'W_%s.BMP' % g.upper(), world_move(), dict(blsdum=p(*d['muzzle']), cardum=p(*d['port'], .004), shdum=p(*d['port'], .004)), (25., 144., 625., 0.))


if __name__ == '__main__':
    import sys
    for g in sys.argv[2:]: print(g, 'triangles, clips, magazine floor off:', models(sys.argv[1], g))
