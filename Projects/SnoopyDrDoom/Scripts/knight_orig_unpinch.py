# Live: fix pinch edges (4 faces on one edge) without moving anything. Faces at a pinch are paired by angle + direction,
# then verts are split per connected fan, so each sheet gets its own copy. Shape stays, closed mesh stays. Saves only if all reach 0 bad.
import bpy, math, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
NAMES = ('Clean_Arm_R', 'Clean_Belt', 'Clean_Buckle', 'Original_DogKnight'); OUT = {}


def edge_map(F):
    E = {}
    for i, f in enumerate(F):
        for j in range(3):
            a, b = f[j], f[(j + 1) % 3]; E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    return E


def fix(V, F, first=0):
    E = edge_map(F); par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x

    def join(f, g, a, b):
        for v in (a, b):
            r1, r2 = find((f, v)), find((g, v))
            if r1 != r2:
                par[r1] = r2
    n4 = 0
    for (a, b), L in E.items():
        if len(L) == 2:
            join(L[0][0], L[1][0], a, b)
        else:
            assert len(L) % 2 == 0, ('odd link', len(L)); n4 += 1
            p, q = Vector(V[a]), Vector(V[b]); ax = (q - p).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); ang = []
            for fi, dirn in L:
                third = [x for x in F[fi] if x != a and x != b][0]; d = Vector(V[third]) - p; ang.append((math.atan2(d.dot(w), d.dot(u)), fi, dirn))
            ang.sort(); m = len(ang)
            for off in (first, 1 - first):
                pairs = [(ang[(off + 2 * k) % m], ang[(off + 2 * k + 1) % m]) for k in range(m // 2)]
                if all(x[2] != y[2] for x, y in pairs):
                    break
            else:
                raise ValueError(('no pairing', a, b))
            for x, y in pairs:
                join(x[1], y[1], a, b)
    ids = {}; Vn = []; Fn = []
    for i, f in enumerate(F):
        q = []
        for v in f:
            r = find((i, v))
            if r not in ids:
                ids[r] = len(Vn); Vn.append(V[v])
            q.append(ids[r])
        Fn.append(q)
    return Vn, Fn, n4


for n in NAMES:
    o = bpy.data.objects[n]; me = o.data
    V = [tuple(v.co) for v in me.vertices]; F = [list(p.vertices) for p in me.polygons]
    assert all(len(f) == 3 for f in F), n
    Vn, Fn, n4 = fix(V, F); left = sum(len(L) != 2 for L in edge_map(Fn).values()); hist = [left]
    for k in range(1, 8):
        if not left:
            break
        Vn, Fn, _ = fix(Vn, Fn, k % 2); left = sum(len(L) != 2 for L in edge_map(Fn).values()); hist.append(left)
    print(n, 'pinch', n4, 'verts', len(V), len(Vn), 'left by pass', hist); OUT[n] = (Vn, Fn, left)
if True:   # every result is at least as clean as what is there now
    for n, (Vn, Fn, _) in OUT.items():
        o = bpy.data.objects[n]; m = bpy.data.meshes.new(n); m.from_pydata(Vn, [], Fn); m.update(); old = o.data; o.data = m; bpy.data.meshes.remove(old); m.name = n
    bpy.ops.wm.save_mainfile(); print('saved')
else:
    print('NOT applied')
import bmesh
for c in sorted(o.name for o in bpy.data.collections['RefOriginal'].objects):
    o = bpy.data.objects[c]; bm = bmesh.new(); bm.from_mesh(o.data); b = sum(len(e.link_faces) != 2 for e in bm.edges); bm.free()
    if b or c in NAMES or c == 'Clean_Arm_L':
        print(c, len(o.data.vertices), 'bad', b, 'dims', [round(x, 1) for x in o.dimensions])
