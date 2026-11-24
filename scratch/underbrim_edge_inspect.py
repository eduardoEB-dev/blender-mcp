import bpy, numpy as np, math
o=bpy.data.objects['_SC_Rest_Rebuild']; bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']; me=o.data; n=len(me.vertices)
t=np.empty(n*3);bk.data.vertices.foreach_get('co',t);me.vertices.foreach_set('co',t);me.update()
m=np.array(o.matrix_world); W=t.reshape(-1,3)@m[:3,:3].T+m[:3,3]
c=np.array([234.30,2.69]); d=W[:,:2]-c; th=np.degrees(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T)
Z=(th>-100)&(th<-62)&(r>58)&(W[:,2]<266)
X=W[Z]; T=th[Z]; Rr=r[Z]
# bottom plane fit: verts r<61.5
b=(Rr<61.5)&(X[:,2]<263.5); A=np.c_[X[b,0],X[b,1],np.ones(b.sum())]; pz,_ ,_,_=np.linalg.lstsq(A,X[b,2],rcond=None)
zp=np.c_[X[:,0],X[:,1],np.ones(len(X))]@pz; dz=X[:,2]-zp
print('plane resid bottom p99 %.4f'%np.percentile(np.abs(dz[b]),99))
wl=(X[:,2]>263.6)&(X[:,2]<265.5)&(Rr>61.5)
print('wall verts',wl.sum())
# wall fit r = poly(theta) + a*(z) per
tt=np.radians(T); 
def basis(tt,z): return np.c_[np.ones_like(tt),tt,tt**2,tt**3,tt**4,z-264,(z-264)**2,(z-264)*tt]
cw,_,_,_=np.linalg.lstsq(basis(tt[wl],X[wl,2]),Rr[wl],rcond=None)
rw=basis(tt,X[:,2])@cw; dr=Rr-rw
print('wall resid p99 %.4f max %.4f'%(np.percentile(np.abs(dr[wl]),99),np.abs(dr[wl]).max()))
e=(dz<0.8)&(dr>-0.8)&(X[:,2]<263.6)
print('edge-band verts',e.sum())
for lo in range(-96,-64,2):
    s=e&(T>=lo)&(T<lo+2)
    if s.sum(): print(lo,'n',s.sum(),'dr max %.3f min %.3f  dz min %.3f'%(dr[s].max(),dr[s].min(),dz[s].min()))
u=-dr; v=dz
cr=e&(u>0.01)&(v>0.002)
rho=(u+v)+np.sqrt(2*u*v)
print('corner verts',cr.sum())
for lo in range(-96,-64,2):
    s=cr&(T>=lo)&(T<lo+2)
    if s.sum(): print(lo,'n',s.sum(),'rho med %.3f min %.3f max %.3f | maxu %.3f maxv %.3f'%(np.median(rho[s]),rho[s].min(),rho[s].max(),u[s].max(),v[s].max()))
