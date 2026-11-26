import bpy,bmesh,numpy as np,json,os
from mathutils import Vector
W=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
o=bpy.data.objects['EyeL_black']
if not o.get('eyeL_taper_source_mesh'):
 source=o.data.copy();source.use_fake_user=True;o['eyeL_taper_source_mesh']=source.name
if not o.get('eyeL_taper_v1_mesh'):
 old=o.data.copy();old.use_fake_user=True;o['eyeL_taper_v1_mesh']=old.name
src=bpy.data.meshes[o['eyeL_tip_original_mesh']]
o.data=src.copy();d=np.load(W+'/fix.npz');B=d['B'];ctr=d['ctr'];c=d['c']
p=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])@B
ang=np.arctan2(p[:,1]-ctr[1],p[:,0]-ctr[0]);rho=np.linalg.norm(p[:,:2]-ctr,axis=1)
A=np.column_stack([np.ones_like(ang)]+[fn(k*ang) for k in range(1,13) for fn in (np.cos,np.sin)])
radius=A@c;depth=np.maximum(radius-rho,0)
ac=-2.467610836840237;da=np.abs(np.arctan2(np.sin(ang-ac),np.cos(ang-ac)))
# Smoothly lower the raised lid to the ring over 6.5 mm; preserve its backing.
t=np.clip(depth/6.5,0,1);ramp=t*t*t*(t*(6*t-15)+10)
side=np.clip((.65-da)/.20,0,1);side=side*side*(3-2*side)
crown=66.3+.10*(p[:,0]-217.3)+.08*(p[:,1]-227)
h=np.maximum(p[:,2]-crown,0);shift=h*(1-ramp)*side
changed=shift>1e-6;p[:,2]-=shift
# Fair the local transition along the eye normal, keeping its footprint fixed.
edge=np.array([e.vertices[:] for e in o.data.edges]);ii=np.r_[edge[:,0],edge[:,1]];jj=np.r_[edge[:,1],edge[:,0]]
z0=p[:,2].copy()
weight=np.exp(-((depth-3.8)/3.0)**4)*side*np.clip((p[:,2]-crown)/.8,0,1)
for _ in range(12):
 dz=np.abs(p[ii,2]-p[jj,2]);ew=(dz<1.0).astype(float)
 den=np.bincount(ii,weights=ew,minlength=len(p));avg=np.bincount(ii,weights=ew*p[jj,2],minlength=len(p))/np.maximum(den,1)
 p[:,2]+=.28*weight*np.where(den>0,avg-p[:,2],0)
 p[:,2]=np.clip(p[:,2],z0-.25,z0+.25)
changed=changed|(np.abs(p[:,2]-z0)>1e-8)
Mi=o.matrix_world.inverted()
for i in np.where(changed)[0]:o.data.vertices[int(i)].co=Mi@Vector(p[i]@B.T)
o.data.update()
bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True)*abs(o.matrix_world.determinant());bm.free()
assert bad==0 and volume>0
report={'object':o.name,'taper_mm':6.5,'changed_vertices':int(changed.sum()),'max_lowering_mm':float(shift.max()),'non_manifold_edges':bad,'volume_mm3':volume,'back_preserved':bool(np.all(shift[np.array([(o.matrix_world@v.co)[:] for v in src.vertices])@B[:,2]<63]==0))}
open(W+'/taper_report.json','w').write(json.dumps(report,indent=2));print(json.dumps(report))
