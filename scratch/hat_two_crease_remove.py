import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.kdtree import KDTree
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
o=bpy.data.objects['_SC_Rest_Rebuild'];edit=o.mode=='EDIT'
if edit:bpy.ops.object.mode_set(mode='OBJECT')
bm=bmesh.new();bm.from_mesh(o.data);M=o.matrix_world;Mi=M.inverted();verts=list(bm.verts);kd=KDTree(len(verts))
for i,v in enumerate(verts):kd.insert(M@v.co,i)
kd.balance();D=np.load('D:/Blender/blender-mcp/scratch/seal_v2_target.npz');layers=np.concatenate([D['P'][None,:,:],D['rows']],axis=0)
pairs=[];distances=[]
for a,b in [(2972,2973),(3094,3095)]:
 for row in layers:
  _,i,di=kd.find(Vector(row[a]));_,j,dj=kd.find(Vector(row[b]));assert max(di,dj)<.0002,(di,dj)
  if i!=j:pairs.append((verts[i],verts[j]));distances.extend([di,dj])
assert len({v for pair in pairs for v in pair})==2*len(pairs)
bk=o.copy();bk.data=o.data.copy();bk.name='hat_BEFORE_TWO_CREASE_REMOVAL'
for c in o.users_collection:c.objects.link(bk)
bk.hide_set(True);bk.hide_render=True
for a,b in pairs:bmesh.ops.pointmerge(bm,verts=[a,b],merge_co=(a.co+b.co)/2)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
report={'merged_pairs':len(pairs),'vertices':len(bm.verts),'open_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-18 for f in bm.faces),'bottom_z':min((M@v.co).z for v in bm.verts)}
assert report['nonmanifold_edges']==0 and report['zero_area_faces']==0
bm.to_mesh(o.data);bm.free();o.data.update()
if edit:bpy.ops.object.mode_set(mode='EDIT')
print(json.dumps(report))
