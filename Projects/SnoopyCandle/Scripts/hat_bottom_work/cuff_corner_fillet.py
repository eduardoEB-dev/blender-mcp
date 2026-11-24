import bpy, numpy as np
W=r'__W__'; ITS=__ITS__; CAP=__CAP__; ZW=__ZW__
o=bpy.data.objects['HatCuff']; me=o.data; M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); p0=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
np.savez(W+'/cuff_pre_fillet.npz',v=p0)
me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); tri=t.reshape(-1,3)
e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
C=np.array([234.3045,2.6945])+np.array(o.location)[:2]-np.array([240.71409606933594,0.0])
q=p0[:,:2]-C; r=np.hypot(q[:,0],q[:,1]); th=np.degrees(np.arctan2(q[:,1],q[:,0])); z=p0[:,2]
def angd(a,b): return np.abs(((a-b+180)%360)-180)
ta=((th+180)//1).astype(int)%360
zt=np.full(360,-1e9); zb=np.full(360,1e9); rm=np.full(360,1e9)
np.maximum.at(zt,ta,z); np.minimum.at(zb,ta,z); np.minimum.at(rm,ta,r)
# inner line fit per bin
A_=np.full(360,np.nan); B_=np.full(360,np.nan)
for i in range(360):
    m=(ta==i)&(r<rm[i]+1.2)&(z>zb[i]+5)&(z<zt[i]-5)
    if m.sum()>10: B_[i],A_[i]=np.polyfit(z[m],r[m],1)
ok=np.isfinite(A_[ta])
di=np.where(ok,r-(A_[ta]+B_[ta]*z),99)
dt=zt[ta]-z; db=z-zb[ta]
pd=np.minimum(angd(th,70),angd(th,-170)); pocket=(pd<5)&(z>271)&(z<291)
w=np.clip(1-(di-2.0)/1.0,0,1)*(di>-1)*np.maximum(np.clip(1-(dt-ZW)/1.0,0,1),np.clip(1-(db-ZW)/1.0,0,1))*(~pocket)
# fade near crescent ends (end faces) to avoid collapsing tips
endd=np.minimum(angd(th,-123.5),angd(th,22.5)); w*=np.clip((endd-1.0)/3.0,0,1)
print('corner verts',(w>0.5).sum())
deg=np.bincount(e.ravel(),minlength=n).astype(float); pp=p0.copy()
for it in range(ITS):
    s=np.zeros_like(pp); np.add.at(s,e[:,0],pp[e[:,1]]); np.add.at(s,e[:,1],pp[e[:,0]])
    pp+=(0.5*w)[:,None]*(s/np.maximum(deg,1)[:,None]-pp)
dv=pp-p0; dm=np.linalg.norm(dv,axis=1); pp=p0+dv*np.minimum(1,CAP/np.maximum(dm,1e-9))[:,None]
print('moved max %.3f p99 %.3f'%(np.linalg.norm(pp-p0,axis=1).max(),np.percentile(np.linalg.norm(pp-p0,axis=1)[w>0.5],99)))
me.vertices.foreach_set('co',(pp@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
