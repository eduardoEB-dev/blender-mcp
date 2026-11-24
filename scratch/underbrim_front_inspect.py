import bpy, numpy as np, json
from mathutils import Vector
from mathutils.kdtree import KDTree
o=bpy.data.objects['_SC_Rest_Rebuild']; me=o.data; n=len(me.vertices)
a=np.empty(n*3);me.vertices.foreach_get('co',a); m=np.array(o.matrix_world); W=a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
c=np.array([234.30,2.69]); d=W[:,:2]-c; th=np.degrees(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T)
Z=(th>-128)&(th<28)&(r>50)&(W[:,2]<268)
# global bottom plane from flat verts (normal down)
nr=np.empty(n*3);me.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3)@m[:3,:3].T;nr/=np.linalg.norm(nr,axis=1)[:,None]
fl=(th>-100)&(th<-62)&(r>58)&(r<61.5)&(W[:,2]<263.5)
pz=np.linalg.lstsq(np.c_[W[fl,0],W[fl,1],np.ones(fl.sum())],W[fl,2],rcond=None)[0]
v=W[:,2]-(np.c_[W[:,0],W[:,1],np.ones(n)]@pz)
print('plane',pz.round(5),'flat n',fl.sum(),'resid p99 %.4f'%np.percentile(np.abs(v[fl]),99))
bk=bpy.data.objects['hat_BEFORE_BRIM_BOOLEAN']; nb=len(bk.data.vertices); bb=np.empty(nb*3);bk.data.vertices.foreach_get('co',bb)
WB=bb.reshape(-1,3)@np.array(bk.matrix_world)[:3,:3].T+np.array(bk.matrix_world)[:3,3]
near=np.where(Z&(v<3))[0]
kb=KDTree(nb); [kb.insert(p,i) for i,p in enumerate(WB)]; kb.balance()
new=[i for i in near if kb.find(Vector(W[i]))[2]>1e-4]
new=np.array(new,dtype=int); print('boolean-new verts v<3:',len(new))
for t0 in range(-128,28,8):
    s_=new[(th[new]>=t0)&(th[new]<t0+8)]
    if len(s_): print('  cut near bottom th',t0,'n',len(s_),'v min %.2f r %.1f..%.1f'%(v[s_].min(),r[s_].min(),r[s_].max()))
out=[]
for t0 in range(-128,28,4):
    s=Z&(th>=t0)&(th<t0+4)
    pl=s&(np.abs(v)<0.003); 
    if pl.sum()==0: out.append((t0,'no plane')); continue
    rmaxp=r[pl].max()
    wl=s&(v>0.6)&(v<2.5)&(r>rmaxp-1.5)
    if wl.sum()<5: out.append((t0,'plane rmax %.2f, wall n %d'%(rmaxp,wl.sum()))); continue
    A=np.c_[np.ones(wl.sum()),v[wl],np.radians(th[wl])]; cf=np.linalg.lstsq(A,r[wl],rcond=None)[0]
    res=np.abs(A@cf-r[wl]).max()
    rc=cf[0]+cf[2]*np.radians(t0+2)
    bandv=s&(v>0.003)&(v<0.6)&(r>rmaxp-1)
    out.append((t0,'plane rmax %.2f wallcorner %.2f wall slope dr/dz %.2f res %.3f | band n %d vmax %.2f | zp %.2f'%(rmaxp,rc,cf[1],res,bandv.sum(),v[bandv].max() if bandv.sum() else 0,W[pl,2].min())))
for x in out: print(*x)
