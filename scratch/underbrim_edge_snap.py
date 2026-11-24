# Snap hat bottom outer corner (plane boundary + low wall band v<0.35) radially onto smooth wall fit, user row theta span. Rerun-safe from hat_BEFORE_UNDERBRIM_SMOOTH.
import bpy, numpy as np, json
o=bpy.data.objects['_SC_Rest_Rebuild']; me=o.data; n=len(me.vertices)
bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']; assert len(bk.data.vertices)==n and o.mode=='OBJECT'
a=np.empty(n*3);bk.data.vertices.foreach_get('co',a)
m=np.array(o.matrix_world); W=a.reshape(-1,3)@m[:3,:3].T+m[:3,3]; O=W.copy()
c=np.array([234.30,2.69]); d=W[:,:2]-c; th=np.degrees(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T)
Z=(th>-100)&(th<-62)&(r>58)&(W[:,2]<266); idx=np.where(Z)[0]; X=W[idx]
b=(r[idx]<61.5)&(X[:,2]<263.5); pz=np.linalg.lstsq(np.c_[X[b,0],X[b,1],np.ones(b.sum())],X[b,2],rcond=None)[0]
v=W[:,2]-(np.c_[W[:,0],W[:,1],np.ones(n)]@pz)
def basis(tt,z): return np.c_[np.ones_like(tt),tt,tt**2,tt**3,tt**4,z-264,(z-264)**2,(z-264)*tt]
wl=Z&(W[:,2]>263.6)&(W[:,2]<265.5)&(r>61.5)
cw=np.linalg.lstsq(basis(np.radians(th[wl]),W[wl,2]),r[wl],rcond=None)[0]
rw=np.zeros(n); rw[Z]=basis(np.radians(th[Z]),W[Z,2])@cw
T0,T1,F=-84.94-1,-79.65+1,2.0
wt=np.clip(np.minimum(th-(T0-F),(T1+F)-th)/F,0,1); wt=wt*wt*(3-2*wt)
B=Z&(np.abs(v)<0.002)&(r>61)
# keep only outermost plane verts: plane verts with an edge to a non-plane vertex
E=np.empty(len(me.edges)*2,dtype=np.int64);me.edges.foreach_get('vertices',E);E=E.reshape(-1,2)
E=E[Z[E[:,0]]&Z[E[:,1]]]; pl=np.abs(v)<0.002; mix=pl[E[:,0]]!=pl[E[:,1]]
bv=np.unique(np.where(pl[E[mix][:,0]],E[mix][:,0],E[mix][:,1])); bv=bv[B[bv]]
fit=(th[bv]>-97)&(th[bv]<-67)
pf=np.polyfit(np.radians(th[bv][fit]),r[bv][fit],4)
ids=bv[wt[bv]>0]
newr=r[ids]+wt[ids]*(np.polyval(pf,np.radians(th[ids]))-r[ids])
sel=np.zeros(n,bool); sel[ids]=True
W[ids,:2]=c+d[ids]/r[ids,None]*newr[:,None]
mv=np.linalg.norm(W-O,axis=1)
# face check
inv=np.linalg.inv(m); L=W@inv[:3,:3].T+inv[:3,3]
me.calc_loop_triangles(); F3=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',F3); F3=F3.reshape(-1,3)
aff=np.where(np.isin(F3,ids).any(1))[0]
def nrm(P):
    t=P[F3[aff]]; return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
n0=nrm(O); n1=nrm(W); a0=np.linalg.norm(n0,axis=1)/2; a1=np.linalg.norm(n1,axis=1)/2
cosang=(n0*n1).sum(1)/np.maximum(a0*a1*4,1e-30)
rep={'moved':int((mv>1e-7).sum()),'max_move':float(mv.max()),'max_z_moved':float(O[mv>1e-7,2].max()),
 'faces_aff':len(aff),'flipped':int((cosang<0).sum()),'min_area_before':float(a0.min()),'min_area_after':float(a1.min()),'max_normal_turn_deg':float(np.degrees(np.arccos(np.clip(cosang,-1,1))).max())}
r1=np.hypot(*(W[ids,:2]-c).T); 
bmask=sel&(wt>=1); bi=np.where(bmask)[0]
if len(bi)>3:
    tt=np.radians(th[bi]); rr=np.hypot(*(W[bi,:2]-c).T); rep['outline_dev_after_fullzone']=float(np.abs(rr-np.polyval(np.polyfit(tt,rr,4),tt)).max())
    rr0=r[bi]; rep['outline_dev_before_fullzone']=float(np.abs(rr0-np.polyval(np.polyfit(tt,rr0,4),tt)).max())
if rep['flipped']: raise ValueError(json.dumps(rep))
a=L.ravel(); me.vertices.foreach_set('co',a); me.update()
rep['applied']=True; rep['saved']=False
print(json.dumps(rep))
