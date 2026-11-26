# Live Blender: clean EarL cutter. Ear copy (own mesh, copied matrix_world w/ translation 220,0,0) -> bisect at h=H0 along N (drops pad's
# coincident A/C double layer + pad walls), cap, extrude cap +N to HS=322.369 (pad-top / original seat level) -> flat seat over both pad levels.
# Removes failed trial helpers from cutter.py/trycut.py. Ear itself untouched. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
N0 = np.array([0.9117, 0.3618, -0.1949]); N0 /= np.linalg.norm(N0)
H0 = 322.20; HS = 322.369
E = bpy.data.objects['V5_PlushEarL']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = D.users_collection[0]
for n in ['_TMP_CUT_EarL', '_TMP_CUT_EarL_SeatSlab', '_TMP_CUT_EarL_Plain']:
    o = bpy.data.objects.get(n)
    if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m) if m.users == 0 else None
for n in ['_TMP_TRY_col', '_TMP_TRY_seq']:
    m = bpy.data.meshes.get(n)
    if m: bpy.data.meshes.remove(m)
c = bpy.data.collections.get('_TMP_CUT_EarL_Ops')
if c: bpy.data.collections.remove(c)
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
bm = bmesh.new(); bm.from_mesh(E.data); bm.transform(M)          # world coords; cutter object at identity
NV = Vector(N0.tolist())
r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=NV * H0, plane_no=NV, clear_outer=True)
cut_edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
print('bisect cut edges', len(cut_edges), 'boundary edges', sum(1 for e in bm.edges if e.is_boundary))
f = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']
print('cap faces', len(f), 'cap area %.1f' % sum(x.calc_area() for x in f))
for x in f: x.normal_update()
print('cap normal . N', [round(x.normal.dot(NV), 4) for x in f][:4])
ex = bmesh.ops.extrude_face_region(bm, geom=f)
ev = [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]
for v in ev: v.co += NV * (HS - H0)
bmesh.ops.delete(bm, geom=f, context='FACES')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
newcap = [x for x in bm.faces if abs(x.normal.dot(NV)) > 0.9999 and abs(x.calc_center_median().dot(NV) - HS) < 1e-3]
bmesh.ops.triangulate(bm, faces=newcap)
me = bpy.data.meshes.new('_TMP_CUT_EarL'); bm.to_mesh(me)
nc = 0; seen = set(); bm.verts.ensure_lookup_table()
for v in bm.verts:
    if v.index in seen: continue
    nc += 1; st = [v]; seen.add(v.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
print('CUTTER verts %d faces %d shells %d nonmanifold %d open %d winding %d volume %.1f' % (len(me.vertices), len(me.polygons), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True)))
lv = {}
for x in bm.faces:
    if x.normal.dot(NV) > 0.995: h = round(x.calc_center_median().dot(NV), 3); lv[h] = lv.get(h, 0) + x.calc_area()
print('cutter +N faces by level:', {k: round(v, 1) for k, v in lv.items() if v > 0.5})
hmax = max(v.co.dot(NV) for v in bm.verts); print('cutter max h %.4f' % hmax)
bm.free()
o = bpy.data.objects.new('_TMP_CUT_EarL', me); coll.objects.link(o); o.display_type = 'WIRE'; o.hide_set(True)
print('EAR loc unchanged', tuple(E.matrix_world.translation))
