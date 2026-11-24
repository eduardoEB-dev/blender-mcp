import bpy,bmesh,json,numpy as np
obj=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(obj.data)
# Remove numerical degeneracies only (0.0001 mm), then check the closed shell.
res=bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001/347.499176)
bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001/347.499176)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));print(json.dumps({'vertices':len(bm.verts),'open_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-18 for f in bm.faces)}));bm.to_mesh(obj.data);bm.free();obj.data.update()
