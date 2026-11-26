import bpy, bmesh
bm = bmesh.new(); bm.from_mesh(bpy.data.meshes['_TMP_TRY_R1F']); sl = bm.faces.layers.int['src']
r = bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if f[sl] == 1 and len(f.verts) > 3], quad_method='BEAUTY', ngon_method='EAR_CLIP')
for f in r['faces']: f[sl] = 1
o = bpy.data.meshes.get('_TMP_TRY_R1T')
if o: bpy.data.meshes.remove(o)
o = bpy.data.meshes.new('_TMP_TRY_R1T'); bm.to_mesh(o)
print('R1T f %d nonmanifold %d open %d winding %d' % (len(o.polygons), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
bm.free()
