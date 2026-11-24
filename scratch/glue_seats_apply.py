import bpy,bmesh,numpy as np,json,os
from mathutils import Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
head=bpy.data.objects['PlushDog'];assert not bpy.data.objects.get('head_PRE_GLUE_CLEARANCE_BACKUP'),'Clearance pass already exists'
backup=head.copy();backup.data=head.data.copy();backup.name='head_PRE_GLUE_CLEARANCE_BACKUP';bpy.context.scene.collection.objects.link(backup);backup.hide_set(True);backup.hide_render=True
bk=bpy.data.filepath.replace('.blend','_pre_glue_clearance.blend')
if not os.path.exists(bk):bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
names=['EyeL_black','EyeL_dome','EyeR_black','EyeR_dome','PlushNose'];saved={}
for name in names:
 o=bpy.data.objects[name];saved[name]={'matrix':[list(r) for r in o.matrix_world],'hidden':o.hide_get(),'mesh':o.data.name}
head['pre_clearance_part_poses']=json.dumps(saved)
Mi=head.matrix_world.inverted();candidate=bpy.data.objects.new('_head_clearance_candidate',head.data.copy());bpy.context.scene.collection.objects.link(candidate);candidate.matrix_world=head.matrix_world.copy();candidate.hide_render=True
cutters=[];results=[]
def validate(me,label):
 bm=bmesh.new();bm.from_mesh(me);bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True)*abs(head.matrix_world.determinant());bm.free();assert bad==0 and vol>0,(label,bad,vol);return vol

def obj_from_bm(name,bm):
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();validate(me,name)
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob.matrix_world=head.matrix_world.copy();ob.hide_render=True;cutters.append(ob);return ob

def poly_obj(name,world,faces):
 me=bpy.data.meshes.new(name+'_input');me.from_pydata([Mi@Vector(p) for p in world],[],faces);bm=bmesh.new();bm.from_mesh(me);bpy.data.meshes.remove(me);return obj_from_bm(name,bm)

def difference(cutter):
 md=candidate.modifiers.new('Temporary glue-fit Boolean','BOOLEAN');md.solver='MANIFOLD';md.operation='DIFFERENCE';md.object=cutter
 try:new=bpy.data.meshes.new_from_object(candidate.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 finally:candidate.modifiers.remove(md)
 vol=validate(new,cutter.name);old=candidate.data;candidate.data=new
 if old.users==0:bpy.data.meshes.remove(old)
 results.append({'cutter':cutter.name,'vertices':len(new.vertices),'volume_mm3':vol,'nonmanifold_edges':0});print('CUT',json.dumps(results[-1]))
# Smooth, clearance-expanded insertion envelopes for the full eye assemblies.
s=np.load(r'D:\Blender\blender-mcp\scratch\eye_clearance_cutter.npz');K=int(s['K']);F=[list(range(K-1,-1,-1)),list(range(K,2*K))]+s['side'].tolist();W=s['world']
for side in ['L','R']:
 pts=W.copy()
 if side=='R':pts[:,0]=2*242.8679428100586-pts[:,0]
 c=poly_obj('_FIT_CUT_Eye'+side,pts,F);difference(c)
# Parallel offset of the approved analytic nose surface, clipped behind the backing with a glue gap.
f=np.load(r'D:\Blender\blender-mcp\scratch\nose_smooth_ellipsoid.npz');A=f['Aworld'];center=f['center'];n=f['n'];plane=float(f['plane']);fitMi=np.linalg.inv(f['M']);eig,U=np.linalg.eigh(A);T=U@np.diag(1/np.sqrt(eig))
bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=192,v_segments=96,radius=1)
for v in bm.verts:
 q=center+T@np.array(v.co[:]);normal=A@(q-center);normal/=np.linalg.norm(normal);v.co=Vector(q+.205*normal)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-5,plane_co=Vector(n*(plane+.2)),plane_no=Vector(n),clear_outer=True,clear_inner=False)
cap=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)['faces']
for poly in bm.faces:poly.smooth=poly not in cap
bmesh.ops.triangulate(bm,faces=cap)
for v in bm.verts:v.co=Vector((fitMi@np.r_[v.co[:],1])[:3])
c=obj_from_bm('_FIT_CUT_Nose',bm);difference(c)
# Restore the two original head-side key sockets, enlarged 0.2 mm on each face.
FF=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
for name in ['GlueKey12','GlueKey13']:
 key=bpy.data.objects[name];w=np.array([(key.matrix_world@v.co)[:] for v in key.data.vertices]);neighbors=[]
 for e in key.data.edges:
  if 0 in e.vertices:neighbors.append(next(int(i) for i in e.vertices if i!=0))
 assert len(neighbors)==3
 R=np.column_stack([(w[i]-w[0])/np.linalg.norm(w[i]-w[0]) for i in neighbors]);assert np.max(abs(R.T@R-np.eye(3)))<1e-4
 center=w.mean(0);half=np.max(abs((w-center)@R),axis=0)+.2;V=[]
 for k in [-1,1]:
  for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:V.append(center+R@(np.array([i,j,k])*half))
 c=poly_obj('_FIT_CUT_'+name,np.array(V),FF);difference(c)
# Install only after every cut has passed topology and volume checks.
new=candidate.data;candidate.data=backup.data;bpy.data.objects.remove(candidate,do_unlink=True);head.data=new
for c in cutters:c.hide_set(True)
# Return the approved parts to their exact fitted frame; never change their meshes.
for name in names:
 o=bpy.data.objects[name];o.matrix_world=head.matrix_world.copy();o.hide_set(False);o.hide_render=False
# Split normals only at sharp cut edges in the local face region.
bm=bmesh.new();bm.from_mesh(new);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:
 p=head.matrix_world@((e.verts[0].co+e.verts[1].co)*.5)
 if 202<p.x<284 and 209<p.z<264 and p.y<-30 and e.is_manifold:
  e.smooth=bool(e.calc_face_angle(0)<np.deg2rad(28))
bm.to_mesh(new);bm.free();new.update();validate(new,'final')
head['glue_fit_clearance_mm']=.2;head['glue_fit_cuts_report']=json.dumps(results);head['seat_boolean_report']='Eye and nose clearance seats cut after user approval; parts returned to fitted frame'
open(r'D:\Blender\blender-mcp\scratch\glue_fit_report.json','w').write(json.dumps({'clearance_mm':.2,'cutters':[c.name for c in cutters],'cuts':results,'backup':backup.name},indent=2))
print('READY_FOR_VERIFICATION',len(new.vertices))
