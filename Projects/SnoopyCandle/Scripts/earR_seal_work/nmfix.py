import bpy, bmesh
o = bpy.data.objects['_TMP_CUT_EarR_v1']; bm = bmesh.new(); bm.from_mesh(o.data)
seen = {}; dup = []
for f in bm.faces:
    k = frozenset(v.index for v in f.verts)
    if k in seen: dup += [seen[k], f]
    else: seen[k] = f
print('duplicate-vertex-set face pairs', len(dup) // 2)
bmesh.ops.delete(bm, geom=dup, context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
nm = [e for e in bm.edges if not e.is_manifold]; op = [e for e in bm.edges if e.is_boundary]
print('after: nonmanifold %d open %d' % (len(nm), len(op)))
if op:
    bmesh.ops.holes_fill(bm, edges=op, sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    print('after fill: nonmanifold %d open %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary)))
bm.to_mesh(o.data); o.data.update()
print('faces %d winding %d vol %.1f' % (len(bm.faces), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True)))
bm.free()
