import bpy,bmesh,numpy as np,json
from mathutils import Vector
W=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
o=bpy.data.objects['EyeL_black'];was_edit=o.mode=='EDIT'
if was_edit:bpy.ops.object.mode_set(mode='OBJECT')
if not o.get('eyeL_before_join_smooth'):
 me=o.data.copy();me.use_fake_user=True;o['eyeL_before_join_smooth']=me.name
source=bpy.data.meshes[o['eyeL_before_join_smooth']];o.data=source.copy();B=np.load(W+'/basis.npy')
p=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])@B;original=p.copy()
# Upper and lower junctions of the rebuilt lid and original outline.
centers=np.array([[215.9,229.85],[218.6,225.1]])
dist=np.min(np.linalg.norm(p[:,:2,None]-centers.T[None,:,:],axis=1),axis=1)
w=np.clip((2.5-dist)/1.9,0,1);w=w*w*(3-2*w)
w*=np.clip((p[:,2]-62.2)/1.0,0,1)
ed=np.array([e.vertices[:] for e in o.data.edges]);a=np.r_[ed[:,0],ed[:,1]];b=np.r_[ed[:,1],ed[:,0]];deg=np.bincount(a,minlength=len(p))
for _ in range(14):
 for rate in (.30,-.27):
  avg=np.column_stack([np.bincount(a,weights=p[b,k],minlength=len(p))/np.maximum(deg,1) for k in range(3)])
  p+=rate*w[:,None]*(avg-p)
  delta=p-original;length=np.linalg.norm(delta,axis=1);p=original+delta*np.minimum(1,.40/np.maximum(length,1e-20))[:,None]
Mi=o.matrix_world.inverted();moved=np.linalg.norm(p-original,axis=1)>1e-8
for i in np.where(moved)[0]:o.data.vertices[int(i)].co=Mi@Vector(p[i]@B.T)
o.data.update()
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
for e in bm.edges:
 if w[e.verts[0].index]>.1 and w[e.verts[1].index]>.1:e.smooth=True
for f in bm.faces:
 if any(w[v.index]>.1 for v in f.verts):f.smooth=True
bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bad=sum(not e.is_manifold for e in bm.edges);bm.to_mesh(o.data);bm.free();assert bad==0
report={'moved_vertices':int(moved.sum()),'max_move_mm':float(np.linalg.norm(p-original,axis=1).max()),'non_manifold_edges':bad,'flat_back_preserved':bool(np.allclose(p[original[:,2]<62.2],original[original[:,2]<62.2]))}
open(W+'/join_smooth_report.json','w').write(json.dumps(report,indent=2));print(json.dumps(report))
if was_edit:bpy.ops.object.mode_set(mode='EDIT')
