"""Rebuild whole D brim as fresh clean geometry (user 2026-11-16: kill curvature/steps e.g. ear-zone inner edge).
args: <dir> [SIG=4 unused w/ fit] [ST=0.25] [DEG=3]
in also: inner.npz (brim inner edge radius per theta)
in <dir>: rast.npz (top T / bottom B rasters of current D, seated frame, from raster.py), brim_D2.npz (chord L,R,nrm), m3/, sk/
1 outline = raster footprint (+ strip past chord), signed dist, smoothed.
2 top/bottom = normalized gaussian of core values (rim band + old ear pocket excluded) -> smooth, no steps.
3 solid = slab between top/bottom with round bullnose rim (radius = half thickness); marching cubes.
4 trim at tip chord -> flat print back. out brim_R.npz"""
import sys, numpy as np
D=sys.argv[1]; SIG=float(sys.argv[2]) if len(sys.argv)>2 else 4.0; ST=float(sys.argv[3]) if len(sys.argv)>3 else 0.25
DEG=int(sys.argv[4]) if len(sys.argv)>4 else 3
OSIG=float(sys.argv[5]) if len(sys.argv)>5 else 3.0   # outline smoothing mm
sys.path.insert(0,D+"/m3"); sys.path.append(D+"/sk")
import manifold3d as m3
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom
from skimage.measure import marching_cubes
C=np.array([234.30,2.69]); EAR=(-22.0,16.5)
r=np.load(D+"/rast.npz"); T=r["T"]; B=r["B"]; xs=r["xs"]; ys=r["ys"]; st=xs[1]-xs[0]
k=np.load(D+"/brim_D2.npz"); L=k["L"]; R=k["R"]; nrm=k["nrm"]; dv=(R-L)/np.linalg.norm(R-L)
X,Y=np.meshgrid(xs,ys); P=np.dstack([X,Y])
mask=np.isfinite(T)
s_n=(P-L)@nrm; s_t=(P-L)@dv
strip=(s_n<0.5)&(s_n>-10)&(s_t>-1)&(s_t<np.linalg.norm(R-L)+1)
# outer outline = smooth polar curve r_o(theta) about C (kills kinks e.g. L tip), fit to raster footprint
thA=np.degrees(np.arctan2(Y-C[1],X-C[0])); rA=np.hypot(X-C[0],Y-C[1])
from scipy.interpolate import UnivariateSpline
tb=np.arange(-140,30,0.5); ro=np.array([rA[mask&(np.abs(thA-a)<0.3)].max() if (mask&(np.abs(thA-a)<0.3)).any() else np.nan for a in tb])
okb=np.isfinite(ro)&(tb>-127)&(tb<18)          # drop tip ends (chord takes over)
spo=UnivariateSpline(tb[okb],ro[okb],s=okb.sum()*0.15**2)
print("outline fit rms %.2f max %.2f"%(np.sqrt(np.mean((spo(tb[okb])-ro[okb])**2)),np.abs(spo(tb[okb])-ro[okb]).max()))
mask=(rA<spo(np.clip(thA,-132,24)))&((P-L)@nrm>-12)&(thA>-150)&(thA<40)
M2=mask|strip
sd=(distance_transform_edt(M2)-distance_transform_edt(~M2))*st
sd=gaussian_filter(sd,OSIG/st)                     # smooth outline (mm, + inside)
th=np.degrees(np.arctan2(Y-C[1],X-C[0])); rr=np.hypot(X-C[0],Y-C[1])
def nconv(F,w):
    w=w.astype(float); F0=np.where(w>0,F,0.0); W=gaussian_filter(w,SIG/st)
    out=gaussian_filter(F0,SIG/st)/np.maximum(W,1e-12); bad=W<1e-3
    if bad.any():
        idx=distance_transform_edt(bad,return_distances=False,return_indices=True); out=out[idx[0],idx[1]]
    return out
core=mask&(sd>5.0)
earB=(th>EAR[0])&(th<EAR[1])&(rr<72)
# one smooth polynomial surface (deg DEG) fit to OUTER crescent only (no fill, no old lip/pocket) -> extended over fill
ii=np.load(D+"/inner.npz"); riG=np.interp(th,ii["TT"],ii["RI"])
cres=mask&(rr>riG+3)&(sd>4)&(th>-125)&(th<17)
u=(X-260)/60; w=(Y+20)/60; IJ=[(i,j) for i in range(DEG+1) for j in range(DEG+1-i)]
def pfit(F,sel):
    A=np.array([u[sel]**i*w[sel]**j for i,j in IJ]).T; c,*_=np.linalg.lstsq(A,F[sel],rcond=None)
    full=sum(ck*u**i*w**j for ck,(i,j) in zip(c,IJ)); print("  fit rms %.2f"%np.sqrt(((full[sel]-F[sel])**2).mean())); return full
Ts=pfit(T,cres); Bs=pfit(B,cres&~earB)
vis=mask&(sd>3)&(s_n>0)&~((rr<75)&(s_n<40))
print("top dev vs old (outer brim, sd>3): p95 %.2f max %.2f"%(np.nanpercentile(np.abs(Ts-T)[vis],95),np.nanmax(np.abs(Ts-T)[vis])))
print("bottom dev p95 %.2f"%np.nanpercentile(np.abs(Bs-B)[vis&~earB],95))
Mz=(Ts+Bs)/2; H=np.maximum((Ts-Bs)/2,0.5)
print("thickness min %.2f med %.2f"%((2*H)[M2].min(),np.median((2*H)[M2])))
z0=np.floor(np.nanmin(Bs[M2]))-2; z1=np.ceil(np.nanmax(Ts[M2]))+2; zs=np.arange(z0,z1+1e-9,ST)
# crop xy
J,I=np.nonzero(sd>-3); j0,j1,i0,i1=max(J.min()-2,0),J.max()+3,max(I.min()-2,0),I.max()+3
sd_=sd[j0:j1,i0:i1]; Mz_=Mz[j0:j1,i0:i1]; H_=H[j0:j1,i0:i1]
F=np.empty((sd_.shape[0],sd_.shape[1],len(zs)),np.float32)
for kz,z in enumerate(zs):
    dz=np.abs(z-Mz_)
    a=dz-H_; b=np.sqrt((H_-sd_)**2+dz**2)-H_
    F[:,:,kz]=np.where(sd_>=H_,a,b)
vv,ff,_,_=marching_cubes(F,0.0,spacing=(st,st,ST))
vw=np.c_[vv[:,1]+xs[i0], vv[:,0]+ys[j0], vv[:,2]+z0]
ff=ff[:,::-1]
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
Mn=man(vw,ff)
if Mn.status()!=m3.Error.NoError or Mn.volume()<=0: Mn=man(vw,ff[:,::-1])
print("mc status",Mn.status(),"vol %.0f"%Mn.volume())
Res=Mn.trim_by_plane([float(nrm[0]),float(nrm[1]),0.0],float(nrm@L))
parts=sorted(Res.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),1) for p in parts[:4]])
Res=parts[0]; mo=Res.to_mesh(); rv=np.array(mo.vert_properties)[:,:3]; rf=np.array(mo.tri_verts)
print("final vol %.0f verts %d genus %d"%(Res.volume(),len(rv),Res.genus()))
fa=rv[rf[:,1]]-rv[rf[:,0]]; fb=rv[rf[:,2]]-rv[rf[:,0]]; fn=np.cross(fa,fb); A=np.linalg.norm(fn,axis=1)/2; fn/=2*A[:,None]+1e-12
cd=fn@np.array([-nrm[0],-nrm[1],0.0]); dist=(rv[rf].mean(1)[:,:2]-L)@nrm
back=(cd>0.999)&(dist<0.05)
print("back face %.0f mm2 | overhang>45 standing on back %.0f mm2"%(A[back].sum(),A[(cd>np.cos(np.radians(45)))&~back].sum()))
np.savez(D+"/brim_R.npz",v=rv,f=rf,nrm=nrm,L=L,R=R)
