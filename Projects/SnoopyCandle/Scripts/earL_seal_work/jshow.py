# Revert junction attempt (restore _prejunction), then display-only: knife-edge edges (>100 deg) + step-wall n-gon outline near P0,
# head-in-hat overlap (V5_HatRest) for original head vs preview, frame junction in Solid view. NEVER saves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P0 = Vector((424.5, -40.0, 264.6))
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bk = bpy.data.meshes['_TMP_Head_V5_EarLSealed_prejunction']; coll = D.users_collection[0]
old = D.data; D.data = bk; bk.name = '_TMP_Head_V5_EarLSealed'
if old.users == 0: bpy.data.meshes.remove(old)
print('reverted junction attempt; preview = pre-junction state')
def T(o): return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TH = T(bpy.data.objects['V5_HatRest']); TG = T(bpy.data.objects['_TMP_Hat_GreenCurve'])
for name in ['_TMP_Head_V5SmoothEyes_NoseRelief', '_TMP_Head_V5_EarLSealed']:
    o = bpy.data.objects[name]; M = o.matrix_world
    for hn, t in [('V5_HatRest', TH), ('_TMP_Hat_GreenCurve', TG)]:
        pen = []
        for v in o.data.vertices:
            p = M @ v.co
            if (p - P0).length > 6: continue
            h = t.find_nearest(p, 1.0)
            if h[0] is not None and (p - h[0]).dot(h[1]) < -1e-4: pen.append(h[3])
        print('%-34s in %-20s within 6 mm of junction: %d verts, max depth %.3f' % (name, hn, len(pen), max(pen) if pen else 0))
bm = bmesh.new(); bm.from_mesh(D.data)
b2 = bmesh.new(); ne = 0
for e in bm.edges:
    if (e.verts[0].co - P0).length < 2.5 and len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 100:
        b2.edges.new((b2.verts.new(e.verts[0].co), b2.verts.new(e.verts[1].co))); ne += 1
big = [f for f in bm.faces if (f.calc_center_median() - P0).length < 8 and f.calc_area() > 20 and abs(f.normal.z) < 0.1]
for f in big:
    vs = [b2.verts.new(v.co) for v in f.verts]
    for k in range(len(vs)): b2.edges.new((vs[k], vs[(k + 1) % len(vs)]))
    print('step wall n-gon: %d verts, area %.1f mm2, normal %s, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (len(f.verts), f.calc_area(), tuple(round(x, 2) for x in f.normal), *[round(fn(v.co[i] for v in f.verts), 2) for i in range(3) for fn in (min, max)]))
bm.free()
name = '_TMP_EarL_JunctionKnife'; me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
if o.name not in coll.objects: coll.objects.link(o)
o.show_in_front = True; o.hide_set(False)
print('knife-edge edges >100 deg: %d' % ne)
d = Vector((0.65, 0.55, -0.52)).normalized()
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; r = sp.region_3d; sp.shading.type = 'SOLID'; r.view_location = P0; r.view_rotation = (-d).to_track_quat('Z', 'Y'); r.view_distance = 22; a.tag_redraw(); break
    break
print('framed junction at', tuple(P0))
