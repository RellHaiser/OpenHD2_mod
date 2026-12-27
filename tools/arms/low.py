"""low.py : in Blender: the high arm reduced to a game mesh and unwrapped (back and palm, seam along the edges of the hand and fingers).
blender -b --factory-startup -P low.py -- work/hand_high.npz work/low_<name>.npz x_from triangles"""
import sys
import bpy, bmesh
import numpy as np
src, out, x0, n = sys.argv[sys.argv.index('--') + 1:]
x0, n = float(x0), int(n)
z = np.load(src)
P, T = z['P'], z['T']
T = T[(P[T][:, :, 0] > x0 - 3).all(1)]
u = np.unique(T)
k = np.full(len(P), -1)
k[u] = np.arange(len(u))
P, T = P[u], k[T]
me = bpy.data.meshes.new('a')
me.from_pydata((P * 1e-2).tolist(), [], T.tolist())
ob = bpy.data.objects.new('a', me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
# keep more triangles where it shows: nails, fingertips; fewer on the forearm
g = ob.vertex_groups.new(name='w')
W = np.load(src)['K'][u] if 'K' in z.files else np.ones(len(P))
for i, w in enumerate(W):
    g.add([i], float(w), 'REPLACE')
m = ob.modifiers.new('d', 'DECIMATE')
m.ratio = n / len(T)
m.vertex_group = 'w'
m.vertex_group_factor = 1.0
m.invert_vertex_group = True
bpy.ops.object.modifier_apply(modifier='d')
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x0 * 1e-2, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-3)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.verts.ensure_lookup_table()
# which side a face belongs to: the high file's field D (> 0 = back of the hand), read at the nearest high point
from mathutils import kdtree
kd = kdtree.KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p * 1e-2, i)
kd.balance()
D = z['D'][u]
side = {f: bool(sum(D[kd.find(v.co)[1]] for v in f.verts) > 0) for f in bm.faces}
for _ in range(4):                                                              # no single faces of the other side
    side = {f: (lambda q: side[f] if sum(q) * 2 == len(q) or len(q) < 3 else sum(q) + side[f] >= 2)([side[h] for e in f.edges for h in e.link_faces if h is not f]) for f in bm.faces}
def parts(k):
    left, o = {f for f in bm.faces if side[f] == k}, []
    while left:
        q, g = [left.pop()], []
        while q:
            f = q.pop()
            g.append(f)
            for e in f.edges:
                for h in e.link_faces:
                    if h in left:
                        left.discard(h), q.append(h)
        o.append(g)
    return sorted(o, key=len, reverse=True)


for _ in range(3):                                                              # one piece for the back, one for the palm
    for k in (True, False):
        for g in parts(k)[1:]:
            for f in g:
                side[f] = not k
print('pieces', [len(g) for g in parts(True)], [len(g) for g in parts(False)])
uv = bm.loops.layers.uv.new('u')
for e in bm.edges:
    f = e.link_faces
    e.seam = bool(len(f) == 2 and side[f[0]] != side[f[1]])
bm.to_mesh(me)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', margin=.004) if 'MINIMUM_STRETCH' in [i.identifier for i in bpy.ops.uv.unwrap.get_rna_type().properties['method'].enum_items] else bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004)
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=.006, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
me.calc_loop_triangles()
V = np.array([v.co for v in me.vertices]) * 1e2
L = np.array([l.vertex_index for l in me.loops])
U = np.array([d.uv for d in me.uv_layers.active.data])
F = np.array([t.loops for t in me.loop_triangles])
key, idx, I = {}, [], []
for a in range(len(L)):
    q = (L[a], round(float(U[a][0]), 5), round(float(U[a][1]), 5))
    if q not in key:
        key[q] = len(I)
        I.append((L[a], U[a][0], 1 - U[a][1]))
    idx.append(key[q])
I = np.array(I)
F = np.array(idx)[F]
np.savez(out, P=V[I[:, 0].astype(int)], uv=I[:, 1:], F=F, weld=I[:, 0].astype(int))
isl = len(set())
print('LOW', len(V), 'points,', len(I), 'with seams,', len(F), 'triangles; uv', I[:, 1:].min(0).round(3), I[:, 1:].max(0).round(3))
