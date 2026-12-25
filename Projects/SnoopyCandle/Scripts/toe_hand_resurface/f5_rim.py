"""feet 5/5 (Blender): joint edge of V5_PlushFeet snapped onto the edge of V5_Body at z 45, shift fades out over 5 mm below. in.blend -- out.blend"""
import bpy,sys,numpy as np
from mathutils.kdtree import KDTree
D=bpy.data
def rim(o):
    m=o.data; c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; E=set()
    cap=[int(abs(c[list(p.vertices),2]-45).max()<2e-3) for p in m.polygons]; cnt={}
    for p,k in zip(m.polygons,cap):
        for e in p.edge_keys: q=cnt.setdefault(e,[0,0]); q[k]+=1
    e=np.array([k for k,q in cnt.items() if q==[1,1]]); r=np.hypot(c[e,0].mean(1)-461,c[e,1].mean(1)+5); return c,e[r>55]
f=D.objects["V5_PlushFeet"]; cf,ef=rim(f); cb,eb=rim(D.objects["V5_Body"]); print("[ rim edges feet/body",len(ef),len(eb))
A=cb[eb[:,0],:2]; d=cb[eb[:,1],:2]-A; L=np.maximum((d**2).sum(1),1e-12)
def near(p): t=np.clip(((p-A)*d).sum(1)/L,0,1); q=A+d*t[:,None]; k=((q-p)**2).sum(1).argmin(); return q[k]
v=np.unique(ef); dl=np.array([near(cf[i,:2])-cf[i,:2] for i in v]); n=np.linalg.norm(dl,axis=1); print("[ step before p50/99/max",np.percentile(n,[50,99,100]).round(3)); assert n.max()<1
K=KDTree(len(v)); [K.insert((*cf[i,:2],0),j) for j,i in enumerate(v)]; K.balance(); I=np.where((cf[:,2]>39.9)&(np.hypot(cf[:,0]-461,cf[:,1]+5)>55))[0]; new=cf.copy()
for i in I:
    q=K.find_n((*cf[i,:2],0),12); w=np.array([1/(x[2]+.05) for x in q]); s=np.clip((cf[i,2]-40)/5,0,1); new[i,:2]+=(w[:,None]*dl[[x[1] for x in q]]).sum(0)/w.sum()*s*s*(3-2*s)
new[v,:2]=cf[v,:2]+dl; M=np.array(f.matrix_world.inverted()); f.data.vertices.foreach_set("co",(new@M[:3,:3].T+M[:3,3]).ravel()); f.data.update()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
