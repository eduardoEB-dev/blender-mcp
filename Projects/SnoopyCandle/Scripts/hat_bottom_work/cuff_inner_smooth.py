import bpy, numpy as np
def gaussian_filter(A,sig,mode=None):
    sa,sz=sig
    k=np.arange(-int(4*sa)-1,int(4*sa)+2); g=np.exp(-0.5*(k/sa)**2); g/=g.sum()
    B=sum(g[i]*np.roll(A,k[i],axis=0) for i in range(len(k)))
    k=np.arange(-int(4*sz)-1,int(4*sz)+2); g=np.exp(-0.5*(k/sz)**2); g/=g.sum()
    P=np.pad(B,((0,0),(len(k)//2,len(k)//2)),mode='edge')
    return sum(g[i]*P[:,i:i+B.shape[1]] for i in range(len(k)))
W=r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/4f83fb8d-4c15-40a8-bf3b-ae762dd7d0ea/scratchpad/hat'; SA,SZ=2.0,1.5
o=bpy.data.objects['HatCuff']; me=o.data; M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
import os
if os.path.exists(W+'/cuff_remesh_pre.npz'):
    _b=np.load(W+'/cuff_remesh_pre.npz'); me.vertices.foreach_set('co',(_b['v']@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); p=v@M[:3,:3].T+M[:3,3]
me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); tri=t.reshape(-1,3)
if not os.path.exists(W+'/cuff_remesh_pre.npz'): np.savez(W+'/cuff_remesh_pre.npz',v=p,f=tri,loc=np.array(o.location))
C=np.array([234.3045,2.6945])+np.array(o.location)[:2]-np.array([240.71409606933594,0.0])
fn=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]]); vn=np.zeros_like(p)
for j in range(3): np.add.at(vn,tri[:,j],fn)
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
q=p[:,:2]-C; r=np.hypot(q[:,0],q[:,1]); u=q/r[:,None]; th=np.degrees(np.arctan2(q[:,1],q[:,0])); z=p[:,2]
inward=-(vn[:,0]*u[:,0]+vn[:,1]*u[:,1])
# key pockets: exclude near key angles 70/190(-170)
def angd(a,b): return np.abs(((a-b+180)%360)-180)
pocket=((angd(th,70)<3.5)|(angd(th,-170)<3.5))&(z>273)&(z<289)
ta1=((th+180)/1.0).astype(int)%360; zb1=np.clip(((z-255)/1.0).astype(int),0,59)
RM=np.full((360,60),1e9); np.minimum.at(RM,(ta1,zb1),r)
RM2=RM.copy()
for da in (-1,0,1):
    for dz in (-1,0,1): RM2=np.minimum(RM2,np.roll(np.roll(RM,da,0),dz,1))
rmin=RM2[ta1,zb1]
inner=((r-rmin)<1.5)&(inward>-0.2)
gridm=inner&~pocket
print('inner verts',inner.sum(),'pocket excl',pocket.sum())
# grid
ta=np.arange(-180,180,0.5); zg=np.arange(255,306,0.5)
ia=((th+180)/0.5).astype(int)%len(ta); iz=np.clip(((z-255)/0.5).astype(int),0,len(zg)-1)
S=np.zeros((len(ta),len(zg))); N=np.zeros_like(S)
np.add.at(S,(ia[gridm],iz[gridm]),r[gridm]); np.add.at(N,(ia[gridm],iz[gridm]),1)
sa=SA/0.5; sz=SZ/0.5
num=gaussian_filter(S,(sa,sz),mode=('wrap','nearest')); den=gaussian_filter(N,(sa,sz),mode=('wrap','nearest'))
RS=num/np.maximum(den,1e-9)
fa=(th+180)/0.5-0.5; fz=(z-255)/0.5-0.5
a0=np.floor(fa).astype(int); z0=np.floor(fz).astype(int); ta_=fa-a0; tz=fz-z0
a0m=a0%len(ta); a1m=(a0+1)%len(ta); z0c=np.clip(z0,0,len(zg)-1); z1c=np.clip(z0+1,0,len(zg)-1)
rs=(RS[a0m,z0c]*(1-ta_)*(1-tz)+RS[a1m,z0c]*ta_*(1-tz)+RS[a0m,z1c]*(1-ta_)*tz+RS[a1m,z1c]*ta_*tz)
w=np.clip(1-(r-rmin-0.6)/0.9,0,1)*(inward>-0.2)
rec=pocket&((r-rs)>0.35)
w[rec]=0
w[pocket&((r-rs)>0.2)&~rec]*=0.5
w=np.clip(w,0,1)
dr=(rs-r)*w; dr[~np.isfinite(dr)]=0
print('dr max out %.3f in %.3f  p99 %.3f'%(dr.max(),dr.min(),np.percentile(np.abs(dr[w>0]),99)))
pn=p.copy(); pn[:,0]+=u[:,0]*dr; pn[:,1]+=u[:,1]*dr
me.vertices.foreach_set('co',(pn@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
np.savez(W+'/cuff_remesh_post.npz',v=pn,f=tri)

# light Taubin on crescent ends
TANG=0.3; CAP=0.4
p0=pn.copy(); q2=p0[:,:2]-C; th2=np.degrees(np.arctan2(q2[:,1],q2[:,0]))
def angd2(a,b): return np.abs(((a-b+180)%360)-180)
we=np.clip(1-(np.minimum(angd2(th2,-123.5),angd2(th2,22.5))-6)/3,0,1)
e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
deg=np.bincount(e.ravel(),minlength=len(p0)).astype(float); pp=p0.copy()
for it in range(15):
    for lam in (0.5,-0.53):
        s_=np.zeros_like(pp); np.add.at(s_,e[:,0],pp[e[:,1]]); np.add.at(s_,e[:,1],pp[e[:,0]])
        fn=np.cross(pp[tri[:,1]]-pp[tri[:,0]],pp[tri[:,2]]-pp[tri[:,0]]); vn2=np.zeros_like(pp)
        for j in range(3): np.add.at(vn2,tri[:,j],fn)
        vn2/=np.linalg.norm(vn2,axis=1,keepdims=True)+1e-12
        dl=(lam*we)[:,None]*(s_/np.maximum(deg,1)[:,None]-pp); dn=(dl*vn2).sum(1,keepdims=True)*vn2; pp+=dn+TANG*(dl-dn)
dv=pp-p0; dm=np.linalg.norm(dv,axis=1); pp=p0+dv*np.minimum(1,CAP/np.maximum(dm,1e-9))[:,None]
print('ends moved max %.3f'%np.linalg.norm(pp-p0,axis=1).max())
me.vertices.foreach_set('co',(pp@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
np.savez(W+'/cuff_remesh_post.npz',v=pp,f=tri)
