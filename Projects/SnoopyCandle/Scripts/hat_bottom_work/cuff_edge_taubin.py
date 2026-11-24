import bpy, numpy as np
W=r'__W__'
o=bpy.data.objects['HatCuff']; me=o.data; M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); p0=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
np.savez(W+'/cuff_pre_edge.npz',v=p0)
me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); tri=t.reshape(-1,3)
e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
C=np.array([234.3045,2.6945])+np.array(o.location)[:2]-np.array([240.71409606933594,0.0])
q=p0[:,:2]-C; r=np.hypot(q[:,0],q[:,1]); th=np.degrees(np.arctan2(q[:,1],q[:,0])); z=p0[:,2]
def angd(a,b): return np.abs(((a-b+180)%360)-180)
ta=((th+180)//1).astype(int)%360
ztop=np.full(360,-1e9); zbot=np.full(360,1e9); rmin=np.full(360,1e9)
np.maximum.at(ztop,ta,z); np.minimum.at(zbot,ta,z); np.minimum.at(rmin,ta,r)
zt=ztop[ta]; zb=zbot[ta]; rm=rmin[ta]
innerish=np.clip(1-(r-rm-3.0)/2.0,0,1)
edge=np.maximum(np.clip(1-(zt-z-4.0)/1.5,0,1),np.clip(1-(z-zb-4.0)/1.5,0,1))*innerish
pd=np.minimum(angd(th,70),angd(th,-170)); pocket=np.clip(1-(pd-3.0)/2.0,0,1)*np.clip(1-(np.maximum(273-z,z-289))/2.0,0,1)
deg=np.bincount(e.ravel(),minlength=n).astype(float)
def taubin(p,wt,its,tang,cap):
    pp=p.copy()
    for it in range(its):
        for lam in (0.5,-0.53):
            s=np.zeros_like(pp); np.add.at(s,e[:,0],pp[e[:,1]]); np.add.at(s,e[:,1],pp[e[:,0]])
            fn=np.cross(pp[tri[:,1]]-pp[tri[:,0]],pp[tri[:,2]]-pp[tri[:,0]]); vn=np.zeros_like(pp)
            for j in range(3): np.add.at(vn,tri[:,j],fn)
            vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
            dl=(lam*wt)[:,None]*(s/np.maximum(deg,1)[:,None]-pp); dn=(dl*vn).sum(1,keepdims=True)*vn; pp+=dn+tang*(dl-dn)
    dv=pp-p; dm=np.linalg.norm(dv,axis=1); return p+dv*np.minimum(1,cap/np.maximum(dm,1e-9))[:,None]
p1=taubin(p0,edge*(1-pocket),__IT1__,0.4,__CAP1__)
p2=taubin(p1,(1-pocket)*1.0,__IT2__,0.3,0.3)
d1=np.linalg.norm(p1-p0,axis=1); d2=np.linalg.norm(p2-p1,axis=1)
print('edge verts',(edge>0.5).sum(),'edge move max %.3f p99 %.3f | global max %.3f'%(d1.max(),np.percentile(d1[edge>0.5],99),d2.max()))
me.vertices.foreach_set('co',(p2@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
