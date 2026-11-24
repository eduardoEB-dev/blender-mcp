import bpy,bmesh,json
obj=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(obj.data);Z=264.98076293945312;M=obj.matrix_world
for _ in range(4):
 fs=[f for f in bm.faces if f.calc_area()<1e-18 and all(abs((M@v.co).z-Z)<.0001 for v in f.verts)]
 if not fs:break
 es=set()
 for f in fs:
  choices=[e for e in f.edges if e.is_manifold and all(all(abs((M@v.co).z-Z)<.0001 for v in g.verts) for g in e.link_faces)]
  if choices:es.add(max(choices,key=lambda e:e.calc_length()))
 if not es:break
 bmesh.ops.dissolve_edges(bm,edges=list(es),use_verts=False,use_face_split=False)
 ng=[f for f in bm.faces if len(f.verts)>3 and all(abs((M@v.co).z-Z)<.0001 for v in f.verts)]
 bmesh.ops.triangulate(bm,faces=ng)
print(json.dumps({'zero_faces':sum(f.calc_area()<1e-18 for f in bm.faces),'open':sum(e.is_boundary for e in bm.edges),'nonmanifold':sum(not e.is_manifold for e in bm.edges)}));bm.to_mesh(obj.data);bm.free();obj.data.update()
