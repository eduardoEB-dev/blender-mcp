# Roll the square ledge corner above left medal into a round nose, like the band end at arc 22. Cutter = fillet swept along arc.
# Globals: APPLY. Ledge height from picks hood_ledge_L, same fit as knight_band_ring.py.
import bpy, bmesh, json, math, numpy as np
HERE = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
P_ = json.load(open(HERE + r"\knight_band_restore.json"))['L']; FL = P_['fillet']
PK = json.load(open(HERE + r"\knight_cut_picks.json"))
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u)
R = 8.0; sc = bpy.context.scene
K = bpy.data.objects['Knight_Work']
if K.mode == 'EDIT' and APPLY:
    bpy.context.view_layer.objects.active = K; bpy.ops.object.mode_set(mode='OBJECT')
assert K.mode == 'OBJECT' or not APPLY, 'Knight_Work in Edit mode'
assert len(K.data.vertices) == FL['expect_verts'], ('Knight_Work changed', len(K.data.vertices))
q = np.array(PK['hood_ledge_L']) - c; ar = 8 * np.arctan2(q @ v, q @ u); rr = np.hypot(q @ u, q @ v); tt = q @ n
keep = rr > 8.15; cf = np.polyfit(ar[keep], tt[keep], 3)
sm = lambda x: x * x * (3 - 2 * x)
def top(a): return float(np.polyval(cf, min(max(a, ar.min()), ar.max()))) + P_['ring']['lift'] + FL['over']
def rho(a):
    a0, a1 = FL['arc']; e = min(a - a0, a1 - a); return FL['r'] * sm(min(1.0, max(0.0, e / FL['ramp']))) + 0.05
As = np.arange(FL['arc'][0], FL['arc'][1] + 1e-6, 0.08); NP = 13
bm = bmesh.new(); G = {}
for i, a in enumerate(As):
    th = a / 8.0; dr = (math.cos(th), math.sin(th)); T0 = top(a); r = rho(a)
    prof = [(R - 0.25, T0 - r), (R - 0.25, T0 + 0.5), (R + r, T0 + 0.5)]
    prof += [(R + r - r * math.sin(x), T0 - r + r * math.cos(x)) for x in np.linspace(0, math.pi / 2, NP)]
    for j, (pr, pt) in enumerate(prof):
        G[i, j] = bm.verts.new(c + pr * dr[0] * u + pr * dr[1] * v + pt * n)
M = len(prof)
for i in range(len(As) - 1):
    for j in range(M):
        k = (j + 1) % M; bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, k], G[i, k]))
bm.faces.new([G[0, j] for j in range(M)][::-1]); bm.faces.new([G[len(As) - 1, j] for j in range(M)])
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_fc'); bm.to_mesh(me); bm.free(); fc = bpy.data.objects.new('_fc', me); sc.collection.objects.link(fc)
km = K.data.copy(); km.transform(K.matrix_world); kw = bpy.data.objects.new('_kw', km); sc.collection.objects.link(kw)
n0 = len(km.polygons)
md = kw.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = fc; md.solver = 'MANIFOLD'
res = bpy.data.meshes.new_from_object(kw.evaluated_get(bpy.context.evaluated_depsgraph_get())); kw.modifiers.clear()
print('faces', n0, len(res.polygons)); assert len(res.polygons) != n0, 'boolean no-op'
kw.data = res; bpy.data.meshes.remove(km); bpy.data.objects.remove(fc)
bm = bmesh.new(); bm.from_mesh(res); be = [e for e in bm.edges if len(e.link_faces) != 2]; print('bad edges', len(be), 'verts', len(bm.verts)); bm.free()
assert len(be) <= 1, 'bad mesh'
if APPLY:
    b = K.copy(); b.name = 'Knight_Work_prefilletL'
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    nv = len(res.vertices); res.transform(K.matrix_world.inverted()); K.data = res; res.name = 'Knight_Work_mesh'; bpy.data.objects.remove(kw)
    assert len(K.data.vertices) == nv and K.data.users == 1, 'swap failed'; print('applied', nv)
    bpy.ops.wm.save_mainfile(); print('saved')
else:
    kw.name = '_band_test'
