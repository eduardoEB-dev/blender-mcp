# Clean start under user's line above left medal: one straight surface from the line down to seat edge r 8, removes ledge, fillet, fins.
# Swept cutter, profile from seat edge to line. Line = picks clean_line_L joined to hood_ledge_L for the rest of the arc. Globals: APPLY.
import bpy, bmesh, json, math, numpy as np
HERE = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
P_ = json.load(open(HERE + r"\knight_band_restore.json"))['L']; CL = P_['clean']
PK = json.load(open(HERE + r"\knight_cut_picks.json"))
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u)
R = 8.0; FLOOR = -4.2; sc = bpy.context.scene
K = bpy.data.objects['Knight_Work']
if K.mode == 'EDIT' and APPLY:
    bpy.context.view_layer.objects.active = K; bpy.ops.object.mode_set(mode='OBJECT')
assert K.mode == 'OBJECT' or not APPLY, 'Knight_Work in Edit mode'
assert len(K.data.vertices) == CL['expect_verts'], ('Knight_Work changed', len(K.data.vertices))
def art(P):
    q = np.array(P) - c; return 8 * np.arctan2(q @ v, q @ u), np.hypot(q @ u, q @ v), q @ n
a1, r1, t1 = art(PK['clean_line_L']); a2, r2, t2 = art(PK['hood_ledge_L'])
m = (r2 > 8.15) & (a2 < a1.min() - 0.3)
A = np.r_[a1, a2[m]]; Tt = np.r_[t1, t2[m]]
ct = np.polyfit(A, Tt, 4); cr = np.polyfit(a1, r1, 1); print('line r', r1.min(), r1.max(), 't fit rms', float((Tt - np.polyval(ct, A)).std()), 'arc', float(a1.min()), float(a1.max()))
sm = lambda x: x * x * (3 - 2 * x)
E0, E1 = CL['arc']; aL = float(a1.max())
def rL(a):
    r0 = float(np.polyval(cr, min(max(a, a1.min()), aL)))
    e = min(1.0, max(0.0, (a - E0) / 0.8)) * min(1.0, max(0.0, (E1 - a) / (E1 - aL)))
    return R + 0.02 + (r0 - R - 0.02) * sm(e)
def tL(a): return float(np.polyval(ct, min(max(a, A.min()), A.max())))
As = np.arange(E0, E1 + 1e-6, 0.08)
bm = bmesh.new(); G = {}
for i, a in enumerate(As):
    th = a / 8; d = (math.cos(th), math.sin(th)); r, t = rL(a), tL(a); cap = t + CL['cap']
    prof = [(R - 0.25, FLOOR + 0.01), (R, FLOOR + 0.01), (r, t), (r, cap), (R - 0.25, cap)]
    for j, (pr, pt) in enumerate(prof):
        G[i, j] = bm.verts.new(c + pr * d[0] * u + pr * d[1] * v + pt * n)
M_ = 5
for i in range(len(As) - 1):
    for j in range(M_):
        k = (j + 1) % M_; bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, k], G[i, k]))
bm.faces.new([G[0, j] for j in range(M_)][::-1]); bm.faces.new([G[len(As) - 1, j] for j in range(M_)])
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_cc'); bm.to_mesh(me); bm.free(); cc = bpy.data.objects.new('_cc', me); sc.collection.objects.link(cc)
km = K.data.copy(); km.transform(K.matrix_world); kw = bpy.data.objects.new('_kw', km); sc.collection.objects.link(kw); n0 = len(km.polygons)
md = kw.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cc; md.solver = 'MANIFOLD'
res = bpy.data.meshes.new_from_object(kw.evaluated_get(bpy.context.evaluated_depsgraph_get())); kw.modifiers.clear()
print('faces', n0, len(res.polygons)); assert len(res.polygons) != n0, 'boolean no-op'
kw.data = res; bpy.data.meshes.remove(km); bpy.data.objects.remove(cc)
bm = bmesh.new(); bm.from_mesh(res); seen = set(); parts = []
for v0 in bm.verts:
    if v0 in seen: continue
    p = [v0]; seen.add(v0); st = [v0]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); p.append(y)
    parts.append(p)
kill = [x for p in parts if len(p) < 130 for x in p]; print('islands', sorted(len(p) for p in parts)[-5:], 'crumb verts', len(kill))
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(res)
be = sum(len(e.link_faces) != 2 for e in bm.edges); print('bad edges', be, 'verts', len(bm.verts)); bm.free(); assert be == 0, 'bad mesh'
if APPLY:
    b = K.copy(); b.name = 'Knight_Work_precleanL'
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    nv = len(res.vertices); res.transform(K.matrix_world.inverted()); K.data = res; res.name = 'Knight_Work_mesh'; bpy.data.objects.remove(kw)
    assert len(K.data.vertices) == nv, 'swap failed'; print('applied', nv); bpy.ops.wm.save_mainfile(); print('saved')
else:
    kw.name = '_band_test'
