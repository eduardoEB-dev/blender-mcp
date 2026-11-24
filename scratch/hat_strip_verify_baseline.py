import bpy,bmesh,json
b=bpy.data.objects['hat_BEFORE_CONTINUOUS_STRIP'];bm=bmesh.new();bm.from_mesh(b.data)
print(json.dumps({'backup_zero_area_faces':sum(f.calc_area()<1e-14 for f in bm.faces),'backup_nonmanifold_edges':sum(not e.is_manifold for e in bm.edges)}));bm.free()
