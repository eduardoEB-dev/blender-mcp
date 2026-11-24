"""D-shape brim. args: <dir> [CLR=0.2]
in: brim_s.npz (smoothed brim world, at -167 Y), hf.npz (top-down obstacle heights head+ears, seated frame), m3/
1 seat brim (+167 Y). 2 filler = hull(brim) ∩ prism(inner region: inner edge+0.5 .. tip chord).
3 D = (brim ∪ filler) trimmed at tip chord plane (vertical) -> flat print back.
4 minus obstacle solid = heightfield (3x3 max filter = lateral CLR, +CLR z) down to z200 -> brim drops straight on;
  ear guide -> vertical hole. out brim_D.npz (seated world) + stats."""
import sys, numpy as np
D=sys.argv[1]; CLR=float(sys.argv[2]) if len(sys.argv)>2 else 0.2
ZTOP=float(sys.argv[3]) if len(sys.argv)>3 else 284.6   # raised fill top (candle floor 285.6 - ~1)
RCAP=float(sys.argv[4]) if len(sys.argv)>4 else 57.0     # raised fill radius (hat outer wall >=59)
sys.path.insert(0,D+"/m3"); import manifold3d as m3
from scipy.ndimage import maximum_filter
C=np.array([234.30,2.69])
d=np.load(D+"/brim_s.npz"); v=d["v"].copy(); f=d["f"]; v[:,1]+=167
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
B=man(v,f); print("brim vol %.0f"%B.volume())
q=v[:,:2]-C; t=np.degrees(np.arctan2(q[:,1],q[:,0])); r=np.hypot(*q.T)
tL,tR=t.min(),t.max()
L=v[t<tL+0.7,:2].mean(0); R=v[t>tR-0.7,:2].mean(0)
dvec=(R-L)/np.linalg.norm(R-L); nrm=np.array([dvec[1],-dvec[0]])
if (C-L)@nrm>0: nrm=-nrm          # nrm points away from candle center (brim side)
print("tips L",L.round(2),"R",R.round(2),"chord len %.1f, dist from ctr %.1f"%(np.linalg.norm(R-L),-(C-L)@nrm))
# inner edge polygon
TT=np.arange(np.ceil(tL),np.floor(tR)+0.01,0.5); poly=[]
for a in TT:
    m=np.abs(t-a)<0.6; ri=r[m].min()+0.5
    poly.append(C+ri*np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]))
poly=np.array(poly)
# close with chord, shifted 2 mm past chord (toward center) so trim plane does final cut
poly=np.vstack([poly, R-2*nrm, L-2*nrm])
area=0.5*np.sum(poly[:,0]*np.roll(poly[:,1],-1)-np.roll(poly[:,0],-1)*poly[:,1])
if area<0: poly=poly[::-1]
cs=m3.CrossSection([poly.tolist()])
prism=m3.Manifold.extrude(cs,160.0).translate([0,0,200.0])
H=m3.Manifold.hull_points(v.astype(np.float32).tolist()) if hasattr(m3.Manifold,"hull_points") else B.hull()
filler=H^prism
raised=prism^m3.Manifold.cylinder(ZTOP-200.0,RCAP,RCAP,512).translate([C[0],C[1],200.0])
filler=filler+raised
print("filler vol %.0f"%filler.volume())
Dm=(B+filler)
# keep brim side of chord: dot(nrm,p) >= dot(nrm,L)
Dm=Dm.trim_by_plane([float(nrm[0]),float(nrm[1]),0.0], float(nrm@L))
print("D vol %.0f"%Dm.volume())
# obstacle heightfield solid
h=np.load(D+"/hf.npz"); T=h["T"]; xs=h["xs"]; ys=h["ys"]; st=xs[1]-xs[0]
k=int(np.ceil(CLR/st))*2+1
Tf=np.where(np.isnan(T),190.0,T); Tf=maximum_filter(Tf,size=k)+CLR
ny,nx=Tf.shape; X,Y=np.meshgrid(xs,ys)
top=np.c_[X.ravel(),Y.ravel(),Tf.ravel()]; bot=np.c_[X.ravel(),Y.ravel(),np.full(nx*ny,180.0)]
V=np.vstack([top,bot]); N=nx*ny; idx=np.arange(N).reshape(ny,nx)
a=idx[:-1,:-1].ravel(); b=idx[:-1,1:].ravel(); c=idx[1:,1:].ravel(); e=idx[1:,:-1].ravel()
F=[np.c_[a,b,c],np.c_[a,c,e],np.c_[a+N,c+N,b+N],np.c_[a+N,e+N,c+N]]
def side(ix):
    ix=np.asarray(ix); p=ix[:-1]; q2=ix[1:]
    return [np.c_[p,q2+N,q2],np.c_[p,p+N,q2+N]]
for s_ in (idx[0,:], idx[:,-1], idx[-1,::-1], idx[::-1,0]): F+=side(s_)
F=np.vstack(F)
O=man(V,F)
if O.volume()<0 or O.status()!=m3.Error.NoError:
    O=man(V,F[:,::-1])
print("obstacle solid vol %.0f status %s"%(O.volume(),O.status()))
Res=Dm-O
parts=sorted(Res.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),1) for p in parts[:5]])
Res=parts[0]; mo=Res.to_mesh(); rv=np.array(mo.vert_properties)[:,:3]; rf=np.array(mo.tri_verts)
print("final vol %.0f verts %d genus %d"%(Res.volume(),len(rv),Res.genus()))
# print check: standing on back, down = -nrm (horizontal). overhang = faces whose normal·(-nrm) > cos45, excluding the back face
fa=rv[rf[:,1]]-rv[rf[:,0]]; fb=rv[rf[:,2]]-rv[rf[:,0]]; fn=np.cross(fa,fb); A=np.linalg.norm(fn,axis=1)/2; fn/=2*A[:,None]+1e-12
down=np.array([-nrm[0],-nrm[1],0.0]); cd=fn@down; dist=(rv[rf].mean(1)[:,:2]-L)@nrm
back=(cd>0.999)&(dist<0.05)
ov=(cd>np.cos(np.radians(45)))&~back
print("back face %.0f mm2 | overhang>45 when standing on back: %.0f mm2 (>60deg: %.0f)"%(A[back].sum(),A[ov].sum(),A[(cd>0.5)&~back].sum()))
cen=rv[rf].mean(1); 
if ov.any(): print("  overhang z %.1f..%.1f, dist from back %.1f..%.1f"%(cen[ov,2].min(),cen[ov,2].max(),dist[ov].min(),dist[ov].max()))
np.savez(D+"/brim_D.npz",v=rv,f=rf,nrm=nrm,L=L,R=R)
