import bpy, bmesh
from mathutils import Vector
N0 = -Vector((0.97491, 0.00208, 0.22257)).normalized()
bm = bmesh.new(); bm.from_mesh(bpy.data.objects['_TMP_CUT_EarR_v1'].data)
for e in bm.edges:
    if not e.is_manifold:
        print('edge', [tuple(round(x, 4) for x in v.co) for v in e.verts], 'len %.5f faces %d h %s' % (e.calc_length(), len(e.link_faces), [round(-v.co.dot(N0), 4) for v in e.verts]))
        for f in e.link_faces: print('   face nv %d area %.2e normal %s' % (len(f.verts), f.calc_area(), tuple(round(x, 3) for x in f.normal)))
        for v in e.verts: print('   vert link faces %d edges %d manifold %s' % (len(v.link_faces), len(v.link_edges), v.is_manifold))
bm.free()
