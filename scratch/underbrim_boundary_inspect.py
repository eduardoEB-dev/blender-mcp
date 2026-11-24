import bpy, numpy as np, math
o=bpy.data.objects['_SC_Rest_Rebuild']; me=o.data; n=len(me.vertices)
at=me.attributes.get('sharp_edge')
if at: me.attributes.remove(at); me.update()
a=np.empty(n*3);me.vertices.foreach_get('co',a)
m=np.array(o.matrix_world); W=a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
c=np.array([234.30,2.69]); d=W[:,:2]-c; th=np.degrees(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T)
Z=(th>-100)&(th<-62)&(r>58)&(W[:,2]<266)
idx=np.where(Z)[0]; X=W[idx]
b=(r[idx]<61.5)&(X[:,2]<263.5); A=np.c_[X[b,0],X[b,1],np.ones(b.sum())]; pz=np.linalg.lstsq(A,X[b,2],rcond=None)[0]
zp=np.c_[W[:,0],W[:,1],np.ones(n)]@pz; v=W[:,2]-zp
plane=Z&(np.abs(v)<0.002)
E=np.empty(len(me.edges)*2,dtype=np.int64);me.edges.foreach_get('vertices',E);E=E.reshape(-1,2)
E=E[Z[E[:,0]]|Z[E[:,1]]]
mix=plane[E[:,0]]!=plane[E[:,1]]
bnd=np.unique(np.where(plane[E[mix][:,0]],E[mix][:,0],E[mix][:,1]))
up=np.unique(np.where(~plane[E[mix][:,0]],E[mix][:,0],E[mix][:,1]))
print('plane boundary verts',len(bnd),'wall-side neighbours',len(up))
print('wall-side neighbour v (height above plane) p5/50/95 %.3f %.3f %.3f'%tuple(np.percentile(v[up],[5,50,95])))
# outline radius of boundary verts vs theta; smooth fit
bnd=bnd[r[bnd]>61]; up=up[r[up]>61]
print('outer bnd',len(bnd),'wall-side v p5/50/95 %.3f %.3f %.3f'%tuple(np.percentile(v[up],[5,50,95])))
tb=th[bnd]; rb=r[bnd]; o_=np.argsort(tb); tb,rb,bnd=tb[o_],rb[o_],bnd[o_]
pf=np.polyfit(np.radians(tb),rb,4); dev=rb-np.polyval(pf,np.radians(tb))
print('boundary dev from smooth: p5 %.3f p95 %.3f min %.3f max %.3f'%(*np.percentile(dev,[5,95]),dev.min(),dev.max()))
for t0 in np.arange(-88,-74,0.5):
    s=(tb>=t0)&(tb<t0+0.5)
    if s.sum(): print('%.1f n%d dev %s'%(t0,s.sum(),np.round(dev[s],3)))
