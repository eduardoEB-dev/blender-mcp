import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c2_wells import *
body=load_stage(int(sys.argv[-1]))
def arrays(o):
 m=o.data;v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return v,f
for o in list(b.context.scene.objects):
 if o.type!='MESH':continue
 v,f=arrays(o);tri=v[f]
 area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
 print(o.name,len(v),v.min(0),v.max(0),'deg',sum(area<1.e-10),area.min(),flush=True)
 if area.min()<1.e-10:print(tri[area<1.e-10][:2])
 if o!=body or sys.argv[-1]!="3":continue
 k=(abs(tri[:,:,2]-15)<1e-5).all(1)
 print('area',area[k].sum())
 edges=np.sort(np.stack([f[k],np.roll(f[k],1,axis=1)],2).reshape(-1,2),axis=1)
 e,c=np.unique(edges,axis=0,return_counts=True)
 (P/'Validation/C2_contact.json').write_text(json.dumps(v[e[c==1],:2].tolist()))
 for x,y in [(1,-68.96),(-1,-68.96),(1,60.96),(-1,60.96)]:
  a,u,z=v.T;a=a*x;u=u-y;z=z-20
  r=np.hypot(u,np.maximum(z,0))
  m=(a>30.031)&(a<47)&(r<24)
  print(x,y,[(j,round(float(min(r[m&(a>=j)&(a<j+1)],default=99)),3)) for j in range(30,47)])

