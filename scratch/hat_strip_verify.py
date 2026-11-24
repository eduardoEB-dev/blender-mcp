import bpy,bmesh,json
h=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(h.data)
print(json.dumps({'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-14 for f in bm.faces),'vertices':len(bm.verts)}));bm.free()
