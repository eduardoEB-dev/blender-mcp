"""Brim step 2: vertical cut through smooth LOWER inner crease (inner edge of underside) of brim.
args: <dir> [s_r]  dir has brim_cut.npz (step-1 result, world, brim at -167 Y), ear_keep.json, m3/.
crease r_b(theta) = p10 radius of underside faces (nz<-0.85) per 1 deg, smoothing spline.
removes r < r_b(theta) (all z). Ear zone (theta of ear_keep picks +-1.2 deg) NOT cut."""
import sys, json, numpy as np
D=sys.argv[1]; SR=float(sys.argv[2]) if len(sys.argv)>2 else 0.25
sys.path.insert(0, D+"/m3"); import manifold3d as m3
from scipy.interpolate import UnivariateSpline
d=np.load(D+"/brim_cut.npz"); v=d["v"]; f=d["f"]
E=np.array(json.load(open(D+"/ear_keep.json")))
C=np.array([234.30,2.69-167])
def pol(p): q=p[:,:2]-C; return np.degrees(np.arctan2(q[:,1],q[:,0])), np.hypot(*q.T)
te,_=pol(E); EA,EB=te.min()-1.2, te.max()+1.2
fc=v[f].mean(1); tf,rf=pol(fc)
fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
tv,rv=pol(v)
T=[];RB=[]
for t0 in np.arange(np.floor(tv.min())+1, np.ceil(tv.max()), 1.0):
    if EA-3<t0<EB+3: continue
    m=(np.abs(tf-t0)<0.6); rin=rv[np.abs(tv-t0)<0.6].min()
    u=m&(fn[:,2]<-0.85)&(rf<rin+15)
    if u.sum()<5: continue
    T.append(t0); RB.append(np.percentile(rf[u],10))
T=np.array(T); RB=np.array(RB)
segs=[(T<EA),(T>EB)]
def sweep(t0,t1,rfun,step=0.25):
    TT=np.arange(t0,t1+1e-9,step); V=[]
    for t in TT:
        r=float(rfun(t)); c,s=np.cos(np.radians(t)),np.sin(np.radians(t))
        for rr,z in ((5,240),(r,240),(r,300),(5,300)): V.append((C[0]+rr*c,C[1]+rr*s,z))
    V=np.array(V); n=len(TT); F=[]
    for i in range(n-1):
        a,b=4*i,4*(i+1)
        for k in range(4):
            k2=(k+1)%4; F+=[(a+k,b+k,b+k2),(a+k,b+k2,a+k2)]
    e=4*(n-1); F+=[(0,1,2),(0,2,3),(e,e+2,e+1),(e,e+3,e+2)]
    F=np.array(F,np.uint32)
    M=m3.Manifold(m3.Mesh(vert_properties=V.astype(np.float32),tri_verts=F))
    if M.volume()<=0: M=m3.Manifold(m3.Mesh(vert_properties=V.astype(np.float32),tri_verts=F[:,::-1].copy()))
    return M, TT
cutters=[]; curve=[]
# left segment: brim start .. EA ; right: EB .. brim end
for msk,(t0,t1) in zip(segs,((-145.0,EA),(EB,35.0))):
    tt,rr=T[msk],RB[msk]
    k=3 if len(tt)>6 else 1
    sp=UnivariateSpline(tt,rr,k=k,s=len(tt)*SR**2)
    print("seg %.1f..%.1f n %d resid max %.2f rms %.2f"%(t0,t1,len(tt),np.abs(sp(tt)-rr).max(),np.sqrt(np.mean((sp(tt)-rr)**2))))
    rfun=lambda t,sp=sp,a=tt[0],b=tt[-1]: sp(np.clip(t,a,b))
    M,TT=sweep(t0,t1,rfun); print("  cutter vol %.0f %s"%(M.volume(),M.status())); cutters.append(M)
    curve+= [(t,float(rfun(t))) for t in TT]
B=m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32),tri_verts=f.astype(np.uint32)))
R=B
for M in cutters: R=R-M
parts=sorted(R.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),2) for p in parts[:5]])
R=parts[0]; mo=R.to_mesh(); rv2=np.array(mo.vert_properties)[:,:3]; rf2=np.array(mo.tri_verts)
print("result vol %.1f removed %.1f mm3 verts %d genus %d"%(R.volume(),B.volume()-R.volume(),len(rv2),R.genus()))
from scipy.spatial import cKDTree
print("ear picks still on mesh (max dist) %.4f"%cKDTree(rv2).query(E)[0].max())
np.savez(D+"/brim_cut2.npz",v=rv2,f=rf2); np.save(D+"/lower_curve.npy",np.array(curve))
print("ear zone",round(EA,1),round(EB,1))
