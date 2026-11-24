"""Brim step 1: cut _SC_Piece above smooth crease curve (user picks Parts/Brim.md line 4).
args: <dir> [s_r s_z]  dir has brim_moved.npz (world verts, brim at -167 Y) + picks.json + m3/ (manifold3d)
cut = per theta, everything z > zc(theta) (spline through picks, follows pick curvature); ends held flat."""
import sys, json, numpy as np
D=sys.argv[1]; SR=float(sys.argv[2]) if len(sys.argv)>2 else 0.08; SZ=float(sys.argv[3]) if len(sys.argv)>3 else 0.06
sys.path.insert(0, D+"/m3"); import manifold3d as m3
from scipy.interpolate import UnivariateSpline
d=np.load(D+"/brim_moved.npz"); v=d["v"]; f=d["f"]
P=np.array(json.load(open(D+"/picks.json")))
C=np.array([234.30,2.69-167])
q=P[:,:2]-C; tp=np.degrees(np.arctan2(q[:,1],q[:,0])); rp=np.hypot(*q.T); zp=P[:,2]
o=np.argsort(tp); tp,rp,zp=tp[o],rp[o],zp[o]
_,ix=np.unique(np.round(tp,2),return_index=True); tp,rp,zp=tp[ix],rp[ix],zp[ix]
sr=UnivariateSpline(tp,rp,k=3,s=len(tp)*SR**2); sz=UnivariateSpline(tp,zp,k=3,s=len(tp)*SZ**2)
print("fit resid r max %.3f rms %.3f | z max %.3f rms %.3f"%(np.abs(sr(tp)-rp).max(),np.sqrt(np.mean((sr(tp)-rp)**2)),np.abs(sz(tp)-zp).max(),np.sqrt(np.mean((sz(tp)-zp)**2))))
T=np.arange(-140,30.01,0.25); Tc=np.clip(T,tp[0],tp[-1]); ZC=sz(Tc)
R0,R1,ZT=10.0,140.0,320.0
# sweep quad section (R0,zc)-(R1,zc)-(R1,ZT)-(R0,ZT)
V=[];n=len(T)
for t,zc in zip(np.radians(T),ZC):
    c,s=np.cos(t),np.sin(t)
    for r,z in ((R0,zc),(R1,zc),(R1,ZT),(R0,ZT)):
        V.append((C[0]+r*c,C[1]+r*s,z))
V=np.array(V); F=[]
for i in range(n-1):
    a,b=4*i,4*(i+1)
    for k in range(4):
        k2=(k+1)%4; F+= [(a+k,b+k,b+k2),(a+k,b+k2,a+k2)]
F+= [(0,1,2),(0,2,3)]; e=4*(n-1); F+= [(e,e+2,e+1),(e,e+3,e+2)]
F=np.array(F,dtype=np.uint32)
def man(v,f):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
cut=man(V,F)
if cut.volume()<0: cut=man(V,F[:,::-1])
print("cutter vol %.0f status %s"%(cut.volume(),cut.status()))
B=man(v,f); print("brim vol %.1f genus %d"%(B.volume(),B.genus()))
R=B-cut
parts=R.decompose(); parts=sorted(parts,key=lambda p:-p.volume())
print("shells",[round(p.volume(),2) for p in parts[:6]])
R=parts[0]
mo=R.to_mesh(); rv=np.array(mo.vert_properties)[:,:3]; rf=np.array(mo.tri_verts)
print("result vol %.1f removed %.1f mm3, verts %d tris %d genus %d"%(R.volume(),B.volume()-R.volume(),len(rv),len(rf),R.genus()))
np.savez(D+"/brim_cut.npz",v=rv,f=rf)
np.save(D+"/crease_curve.npy",np.c_[T,sr(Tc),ZC])
