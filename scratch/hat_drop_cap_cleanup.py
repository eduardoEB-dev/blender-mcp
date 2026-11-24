import bpy,bmesh,json
obj=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(obj.data);M=obj.matrix_world;Z=264.98076293945312
# Collapse numerically redundant vertices on the planar cap without altering its surface.
plane=[v for v in bm.verts if abs((M@v.co).z-Z)<.0001]
bmesh.ops.remove_doubles(bm,verts=plane,dist=.005/347.499176)
edges=[e for e in bm.edges if all(abs((M@v.co).z-Z)<.0001 for v in e.verts)]
bmesh.ops.dissolve_degenerate(bm,edges=edges,dist=.005/347.499176)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));print(json.dumps({'vertices':len(bm.verts),'nonmanifold':sum(not e.is_manifold for e in bm.edges),'zero_faces':sum(f.calc_area()<1e-18 for f in bm.faces)}));bm.to_mesh(obj.data);bm.free();obj.data.update()
