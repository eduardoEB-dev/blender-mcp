import bpy,bmesh,numpy as np,json
obj=bpy.data.objects['hat_seal_v2_candidate'];live=bpy.data.objects['_SC_Rest_Rebuild'];assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
bm=bmesh.new();bm.from_mesh(obj.data);M=obj.matrix_world;Z=264.98076293945312
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00005/347.499176)
bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001/347.499176)
for _ in range(6):
 fs=[f for f in bm.faces if f.calc_area()<1e-18 and all(abs((M@v.co).z-Z)<.0001 for v in f.verts)]
 es=set()
 for f in fs:
  choices=[e for e in f.edges if e.is_manifold and all(all(abs((M@v.co).z-Z)<.0001 for v in g.verts) for g in e.link_faces)]
  if choices:es.add(max(choices,key=lambda e:e.calc_length()))
 if not es:break
 bmesh.ops.dissolve_edges(bm,edges=list(es),use_verts=False,use_face_split=False)
 ng=[f for f in bm.faces if len(f.verts)>3 and all(abs((M@v.co).z-Z)<.0001 for v in f.verts)];bmesh.ops.triangulate(bm,faces=ng)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
world=np.array([tuple(M@v.co) for v in bm.verts]);nm=sum(not e.is_manifold for e in bm.edges);assert nm==0
assert abs(world[:,2].min()-Z)<.0001
# Above the edited lower junction, coordinates remain exactly as in the hollow source.
report={'vertices':len(bm.verts),'faces':len(bm.faces),'open_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':nm,'bottom_z':float(world[:,2].min()),'zero_area_faces':sum(f.calc_area()<1e-18 for f in bm.faces)}
bm.to_mesh(obj.data);bm.free();obj.data.update()
# Keep the pre-operation hollow mesh as a hidden, separate backup.
bk=live.copy();bk.data=live.data.copy();bk.name='hat_BEFORE_SMOOTH_PLANE_SEAL_V2'
for c in live.users_collection:c.objects.link(bk)
bk.hide_set(True);bk.hide_render=True
live.data=obj.data.copy();live.data.name='_SC_Rest_Rebuild_SealedPlaneV2'
# Preserve selection and visibility of the existing assembly.
print(json.dumps(report))
from pathlib import Path
Path('D:/Blender/blender-mcp/scratch/seal_v2_report.json').write_text(json.dumps(report,indent=2))
