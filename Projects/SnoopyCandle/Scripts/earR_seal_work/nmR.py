import bpy, bmesh
from collections import Counter
me = bpy.data.meshes['_TMP_TRY_R1L']; bm = bmesh.new(); bm.from_mesh(me); src = bm.faces.layers.int['src']
bad = [e for e in bm.edges if not e.is_manifold]
print('bad edges %d' % len(bad))
for e in bad[:20]:
    c = (e.verts[0].co + e.verts[1].co) / 2
    print('  %s len %.5f faces %d src %s' % (tuple(round(x, 3) for x in c), e.calc_length(), len(e.link_faces), [f[src] for f in e.link_faces]))
bm.free()
