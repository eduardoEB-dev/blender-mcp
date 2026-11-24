import bpy,bmesh,json
obj=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(obj.data);M=obj.matrix_world;Z=264.98076293945312
fs=[f for f in bm.faces if all(abs((M@v.co).z-Z)<.0001 for v in f.verts)]
bmesh.ops.delete(bm,geom=fs,context='FACES_ONLY');loose=[e for e in bm.edges if not e.link_faces];bmesh.ops.delete(bm,geom=loose,context='EDGES');loose=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=loose,context='VERTS')
ed=[e for e in bm.edges if e.is_boundary];filled=bmesh.ops.holes_fill(bm,edges=ed,sides=0)['faces'];bmesh.ops.triangulate(bm,faces=filled,ngon_method="BEAUTY");bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));print(json.dumps({'old_cap_faces':len(fs),'cap_loops':len(filled),'nonmanifold':sum(not e.is_manifold for e in bm.edges),'zero_faces':sum(f.calc_area()<1e-10 for f in bm.faces)}));bm.to_mesh(obj.data);bm.free();obj.data.update()


