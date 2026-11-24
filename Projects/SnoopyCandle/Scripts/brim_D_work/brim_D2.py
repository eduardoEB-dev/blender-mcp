"""D brim v2 (user 2026-11-16): crescent + flat fill tip-to-tip, SAME height as brim (no raised block).
args: <dir> [CLR=0.2] [SKIN=1.2] [OVL=1.0]
in <dir>: brim_s.npz (smoothed brim world, at -167 Y), hf.npz (top-down head+ears heights, seated), m3/ (manifold3d)
fill top/bottom z = brim inner-edge top/bottom at same theta (about candle ctr C), carried along rays from C.
ear zone bottom interpolated across. Where head+CLR+SKIN > top -> top raised locally (smooth bump, hidden by hat).
then trim at tip chord (flat print back), minus obstacle heightfield (+CLR) -> drops straight down onto head.
out brim_D2.npz (seated world)."""
import sys, numpy as np
D=sys.argv[1]; CLR=float(sys.argv[2]) if len(sys.argv)>2 else 0.2
SKIN=float(sys.argv[3]) if len(sys.argv)>3 else 1.2
OVL=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
BUMP=int(sys.argv[5]) if len(sys.argv)>5 else 1   # 0 = flat top, no head bump
CUT=int(sys.argv[6]) if len(sys.argv)>6 else 1    # 0 = no head/ear cut (boolean later)
sys.path.insert(0,D+"/m3"); import manifold3d as m3
from scipy.ndimage import maximum_filter, gaussian_filter
from scipy.interpolate import UnivariateSpline
C=np.array([234.30,2.69]); EAR=(-21.0,15.5)
d=np.load(D+"/brim_s.npz"); v=d["v"].copy(); f=d["f"]; v[:,1]+=167
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
def hfsolid(xs,ys,top,zb):
    ny,nx=top.shape; X,Y=np.meshgrid(xs,ys)
    V=np.vstack([np.c_[X.ravel(),Y.ravel(),top.ravel()],np.c_[X.ravel(),Y.ravel(),zb.ravel()]]); N=nx*ny
    idx=np.arange(N).reshape(ny,nx); a=idx[:-1,:-1].ravel(); b=idx[:-1,1:].ravel(); c=idx[1:,1:].ravel(); e=idx[1:,:-1].ravel()
    F=[np.c_[a,b,c],np.c_[a,c,e],np.c_[a+N,c+N,b+N],np.c_[a+N,e+N,c+N]]
    for s in (idx[0,:],idx[:,-1],idx[-1,::-1],idx[::-1,0]):
        p=s[:-1]; q=s[1:]; F+=[np.c_[p,q+N,q],np.c_[p,p+N,q+N]]
    F=np.vstack(F); O=man(V,F)
    if O.volume()<=0 or O.status()!=m3.Error.NoError: O=man(V,F[:,::-1])
    return O
B=man(v,f); print("brim vol %.0f"%B.volume())
q=v[:,:2]-C; t=np.degrees(np.arctan2(q[:,1],q[:,0])); r=np.hypot(*q.T)
tL,tR=t.min(),t.max()
L=v[t<tL+0.7,:2].mean(0); R=v[t>tR-0.7,:2].mean(0)
dv=(R-L)/np.linalg.norm(R-L); nrm=np.array([dv[1],-dv[0]])
if (C-L)@nrm>0: nrm=-nrm
print("tips L",L.round(2),"R",R.round(2))
# inner edge profile per 0.5 deg
TT=np.arange(np.ceil(tL),np.floor(tR)+0.01,0.5); RI=[];ZT=[];ZB=[]
for a in TT:
    m=np.abs(t-a)<0.6; ri=r[m].min(); e=m&(r<ri+OVL+0.5)
    RI.append(ri); ZT.append(v[e,2].max()); ZB.append(v[e,2].min())
RI=np.array(RI); ZT=np.array(ZT); ZB=np.array(ZB)
ok=~((TT>EAR[0])&(TT<EAR[1]))
spT=UnivariateSpline(TT,ZT,s=len(TT)*0.02**2*25); spB=UnivariateSpline(TT[ok],ZB[ok],s=ok.sum()*0.05)
print("top spline rms %.2f"%np.sqrt(np.mean((spT(TT)-ZT)**2)))
poly=[C+(ri+OVL)*np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]) for a,ri in zip(TT,RI)]
poly=np.vstack([poly,R-2*nrm,L-2*nrm])
ar=0.5*np.sum(poly[:,0]*np.roll(poly[:,1],-1)-np.roll(poly[:,0],-1)*poly[:,1])
if ar<0: poly=poly[::-1]
prism=m3.Manifold.extrude(m3.CrossSection([poly.tolist()]),120.0).translate([0,0,200.0])
# fill heightfields on obstacle grid
h=np.load(D+"/hf.npz"); T=h["T"]; xs=h["xs"]; ys=h["ys"]; st=xs[1]-xs[0]
X,Y=np.meshgrid(xs,ys); th=np.degrees(np.arctan2(Y-C[1],X-C[0])); thc=np.clip(th,tL,tR)
top=spT(thc); bot=spB(thc)-0.3
# harmonic (Laplace) fill: Dirichlet = inner-edge values (cells outside arc), Neumann at chord side
import scipy.sparse as sp, scipy.sparse.linalg as spl
rr=np.hypot(X-C[0],Y-C[1]); riG=np.interp(thc,TT,RI)
U=(((np.c_[X.ravel(),Y.ravel()]-L)@nrm>-3).reshape(X.shape))&(rr<riG+OVL+1)   # unknowns
ny_,nx_=X.shape; uid=-np.ones(X.shape,int); uid[U]=np.arange(U.sum())
def harm(B0):
    rows=[];cols=[];vals=[];rhs=np.zeros(U.sum()); diag=np.zeros(U.sum())
    J,I=np.nonzero(U); k_=uid[J,I]
    for dj,di in ((0,1),(0,-1),(1,0),(-1,0)):
        j2=np.clip(J+dj,0,ny_-1); i2=np.clip(I+di,0,nx_-1); inb=(J+dj>=0)&(J+dj<ny_)&(I+di>=0)&(I+di<nx_)
        unk=inb&U[j2,i2]; dir_=inb&~U[j2,i2]&(rr[j2,i2]>=riG[j2,i2])   # arc side = fixed
        diag+=unk|dir_; rows+=list(k_[unk]); cols+=list(uid[j2[unk],i2[unk]]); vals+=[-1.0]*unk.sum()
        np.add.at(rhs,k_[dir_],B0[j2[dir_],i2[dir_]])
    A=sp.csr_matrix((np.r_[vals,diag],(np.r_[rows,np.arange(len(diag))],np.r_[cols,np.arange(len(diag))])))
    out=B0.copy(); out[U]=spl.spsolve(A.tocsc(),rhs); return out
top=harm(top); bot=harm(bot)
k=int(np.ceil(CLR/st))*2+1
Ob=np.where(np.isnan(T),150.0,T); Ob=maximum_filter(Ob,size=k)+CLR
inreg=((np.c_[X.ravel(),Y.ravel()]-L)@nrm>-2).reshape(X.shape)&(np.hypot(X-C[0],Y-C[1])<(np.interp(thc,TT,RI)+OVL+1))
need=np.where(inreg,np.maximum(0,Ob+SKIN-top),0)
bump=gaussian_filter(maximum_filter(need,size=int(4/st)),sigma=2.0/st)
bump=np.maximum(bump*1.15,need)
print("bump max %.2f mm, area %.0f mm2"%(bump.max(),(bump>0.05).sum()*st*st))
if BUMP: top=top+bump
FH=hfsolid(xs,ys,top,bot)
filler=FH^prism; print("filler vol %.0f"%filler.volume())
Dm=(B+filler).trim_by_plane([float(nrm[0]),float(nrm[1]),0.0],float(nrm@L))
O=hfsolid(xs,ys,Ob,np.full_like(Ob,140.0))
Res=Dm-O if CUT else Dm
parts=sorted(Res.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),1) for p in parts[:5]])
Res=parts[0]; mo=Res.to_mesh(); rv=np.array(mo.vert_properties)[:,:3]; rf=np.array(mo.tri_verts)
print("final vol %.0f verts %d genus %d"%(Res.volume(),len(rv),Res.genus()))
# thin check: fill thickness over obstacle
thk=np.where(inreg,top-np.maximum(bot,Ob),np.nan); print("min fill thickness %.2f"%np.nanmin(thk))
fa=rv[rf[:,1]]-rv[rf[:,0]]; fb=rv[rf[:,2]]-rv[rf[:,0]]; fn=np.cross(fa,fb); A=np.linalg.norm(fn,axis=1)/2; fn/=2*A[:,None]+1e-12
down=np.array([-nrm[0],-nrm[1],0.0]); cd=fn@down; dist=(rv[rf].mean(1)[:,:2]-L)@nrm
back=(cd>0.999)&(dist<0.05)
print("back face %.0f mm2 | overhang>45 standing on back %.0f mm2"%(A[back].sum(),A[(cd>np.cos(np.radians(45)))&~back].sum()))
np.savez(D+"/brim_D2.npz",v=rv,f=rf,nrm=nrm,L=L,R=R)
