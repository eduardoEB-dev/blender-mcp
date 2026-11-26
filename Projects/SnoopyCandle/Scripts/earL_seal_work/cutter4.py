# Live Blender, in memory: cutter v4 = seated-ear cutter (_TMP_CUT_EarL) + original-socket wall clearance offset, cropped to the head region,
# voxel remesh (self-intersection free) + decimate, then exact seat restored: bisect at h=322.20 along N, cap, extrude to 322.369.
# V5_PlushEarL untouched. Hidden helper _TMP_CUT_EarL_v4. NEVER saves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized(); ZP = 259.62; HS = 322.369; H0 = 322.20
VOX = float(globals().get('VOX', 0.08)); DEC = float(globals().get('DEC', 0.15)); XMIN = 383.0
K = bpy.data.objects['_TMP_CUT_EarL']; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; E = bpy.data.objects['V5_PlushEarL']; coll = K.users_collection[0]
for n in ['_TMP_CUT_EarL_v3']:
    o = bpy.data.objects.get(n)
    if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
sock = np.load(SD + 's0.npz')['sock']
wc = []; wg = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is None: continue
    wc.append(c); wg.append(max(0.0, (c - h[0]).dot(h[1])))
kw = KDTree(len(wc))
for i, c in enumerate(wc): kw.insert(c, i)
kw.balance(); wg = np.array(wg)
bm = bmesh.new(); bm.from_mesh(K.data); bm.transform(K.matrix_world); bm.normal_update()
SRC = BVHTree.FromBMesh(bm)                                        # unoffset source cutter, for deviation report
fixed = set(v for v in bm.verts if v.co.dot(N0) >= HS - 0.01 or v.co.z > ZP)
off = {}
for v in bm.verts:
    if v in fixed: continue
    near = kw.find_range(v.co, 1.0)
    if near:
        g = float(np.median([wg[i] for (_, i, _) in near]))
        if g > 0.05: off[v] = min(g, 0.25)
for it in range(3):
    off = {v: 0.5 * g + 0.5 * sum(off.get(e.other_vert(v), 0.0) for e in v.link_edges) / len(v.link_edges) for v, g in off.items()}
for v, g in off.items(): v.co = v.co + v.normal * g
print('wall offset verts %d, p50 %.3f max %.3f' % (len(off), np.median(list(off.values())), max(off.values())))
# crop: keep z < ZP+1 and x > XMIN
for co, no in [(Vector((0, 0, ZP + 1.0)), Vector((0, 0, 1))), (Vector((XMIN, 0, 0)), Vector((-1, 0, 0)))]:
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
print('cropped: open %d nonmanifold %d faces %d' % (sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if not e.is_manifold), len(bm.faces)))
tmp_me = bpy.data.meshes.new('_TMP_CUT_v4_src'); bm.to_mesh(tmp_me); bm.free()
t = bpy.data.objects.new('_TMP_CUT_v4_src', tmp_me); coll.objects.link(t)
r = t.modifiers.new('vox', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = VOX; r.adaptivity = 0.0; r.use_smooth_shade = False
d = t.modifiers.new('dec', 'DECIMATE'); d.decimate_type = 'COLLAPSE'; d.ratio = DEC; d.use_collapse_triangulate = True
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
vm = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t); bpy.data.meshes.remove(tmp_me)
bm = bmesh.new(); bm.from_mesh(vm); bpy.data.meshes.remove(vm)
shells = []; seen = set()
for v in bm.verts:
    if v in seen: continue
    st = [v]; seen.add(v); comp = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); comp.append(y)
    shells.append(comp)
shells.sort(key=len, reverse=True)
small = [v for c in shells[1:] for v in c]
print('remesh shells %d: main %d verts; removing %d small shells (%d verts, largest %d)' % (len(shells), len(shells[0]), len(shells) - 1, len(small), len(shells[1]) if len(shells) > 1 else 0))
bmesh.ops.delete(bm, geom=small, context='VERTS')
print('voxel %.3f + decimate %.2f: faces %d' % (VOX, DEC, len(bm.faces)))
# exact seat: bisect at H0 (keep h<H0), cap, extrude cap to HS
r_ = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=N0 * H0, plane_no=N0, clear_outer=True)
cap = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']
ex = bmesh.ops.extrude_face_region(bm, geom=cap)
for v in [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co += N0 * (HS - H0)
bmesh.ops.delete(bm, geom=cap, context='FACES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
sh = []; seen = set()
for v in bm.verts:
    if v in seen: continue
    st = [v]; seen.add(v); comp = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); comp.append(y)
    sh.append(comp)
sh.sort(key=len, reverse=True); print('post-seat shells %d; dropping %d specks (%d verts)' % (len(sh), len(sh) - 1, sum(len(c) for c in sh[1:])))
bmesh.ops.delete(bm, geom=[v for c in sh[1:] for v in c], context='VERTS')
me = bpy.data.meshes.get('_TMP_CUT_EarL_v4') or bpy.data.meshes.new('_TMP_CUT_EarL_v4'); bm.to_mesh(me)
nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
lv = {}
for f in bm.faces:
    if f.normal.dot(N0) > 0.995: h = round(f.calc_center_median().dot(N0), 3); lv[h] = lv.get(h, 0) + f.calc_area()
print('CUTTER v4: verts %d faces %d shells %d nonmanifold %d open %d winding %d vol %.1f seat %s' % (len(bm.verts), len(bm.faces), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True), {k: round(v, 1) for k, v in lv.items() if v > 1}))
bm.free()
o = bpy.data.objects.get('_TMP_CUT_EarL_v4') or bpy.data.objects.new('_TMP_CUT_EarL_v4', me); o.data = me
if o.name not in coll.objects: coll.objects.link(o)
o.matrix_world = Matrix.Identity(4); o.display_type = 'WIRE'; o.hide_set(True)
print('EAR untouched: loc', tuple(E.matrix_world.translation), 'verts', len(E.data.vertices))
