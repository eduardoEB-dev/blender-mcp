# Cape's rolled edge carried over the left medal top: round nose swept along arc, thins out to the right, bottom stays above medal rim.
# Section at arc a (r,t in medal frame): round nose facing the medal, tail runs out and sinks under the rim line. Globals: APPLY, EXPECT.
import bpy, bmesh, json, math, numpy as np
HERE = r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
P_ = json.load(open(HERE + r"\knight_band_restore.json"))['L']; ED = P_['edge']
PK = json.load(open(HERE + r"\knight_cut_picks.json"))
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u); sc = bpy.context.scene
K = bpy.data.objects['Knight_Work']; ML = bpy.data.objects['Medal_L']
if K.mode == 'EDIT' and APPLY:
    bpy.context.view_layer.objects.active = K; bpy.ops.object.mode_set(mode='OBJECT')
assert K.mode == 'OBJECT' or not APPLY, 'Knight_Work in Edit mode'
assert len(K.data.vertices) == EXPECT, ('Knight_Work changed', len(K.data.vertices))
def art(P):
    q = np.array(P) - c; return 8 * np.arctan2(q @ v, q @ u), np.hypot(q @ u, q @ v), q @ n
a1, r1, t1 = art(PK['clean_line_L']); a2, r2, t2 = art(PK['hood_ledge_L']); m = (r2 > 8.15) & (a2 < a1.min() - 0.3)
A_ = np.r_[a1, a2[m]]; T_ = np.r_[t1, t2[m]]; ct = np.polyfit(A_, T_, 4)
def rim_t(a): return float(np.polyval(ct, min(max(a, A_.min()), A_.max())))
def key(name, a):
    K_ = sorted(ED[name]); xs = [q[0] for q in K_]; ys = [q[1] for q in K_]
    # smooth: interpolate, then soften with a small moving average
    return float(np.mean([np.interp(a + d, xs, ys) for d in np.linspace(-0.6, 0.6, 13)]))
# real surface behind the edge, so the tail fades into it
from mathutils import Vector
from mathutils.bvhtree import BVHTree
_b = bmesh.new(); _m = K.data.copy(); _m.transform(K.matrix_world); _b.from_mesh(_m); _bvh = BVHTree.FromBMesh(_b)
def surf_t(a, r):
    th = a / 8; p = c + r * math.cos(th) * u + r * math.sin(th) * v; t0 = rim_t(a) + 1.3
    h = _bvh.ray_cast(Vector(p + t0 * n), Vector(-n), 4.0)
    return None if h[0] is None else float(np.dot(np.array(h[0]) - c, n))
_ta = np.arange(ED['arc'][0] - 1, ED['arc'][1] + 1.01, 0.2)
_tv = []
for a_ in _ta:
    x = surf_t(a_, ED['tail_r']); _tv.append(rim_t(a_) - 0.1 if x is None or a_ < ED['tail_from'] else x)
_tv = np.convolve(np.pad(_tv, 6, mode='edge'), np.ones(13) / 13, mode='valid'); print('tail t', np.round(_tv[::10], 2))
_b.free(); bpy.data.meshes.remove(_m)
As = np.arange(ED['arc'][0], ED['arc'][1] + 1e-6, 0.08); NOSE = 15; TAIL = 7
def section(a):
    rho, tip, bot = key('rho', a), key('tip', a), key('bottom', a)
    rc, tc = tip + rho, bot + rho; rE = ED['tail_r'] + 0.15; tE = float(np.interp(a, _ta, _tv)) - 0.06
    pts = [(rc - rho * math.sin(x), tc + rho * math.cos(x)) for x in np.linspace(0, math.pi, NOSE)]   # top, tip, bottom
    pts.append((rE, min(tE, tc - rho) - 1.2))
    for i in range(TAIL):
        s = i / (TAIL - 1); x = s * s * (3 - 2 * s)
        pts.append((rE + (rc - rE) * (s + 0.0) * 0.999 + 0.0, tE + (tc + rho - tE) * x))
    return pts[:-1]
S0 = section(As[0]); M_ = len(S0); bm = bmesh.new(); G = {}
gap = 9.0; mv = np.array([list(ML.matrix_world @ q.co) for q in ML.data.vertices]) - c; mu, mw, mt = mv @ u, mv @ v, mv @ n
for i, a in enumerate(As):
    th = a / 8; d = (math.cos(th), math.sin(th))
    for j, (pr, pt) in enumerate(section(a)):
        G[i, j] = bm.verts.new(c + pr * d[0] * u + pr * d[1] * v + pt * n)
        if i % 6 == 0 and j < NOSE and pr < 8:
            mm = np.hypot(mu - pr * d[0], mw - pr * d[1]) < 0.2
            if mm.any(): gap = min(gap, pt - mt[mm].max())
print('min gap edge to medal', round(gap, 3)); assert gap > 0.1, 'edge hits medal'
for i in range(len(As) - 1):
    for j in range(M_):
        k = (j + 1) % M_; bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, k], G[i, k]))
bm.faces.new([G[0, j] for j in range(M_)][::-1]); bm.faces.new([G[len(As) - 1, j] for j in range(M_)])
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_ed'); bm.to_mesh(me); bm.free(); ed = bpy.data.objects.new('_ed', me); sc.collection.objects.link(ed)
km = K.data.copy(); km.transform(K.matrix_world); kw = bpy.data.objects.new('_kw', km); sc.collection.objects.link(kw); n0 = len(km.polygons)
md = kw.modifiers.new('b', 'BOOLEAN'); md.operation = 'UNION'; md.object = ed; md.solver = 'MANIFOLD'
res = bpy.data.meshes.new_from_object(kw.evaluated_get(bpy.context.evaluated_depsgraph_get())); kw.modifiers.clear()
print('faces', n0, len(res.polygons)); assert len(res.polygons) != n0, 'boolean no-op'
kw.data = res; bpy.data.meshes.remove(km); bpy.data.objects.remove(ed)
bm = bmesh.new(); bm.from_mesh(res); be = sum(len(e.link_faces) != 2 for e in bm.edges); print('bad edges', be, 'verts', len(bm.verts)); bm.free(); assert be == 0, 'bad mesh'
if APPLY:
    b = K.copy(); b.name = 'Knight_Work_preedgeL'
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    nv = len(res.vertices); res.transform(K.matrix_world.inverted()); K.data = res; res.name = 'Knight_Work_mesh'; bpy.data.objects.remove(kw)
    assert len(K.data.vertices) == nv, 'swap failed'; print('applied', nv); bpy.ops.wm.save_mainfile(); print('saved')
else:
    kw.name = '_band_test'
