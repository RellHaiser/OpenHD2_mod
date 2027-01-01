"""bake.py : headless Blender UV-pack, weighted-normal, and Cycles map baker for HD2 weapon scripts.

A weapon script defines `build(level) -> [Part]` and `FRAMES`. This script generates packed UVs,
area-weighted split normals (when `WEIGHTED = True`), Cycles Position/Normal/Part-ID/AO maps
(for `tools/paint.py`), and a frame-grouped `.npz` mesh archive (for `tools/weapon_kit.py`).

Supports 3 or 4 carried world LODs (`WORLD_LODS = 4` packs LOD0 into the top 66% of the atlas).
Game axes: +X right, +Y up, +Z forward (to the muzzle), metres.
The maps hold positions and normals as the script draws them; only the mesh goes through `FRAMES`. A `paint` must not undo that turn.

Usage:
    blender -b --factory-startup -P tools/bake.py -- <gun.py> <out_mesh.npz> <out_maps.npz> <size> world|fpv [--layout MODEL.4ds]

`ALONE = [(parts), ...]` in the gun file: first-person parts whose soft shadows are baked without the rest of the gun.
--layout: for a gun that is finished. The texture's layout is not packed (that comes out differently every time) but read from its model, which must have the
same triangles. Then `paint.py` paints the same picture again, and `hand_maps.py` makes normal and specular maps that fit it.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np

_PDIR = os.path.dirname(os.path.abspath(__file__))
if _PDIR not in sys.path:
    sys.path.insert(0, _PDIR)

a = sys.argv[sys.argv.index("--") + 1 :]
SIZE = int(a[3])
FPV = a[4] == "fpv"
LAYOUT = a[a.index("--layout") + 1] if "--layout" in a else None


class Part:
    def __init__(s, name, v, f):
        s.name, s.v, s.f = name, np.array(v, float), [list(x) for x in f]


def loft(name, rings, cap=(1, 1)):
    n = len(rings[0])
    v = [p for r in rings for p in r]
    f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]
         for i in range(len(rings) - 1) for j in range(n)]
    if cap[0]:
        f.append(list(range(n))[::-1])
    if cap[1]:
        f.append([(len(rings) - 1) * n + j for j in range(n)])
    return Part(name, v, f)


def cyl(name, y, z0, z1, r0, r1=None, n=8, x=0, cap=(1, 1)):
    r1 = r1 or r0
    A = [(j + 0.5) * 2 * math.pi / n for j in range(n)]
    return loft(name, [[(x + r * math.cos(t), y + r * math.sin(t), z) for t in A]
                       for z, r in ((z0, r0), (z1, r1))], cap)


def slab(name, prof, w, x=0, bev=0):
    p = np.array(prof, float)
    c = p.mean(0)

    def ring(X, k):
        q = c + (p - c) * k
        return [(X, yy, zz) for zz, yy in q]

    if bev:
        k = 1 - bev / np.linalg.norm(p - c, axis=1).mean()
        return loft(name, [ring(x - w / 2, k), ring(x - w / 2 + bev, 1), ring(x + w / 2 - bev, 1), ring(x + w / 2, k)])
    return loft(name, [ring(x - w / 2, 1), ring(x + w / 2, 1)])


def box(name, x0, x1, y0, y1, z0, z1):
    return slab(name, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], x1 - x0, (x0 + x1) / 2)


def tube(name, path, r, n=4, closed=False, rx=None):
    P = np.array(path, float)
    m = len(P)
    R = []
    for i in range(m):
        t = (P[(i + 1) % m] - P[i - 1]) if closed or 0 < i < m - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2])
        t /= np.linalg.norm(t)
        u = np.array([1.0, 0, 0])
        u = u - t * (u @ t)
        if np.linalg.norm(u) < 0.2:
            u = np.array([0, 0, 1.0]) - t * t[2]
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        k = 1
        if closed or 0 < i < m - 1:
            d = P[i] - P[i - 1]
            d /= np.linalg.norm(d)
            k = 1 / max(0.5, abs(d @ t))
        R.append([P[i] + u * (rx or r) * math.cos(q) + w * r * k * math.sin(q)
                  for q in [(j + 0.5) * 2 * math.pi / n for j in range(n)]])
    if closed:
        R.append(R[0])
        return loft(name, R, (0, 0))
    return loft(name, R)


G = {k: v for k, v in globals().items()}
G["__file__"] = os.path.abspath(a[0])
exec(compile(open(a[0], encoding="utf-8").read(), a[0], "exec"), G)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 32
sc.view_settings.view_transform = "Raw"

BS = SIZE * 2
names = []
obs = []
mat = bpy.data.materials.new("m")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
O = nt.nodes.new("ShaderNodeOutputMaterial")
E = nt.nodes.new("ShaderNodeEmission")
nt.links.new(E.outputs[0], O.inputs[0])
I = nt.nodes.new("ShaderNodeTexImage")
geo = nt.nodes.new("ShaderNodeNewGeometry")
at = nt.nodes.new("ShaderNodeAttribute")
at.attribute_name = "pid"
ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
ao.inputs["Distance"].default_value = 0.03
ao.samples = 8
bv = nt.nodes.new("ShaderNodeBevel")
bv.samples = 6
bv.inputs["Radius"].default_value = 0.0016
dt = nt.nodes.new("ShaderNodeVectorMath")
dt.operation = "DOT_PRODUCT"
nt.links.new(bv.outputs[0], dt.inputs[0])
nt.links.new(geo.outputs["True Normal"], dt.inputs[1])

_WREG4 = [(0, 0.34, 1, 1), (0, 0, 0.48, 0.33), (0.50, 0, 0.78, 0.33), (0.80, 0, 1, 0.33)]
_WREG3 = [(0, 0.30, 1, 1), (0, 0, 0.60, 0.29), (0.62, 0, 1, 0.29)]
REG = [(0, 0, 1, 1)] if FPV else (G.get("WORLD_REG") or (_WREG4 if G.get("WORLD_LODS", 3) == 4 else _WREG3))
WNS = {}

def texel(me):
    """`TEXEL = {part: factor}` in the weapon script: that part gets a smaller (or larger) share of the texture."""
    Q = G.get("TEXEL")
    if not Q or not FPV:                      # the carried model is seen from all sides
        return
    bpy.ops.object.mode_set(mode="OBJECT")
    U = np.zeros(len(me.loops) * 2, "f4")
    me.uv_layers[0].data.foreach_get("uv", U)
    w = np.ones(len(me.loops))
    for f, q in zip(me.polygons, me.attributes["pid"].data):
        w[f.loop_start : f.loop_start + f.loop_total] = Q.get(names[int(round(q.value))], 1)
    me.uv_layers[0].data.foreach_set("uv", (U.reshape(-1, 2) * w[:, None]).astype("f4").ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")


def unfold(me):
    """Ours: `smart_project` lays the inner wall of a hollow part over the outer one that faces the same way (they hang together round the rim), and both get
    the paint of one. A piece that lies over itself is cut: grown from its largest face over the flattest edges, what would cover it becomes a piece of its own."""
    import heapq
    n = len(me.polygons)
    U = np.zeros(len(me.loops) * 2, "f4")
    me.uv_layers[0].data.foreach_get("uv", U)
    U = U.reshape(-1, 2)
    vi = np.zeros(len(me.loops), "i4")
    me.loops.foreach_get("vertex_index", vi)
    if any(p.loop_total != 3 for p in me.polygons):
        return 0
    lo = np.array([p.loop_start for p in me.polygons])[:, None] + np.arange(3)
    T = U[lo].astype(float)
    no = np.array([p.normal[:] for p in me.polygons])
    ar = np.array([p.area for p in me.polygons])
    d1, d2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    s = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    real = np.abs(s) > 1e-11
    C = np.where(s[:, None, None] < 0, T[:, ::-1], T)                       # all counter-clockwise
    e = np.roll(C, -1, 1) - C
    N = np.stack([e[..., 1], -e[..., 0]], -1) / np.maximum(np.linalg.norm(e, axis=-1), 1e-12)[..., None]      # outward
    own = np.einsum("tij,tij->ti", N, C)
    B0, B1 = C.min(1), C.max(1)
    EPS = 2e-5
    ed = {}
    for t in range(n):
        for i in range(3):
            a_, b_ = lo[t, i], lo[t, (i + 1) % 3]
            q = [(int(vi[x]), round(float(U[x, 0]), 5), round(float(U[x, 1]), 5)) for x in (a_, b_)]
            ed.setdefault(tuple(sorted(q)), []).append(t)
    nb = [[] for _ in range(n)]
    for q in ed.values():
        for a_ in q:
            nb[a_] += [b_ for b_ in q if b_ != a_]
    chart, m, isl, cut = np.full(n, -1), 0, np.full(n, -1), 0
    for t in range(n):                                                       # the pieces as they are now
        if isl[t] < 0:
            isl[t] = t
            st = [t]
            while st:
                for b_ in nb[st.pop()]:
                    if isl[b_] < 0:
                        isl[b_] = t
                        st.append(b_)
    for t in np.argsort(-ar):
        if chart[t] >= 0:
            continue
        on, h, seen = [], [(0.0, int(t))], set()
        while h:
            w, x = heapq.heappop(h)
            if x in seen or chart[x] >= 0:
                continue
            seen.add(x)
            if real[x] and on:
                o = np.array(on)
                o = o[((B0[o] < B1[x] - EPS) & (B1[o] > B0[x] + EPS)).all(1)]
                if len(o):
                    g1 = np.einsum("ij,tkj->tik", N[x], C[o]).min(2) - own[x]            # is there an edge of one with the other wholly outside?
                    g2 = np.einsum("tij,kj->tik", N[o], C[x]).min(2) - own[o]
                    if (np.maximum(g1.max(1), g2.max(1)) < -EPS).any():
                        continue
            chart[x] = m
            if real[x]:
                on.append(x)
            for b_ in nb[x]:
                if chart[b_] < 0 and b_ not in seen:
                    heapq.heappush(h, (w + math.acos(max(-1.0, min(1.0, float(no[x] @ no[b_])))), b_))
        m += 1
    first = {}
    for t in range(n):
        first.setdefault(isl[t], chart[t])
        if chart[t] != first[isl[t]]:
            U[lo[t]] += (2.0 * (chart[t] + 1), 0.0)
            cut += 1
    me.uv_layers[0].data.foreach_set("uv", U.ravel())
    print("UNFOLD %d pieces -> %d, %d faces moved" % (len(first), m, cut), flush=True)
    return cut


def frames_of():
    """The model's frames with the names of their parts; those without a list get what is left."""
    FR = G["FRAMES"]["fpv" if FPV else "world"][1]
    used = set(sum([q for q in FR.values() if q], []))
    return {fr: [names.index(n) for n in names if (n in q if q else n not in used)] for fr, q in FR.items()}


def take_layout(path):
    """Every corner's place in the texture from the finished model: the same triangles in the same order, which their places prove."""
    import hd2_4ds
    model = [f for f in hd2_4ds.load(path)["frames"] if f.get("lods")]
    T0 = G["FRAMES"]["fpv" if FPV else "world"][0]
    for k, ob in enumerate(obs):
        me = ob.data
        me.calc_loop_triangles()
        T = np.array([list(t.loops)[::-1] for t in me.loop_triangles])
        pq = np.zeros(len(me.polygons))
        me.attributes["pid"].data.foreach_get("value", pq)
        tp = np.rint(pq[[t.polygon_index for t in me.loop_triangles]]).astype(int)
        VI = np.zeros(len(me.loops), "i4")
        me.loops.foreach_get("vertex_index", VI)
        X = np.array([q.co[:] for q in me.vertices])[VI][:, [0, 2, 1]]
        X = T0(X, np.tile([0.0, 0.0, 1.0], (len(X), 1)))[0]
        U = np.zeros((len(me.loops), 2), "f4")
        for fr, on in frames_of().items():
            t = T[np.isin(tp, on)]
            if not len(t):
                continue
            found = []
            for f in sorted(model, key=lambda f: f["name"].lower() != fr.lower()):
                if k >= len(f["lods"]):
                    continue
                v = np.frombuffer(f["lods"][k]["vertices"], "<f4").reshape(-1, 8)
                q = np.concatenate([np.frombuffer(g["faces"], "<u2").reshape(-1, 3) for g in f["lods"][k]["groups"]]).astype(int)
                if len(q) != len(t):
                    continue
                P, Q = X[t].reshape(-1, 3), v[q, :3].reshape(-1, 3).astype(float)
                p0, q0 = P.mean(0), Q.mean(0)
                u, s, w = np.linalg.svd((P - p0).T @ (Q - q0))       # a frame has its own origin, a slide's is turned, carried models are 4% larger
                sign = np.array([1, 1, np.sign(np.linalg.det(u @ w))])
                off = np.abs((P - p0) @ (u * sign @ w) * (s * sign).sum() / ((P - p0) ** 2).sum() - (Q - q0)).max()
                found.append((off, f["name"]))
                if off < 2e-5:
                    U[t] = v[q, 6:] * [1, -1] + [0, 1]
                    break
            else:
                sys.exit("%s: no frame with the triangles of %s, level %d (%d). The nearest: %s" % (path, fr, k, len(t), sorted(found)[:3]))
        me.uv_layers[0].data.foreach_set("uv", U.ravel())
    print("LAYOUT of", os.path.basename(path), flush=True)


for k in range(len(REG)):
    V, F, pid = [], [], []
    for p in G["build"](-1 if FPV else k):
        if p.name not in names:
            names.append(p.name)
        F += [[i + len(V) for i in f] for f in p.f]
        pid += [names.index(p.name)] * len(p.f)
        V += [(q[0], q[2], q[1]) for q in p.v]
    me = bpy.data.meshes.new("l%d" % k)
    me.from_pydata(V, [], F)
    at_ = me.attributes.new("pid", "FLOAT", "FACE")
    at_.data.foreach_set("value", [float(x) for x in pid])
    me.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4 or G.get("WEIGHTED")])
    bm.to_mesh(me)
    bm.free()

    ob = bpy.data.objects.new("l%d" % k, me)
    sc.collection.objects.link(ob)
    me.uv_layers.new(name="UV")
    bpy.context.view_layer.objects.active = ob
    for o in bpy.data.objects:
        o.select_set(o is ob)
    flat = np.isin(
        [int(round(x.value)) for x in me.attributes["pid"].data],
        [i for i, n_ in enumerate(names) if n_ in G.get("FLAT", ())],
    )
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    me.polygons.foreach_set("select", ~flat)
    me.update()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(G.get("UVANGLE", 50)), island_margin=G.get("UVMARGIN", 0.004))
    if G.get("WEIGHTED") and not LAYOUT:
        bpy.ops.object.mode_set(mode="OBJECT")
        unfold(me)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        texel(me)
        bpy.ops.uv.pack_islands(
            rotate=True, rotate_method="ANY", shape_method="CONCAVE",
            margin_method=G.get("UVPACK", "FRACTION"), margin=G.get("UVMARGIN", 0.004),
        )
    bpy.ops.object.mode_set(mode="OBJECT")

    g = REG[k]
    U = np.zeros(len(me.loops) * 2, "f4")
    me.uv_layers[0].data.foreach_get("uv", U)
    U = U.reshape(-1, 2) * [g[2] - g[0], g[3] - g[1]] + [g[0], g[1]]
    if flat.any():
        U *= 0.965
        li = np.concatenate([np.arange(p.loop_start, p.loop_start + p.loop_total) for p, q in zip(me.polygons, flat) if q])
        vi = np.zeros(len(me.loops), "i4")
        me.loops.foreach_get("vertex_index", vi)
        U[li] = 0.985 + 0.004 * np.c_[(vi[li] % 3) - 1, (vi[li] // 3 % 3) - 1]
    me.uv_layers[0].data.foreach_set("uv", U.astype("f4").ravel())
    obs.append(ob)

    if G.get("WEIGHTED"):
        import sculta as SC
        WN = SC.normals(
            np.array([q.co[:] for q in me.vertices]),
            np.array([p.vertices[:] for p in me.polygons]),
        ).reshape(-1, 3)
        for part, deg in G.get("CREASE", {}).items():                    # ours: edges of these parts are sharp from fewer degrees on (a nut's flats)
            pq = np.zeros(len(me.polygons))
            me.attributes["pid"].data.foreach_get("value", pq)
            on = np.flatnonzero(pq.astype(int) == names.index(part)) if part in names else []
            if len(on):
                fc = np.array([p.vertices[:] for p in me.polygons])
                WN.reshape(-1, 3, 3)[on] = SC.normals(np.array([q.co[:] for q in me.vertices]), fc[on], deg)
        me.normals_split_custom_set([tuple(q) for q in WN])
        ob["wn"] = 1
        WNS[k] = WN

if LAYOUT:
    take_layout(LAYOUT)


def bake(sock, kind="EMIT", n=1, obs=obs):
    sc.cycles.samples = n
    im = bpy.data.images.new("b", BS, BS, float_buffer=True, alpha=True, is_data=True)
    im.generated_color = (0, 0, 0, 0)
    I.image = im
    nt.nodes.active = I
    for l in list(E.inputs[0].links):
        nt.links.remove(l)
    nt.links.new(sock, E.inputs[0])
    for k, ob in enumerate(obs):
        for o in obs:
            o.select_set(o is ob)
            o.hide_render = o is not ob
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type=kind, use_clear=k == 0, margin=0)
    x = np.zeros(BS * BS * 4, "f4")
    im.pixels.foreach_get(x)
    return x.reshape(BS, BS, 4)[::-1]


pos = bake(geo.outputs["Position"])[..., [0, 2, 1]]
nrm = bake(geo.outputs["Normal"])[..., [0, 2, 1]]
# Covered is what has a normal: the alpha is 1 everywhere, as Blender (4.1) clears the image to opaque black.
mask = np.linalg.norm(nrm, axis=-1) > 0.5
ids = np.rint(bake(at.outputs["Fac"])[..., 0]).astype(int)
AO = bake(ao.outputs["AO"], n=5)[..., 0]
for group in G.get("ALONE", ()) if FPV else ():
    # Parts that turn or slide and show other sides then (a revolver's cylinder): no shadow of the gun round them, only their own
    own = obs[0].copy()
    own.data = obs[0].data.copy()
    sc.collection.objects.link(own)
    bm = bmesh.new()
    bm.from_mesh(own.data)
    pid_ = bm.faces.layers.float["pid"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[int(round(f[pid_]))] not in group], context="FACES")
    bm.to_mesh(own.data)
    bm.free()
    obs[0].hide_render = True
    obs[0].select_set(False)
    alone = bake(ao.outputs["AO"], n=5, obs=[own])[..., 0]
    bpy.data.objects.remove(own)
    k = mask & np.isin(ids, [names.index(n_) for n_ in group])
    AO[k] = alone[k]
edge = np.zeros(mask.shape, "f4") if G.get("WEIGHTED") else np.clip((1 - bake(dt.outputs["Value"], n=5)[..., 0]) * 4, 0, 1)
print("BAKED cover %.2f" % mask.mean())
np.savez(
    a[2],
    pos=pos[mask].astype("f4"),
    nrm=nrm[mask].astype("f4"),
    ids=ids[mask].astype("i2"),
    AO=AO[mask].astype("f4"),
    edge=edge[mask].astype("f4"),
    mask=mask,
    names=np.array(names),
)

R = {"names": np.array(names)}
for k, ob in enumerate(obs):
    me = ob.data
    W_ = G.get("WEIGHTED")
    if not W_:
        me.set_sharp_from_angle(angle=math.radians(50))
    me.calc_loop_triangles()
    L = len(me.loops)
    N = WNS[k] if W_ else np.array([c.vector[:] for c in me.corner_normals])
    U = np.zeros(L * 2, "f4")
    me.uv_layers[0].data.foreach_get("uv", U)
    U = U.reshape(-1, 2)
    VI = np.zeros(L, "i4")
    me.loops.foreach_get("vertex_index", VI)
    X = np.array([q.co[:] for q in me.vertices])[VI]
    A = np.c_[X[:, [0, 2, 1]], N[:, [0, 2, 1]], U[:, 0], 1 - U[:, 1]]
    pd = np.zeros(len(me.polygons))
    me.attributes["pid"].data.foreach_get("value", pd)
    T = np.array([list(t.loops)[::-1] for t in me.loop_triangles])
    tp = pd[[t.polygon_index for t in me.loop_triangles]].astype(int)
    T0 = G["FRAMES"]["fpv" if FPV else "world"][0]
    A[:, :3], A[:, 3:6] = T0(A[:, :3], A[:, 3:6])
    for fr, on in frames_of().items():
        t = T[np.isin(tp, on)]
        if not len(t):
            continue
        u, iv = np.unique(t, return_inverse=True)
        B = A[u]
        _, ix, i2 = np.unique(np.round(B, 5), axis=0, return_index=True, return_inverse=True)
        R["v|%s|%d" % (fr, k)] = B[ix]
        R["f|%s|%d" % (fr, k)] = i2.reshape(-1)[iv.reshape(-1)].reshape(-1, 3)
        print("LOD", k, fr, len(ix), "v", len(t), "t")
np.savez(a[1], **R)
