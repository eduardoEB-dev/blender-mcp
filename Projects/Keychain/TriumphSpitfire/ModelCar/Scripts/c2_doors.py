from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c2_wells import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
D=P/'Renders/2026-12-14_codex-body'
def arr(o):
 m=o.data;v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return v,f
def mesh(name,v,f):
 m=b.data.meshes.new(name);m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype('f').flatten())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').flatten())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'));m.update()
 return m
def patch(o,s):
 v,f=arr(o);x,y,z=v.T;x=s*x
 def region(d):
  return (x>40)&(abs(y+28.3)<5.6+d)&(abs(z-45)<3.65+d)
 mask=region(0)[f].any(1)
 edges=np.sort(np.stack([f[mask],np.roll(f[mask],1,axis=1)],2).reshape(-1,2),axis=1)
 e,c=np.unique(edges,axis=0,return_counts=True);edge=e[c==1]
 ids,idx=np.unique(edge,return_inverse=True)
 assert np.all(np.unique(edge,return_counts=True)[1]==2)
 def basis(y,z):
  u=(y+28)/6;w=(z-45)/4
  return np.array([np.ones_like(u),u,w,w*w,u*w,u*u,w**3,np.exp(-((y+31.08)/.32)**2),np.tanh((y+31.1)/.2)]).T
 fit=region(1.65)&~region(-.25)&(z<49.7)
 A=basis(y[fit],z[fit]);xx=x[fit]
 coef=np.linalg.lstsq(A,xx,rcond=None)[0]
 for i in range(3):
  k=abs(A@coef-xx)<.14;coef=np.linalg.lstsq(A[k],xx[k],rcond=None)[0]
 pts=[Vector(p) for p in v[ids,1:]]
 # Unwrap the recessed vertical door gap at the two polygon crossings.
 adj={i:[] for i in range(len(ids))}
 for a0,b0 in idx.reshape(-1,2):
  adj[a0].append(b0);adj[b0].append(a0)
 for sign in [-1,1]:
  group={i for i,(yy,zz) in enumerate(pts) if -32.4<yy<-29.5 and sign*(zz-45)>3}
  chain=[next(i for i in group if len(group.intersection(adj[i]))==1)]
  while True:
   todo=group.intersection(adj[chain[-1]])-set(chain)
   if not todo:break
   chain.append(todo.pop())
  assert len(chain)==len(group)
  for j,i in enumerate(chain[1:-1],1):
   pts[i]=pts[chain[0]].lerp(pts[chain[-1]],j/(len(chain)-1))
 for a in np.arange(-33.72,-22.92,.19):
  for h in np.arange(41.53,48.53,.205):pts.append(Vector((a,h)))
 pp,ee,ff,orig,_,_=delaunay_2d_cdt(pts,idx.reshape(-1,2).tolist(),[],1,1e-7)
 xyz=[];mapping=[]
 for q,src in zip(pp,orig):
  if src and src[0]<len(ids):mapping.append(ids[src[0]])
  else:
   mapping.append(len(v)+len(xyz));xyz.append([s*float(basis(np.array([q.x]),np.array([q.y]))[0]@coef),q.x,q.y])
 ff=np.array(mapping)[np.array(ff)]
 if s<0:ff=ff[:,::-1]
 v2=np.vstack((v,xyz));f2=np.vstack((f[~mask],ff))
 # Relax only the replacement vertices into the original anchored border.
 src,dst=ff.flatten(),np.roll(ff,1,axis=1).flatten()
 use=src>=len(v);src=src[use]-len(v);dst=dst[use]
 cnt=np.bincount(src,minlength=len(xyz))
 a=v2[len(v):];target=a.copy()
 d=np.minimum(5.6-abs(a[:,1]+28.3),3.65-abs(a[:,2]-45))
 hold=np.clip((d-.25)*.12,0,.16)[:,None]
 # Compress the grid over the seam and loft two independent door skins.
 yy=a[:,1].copy();zz=a[:,2].copy()
 u=yy+31.05
 ca=-31.05+.015*(zz-41)
 target[:,1]=np.where(abs(u)<1.5,ca+np.interp(u,[-1.5,-.8,-.57,-.36,.36,.57,.8,1.5],[-1.5,-.37,-.24,-.2,.2,.24,.37,1.5]),yy)
 def skin(front):
  m=region(2.2)&~region(-.08)&(z<49.5)&(y<-31.45 if front else y>-30.52)
  c=np.linalg.lstsq(basis(y[m],z[m])[:,:7],x[m],rcond=None)[0]
  return basis(target[:,1],zz)[:,:7]@c
 left,right=skin(True),skin(False)
 left=right+.34
 slot=np.clip((abs(u)-.29)/.33,0,1)
 base=np.where(u<0,left,right)
 target[:,0]=s*(base*slot+(1-slot)*(right-1.02))
 hold=np.maximum(hold,np.where(abs(u)<1,np.clip((d-.55)*.8,0,.60),0)[:,None])
 blend=np.clip((d-.5)/.9,0,1)[:,None]
 target=blend*target+(1-blend)*a
 for it in range(65):
  mean=np.stack([np.bincount(src,weights=v2[dst,j],minlength=len(a)) for j in range(3)],1)/np.maximum(cnt,1)[:,None]
  a[:]=a*.3+.7*(mean*(1-hold)+target*hold)
 ii,jj=np.unique(f2,return_inverse=True)
 o.data=mesh('repaired',v2[ii],jj.reshape(-1,3))
 return dict(patch_triangles=len(ff),reference_rms=float(np.sqrt(np.mean((A[k]@coef-xx[k])**2))),coefficients=coef.tolist())
if __name__=='__main__':
 body=load_stage(3)
 report={s:patch(body,s) for s in [1,-1]}
 (P/'Validation/C2_door.json').write_text(json.dumps(report,indent=2))
 print(report,flush=True)
 # Hidden keyed land extensions and continuous underside reinforcement
 cut(body,combine([rect(-7,7,-97,-76,14,19),rect(-7,7,61,95,14,22)]),'UNION')
 cut(body,rect(-55,55,-125,125,12,15))
 cut(body,keys(14,18.1))
 ch=b.data.objects['CH1']
 cut(ch,prism(json.loads((P/'Validation/C2_plate.json').read_text()),13,15,2),'UNION')
 cut(ch,combine([rect(-5,5,y-5,y+5,10.15,15) for y in YKEY]),'UNION')
 cut(ch,keys(11.9,16))
 for o in (body,ch,b.data.objects['IN4']):
  bm=bmesh.new();bm.from_mesh(o.data)
  tiny=[e for e in bm.edges if e.calc_length()<.000025]
  if tiny:bmesh.ops.remove_doubles(bm,verts=list({v for e in tiny for v in e.verts}),dist=.000026)
  print(o.name,len(tiny),sum(not e.is_contiguous for e in bm.edges),flush=True)
  assert all(e.is_contiguous for e in bm.edges) and not o.modifiers
  bm.to_mesh(o.data);bm.free()
 save('Body')





