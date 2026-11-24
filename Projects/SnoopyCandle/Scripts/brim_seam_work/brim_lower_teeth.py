"""Brim step 2b: trim teeth hanging below underside along new vertical inner wall.
args: <dir> [band] ; in: brim_cut2.npz + lower_curve.npy (from brim_lower_cut.py), m3/. out brim_cut3.npz
z_u(theta) = median underside z at 1-3 mm out from wall (spline); removes z<z_u for r in [r_b-2, r_b+band]."""
import sys, numpy as np
D=sys.argv[1]; BAND=float(sys.argv[2]) if len(sys.argv)>2 else 1.5
sys.path.insert(0, D+"/m3"); import manifold3d as m3
from scipy.interpolate import UnivariateSpline
d=np.load(D+"/brim_cut2.npz"); v=d["v"]; f=d["f"]; cu=np.load(D+"/lower_curve.npy")
C=np.array([234.30,2.69-167])
fc=v[f].mean(1); q=fc[:,:2]-C; tf=np.degrees(np.arctan2(q[:,1],q[:,0])); rf=np.hypot(*q.T)
fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
gap=np.where(np.diff(cu[:,0])>1)[0][0]; segs=[cu[:gap+1],cu[gap+1:]]
def sweep(TT,RA,RB,ZA,ZB):
    V=[]
    for t,ra,rb,za,zb in zip(TT,RA,RB,ZA,ZB):
        c,s=np.cos(np.radians(t)),np.sin(np.radians(t))
        for rr,z in ((ra,za),(rb,za),(rb,zb),(ra,zb)): V.append((C[0]+rr*c,C[1]+rr*s,z))
    V=np.array(V); n=len(TT); F=[]
    for i in range(n-1):
        a,b=4*i,4*(i+1)
        for k in range(4):
            k2=(k+1)%4; F+=[(a+k,b+k,b+k2),(a+k,b+k2,a+k2)]
    e=4*(n-1); F+=[(0,1,2),(0,2,3),(e,e+2,e+1),(e,e+3,e+2)]; F=np.array(F,np.uint32)
    M=m3.Manifold(m3.Mesh(vert_properties=V.astype(np.float32),tri_verts=F))
    if M.volume()<=0: M=m3.Manifold(m3.Mesh(vert_properties=V.astype(np.float32),tri_verts=F[:,::-1].copy()))
    return M
B=m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32),tri_verts=f.astype(np.uint32))); R=B
for sg in segs:
    rb=np.interp(tf,sg[:,0],sg[:,1]); dr=rf-rb
    T=[];Z=[]
    for t0 in np.arange(np.ceil(sg[0,0]),sg[-1,0],1.0):
        k=(np.abs(tf-t0)<0.6)&(dr>1)&(dr<3)&(fn[:,2]<-0.9)&(fc[:,2]<273)
        if k.sum()>=1: T.append(t0); Z.append(np.median(fc[k,2]))
    T=np.array(T); Z=np.array(Z)
    sp=UnivariateSpline(T,Z,k=3 if len(T)>6 else 1,s=len(T)*0.05**2)
    print("seg %.1f..%.1f n %d zu resid max %.3f"%(sg[0,0],sg[-1,0],len(T),np.abs(sp(T)-Z).max()))
    TT=sg[:,0]; zu=sp(np.clip(TT,T[0],T[-1]))
    R=R-sweep(TT,sg[:,1]-2,sg[:,1]+BAND,np.full(len(TT),240.0),zu)
parts=sorted(R.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),3) for p in parts[:5]])
R=parts[0]; mo=R.to_mesh(); rv=np.array(mo.vert_properties)[:,:3]; rt=np.array(mo.tri_verts)
print("vol %.1f removed %.2f mm3 verts %d genus %d"%(R.volume(),B.volume()-R.volume(),len(rv),R.genus()))
np.savez(D+"/brim_cut3.npz",v=rv,f=rt)
