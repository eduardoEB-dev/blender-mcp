# Display-only: markers at cutter v5 self-crossings (_TMP_CUT_v5_Crossings, red, in front); classify vs sealed head; deviation outside crop cap;
# frame both junctions (front under-brim strip + back) in live Solid view. Head/ear meshes untouched. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
C = bpy.data.objects['_TMP_CUT_EarL_v5']; H = bpy.data.objects['_TMP_Head_V5_EarLSealed']; K = bpy.data.objects['_TMP_CUT_EarL']; coll = H.users_collection[0]
TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
bm = bmesh.new(); bm.from_mesh(C.data); bm.faces.ensure_lookup_table(); T = BVHTree.FromBMesh(bm); pts = []
for i, j in T.overlap(T):
    if i >= j: continue
    fi, fj = bm.faces[i], bm.faces[j]
    if set(fi.verts) & set(fj.verts): continue
    for fa, fb in ((fi, fj), (fj, fi)):
        tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]; hit = None
        for k in range(3):
            a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
            if L < 1e-9: continue
            q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
            if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = q; break
        if hit: pts.append((hit.copy(), max(fi.calc_area(), fj.calc_area()), min(fi.calc_area(), fj.calc_area()))); break
def inside(p):
    v = 0
    for d in (Vector((0.31, 0.77, 0.56)).normalized(), Vector((-0.6, 0.2, -0.77)).normalized(), Vector((0.1, -0.9, 0.42)).normalized()):
        n = 0; o = p.copy()
        for k in range(400):
            h = TH.ray_cast(o, d, 1000)
            if h[0] is None: break
            n += 1; o = h[0] + d * 2e-3
        v += n % 2
    return v >= 2
for p, amax, amin in pts:
    d = TH.find_nearest(p, 5)[3]; dk = TK.find_nearest(p, 5)[3]
    print('crossing at %s  faces %.4f/%.5f mm2 | to sealed-head surface %s mm (%s) | to exact ear cutter %.3f' % (tuple(round(x, 2) for x in p), amax, amin, '%.2f' % d if d is not None else '>5', 'inside head' if inside(p) else 'outside head', dk if dk is not None else -1))
dev = []
for f in bm.faces:
    c = f.calc_center_median()
    if c.x < 383.01: continue
    h = TK.find_nearest(c, 3.0)
    if h[0] is not None: dev.append(abs((c - h[0]).dot(h[1])))
dev = np.array(dev); print('deviation from exact ear cutter excluding crop cap: p95 %.3f p99 %.3f max %.3f (intended offset up to 0.25)' % (np.percentile(dev, 95), np.percentile(dev, 99), dev.max()))
bm.free()
b2 = bmesh.new()
for p, a1, a2 in pts:
    for dv in (Vector((0.3, 0, 0)), Vector((0, 0.3, 0)), Vector((0, 0, 0.3))):
        b2.edges.new((b2.verts.new(p - dv), b2.verts.new(p + dv)))
name = '_TMP_CUT_v5_Crossings'; me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
if o.name not in coll.objects: coll.objects.link(o)
o.show_in_front = True; o.hide_set(False)
for n in ['_TMP_EarL_CrestPinned']:
    x = bpy.data.objects.get(n)
    if x: x.hide_set(False)
tgt = Vector((409.0, -17.0, 252.0)); d = Vector((0.55, 0.35, -0.76)).normalized()
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; r = sp.region_3d; sp.shading.type = 'SOLID'; r.view_location = tgt; r.view_rotation = (-d).to_track_quat('Z', 'Y'); r.view_distance = 95; a.tag_redraw(); break
    break
print('framed both junctions from above-left at', tuple(tgt), '| visible:', [n for n in ['_TMP_Head_V5_EarLSealed', '_TMP_EarL_CrestPinned', '_TMP_CUT_v5_Crossings'] if bpy.data.objects[n].visible_get()])
