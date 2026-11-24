import bpy,bmesh,json
from pathlib import Path
o=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(o.data)
for _ in range(8):
 fs=[f for f in bm.faces if f.calc_area()<1e-18]
 if not fs:break
 es=set()
 for f in fs:
  cand=[e for e in f.edges if e.is_manifold]
  if cand:es.add(max(cand,key=lambda e:e.calc_length()))
 if not es:break
 bmesh.ops.dissolve_edges(bm,edges=list(es),use_verts=False,use_face_split=False)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));report={'vertices':len(bm.verts),'faces':len(bm.faces),'open_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-18 for f in bm.faces),'bottom_z':min((o.matrix_world@v.co).z for v in bm.verts)}
assert report['nonmanifold_edges']==0 and report['zero_area_faces']==0
bm.to_mesh(o.data);bm.free();o.data.update();Path('D:/Blender/blender-mcp/scratch/seal_v2_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
for name in ['hat_seal_v2_prepared','hat_seal_v2_candidate']:
 obj=bpy.data.objects.get(name)
 if obj:
  mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True)
  if mesh.users==0:bpy.data.meshes.remove(mesh)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('SAVED')
