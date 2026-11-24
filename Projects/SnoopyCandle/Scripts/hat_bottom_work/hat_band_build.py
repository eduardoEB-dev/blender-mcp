# Hat bottom rebuild. py build.py <dir> [CLR=0.2] [ZK=282] [SIG=4]
# keep hat z>=ZK; below = lofted solid (outline raw at ZK -> smoothed by ZK-4), bottom = plane fit to cuff bottom,
# minus head(offset CLR) , minus cuff swept up from below, minus glue-key slots (open down). ears ignored.
import sys,time,numpy as np
D=sys.argv[1]; CLR=float(sys.argv[2]) if len(sys.argv)>2 else 0.2; ZK=float(sys.argv[3]) if len(sys.argv)>3 else 282.0
SIG=float(sys.argv[4]) if len(sys.argv)>4 else 4.0
CSIG=float(sys.argv[5]) if len(sys.argv)>5 else 3.0
sys.path.insert(0,D+'/m3'); import manifold3d as m3
C=np.array([234.3045,2.6945])
def ld(n): d=np.load(f'{D}/{n}.npz'); return d['v'],d['f']
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
H=man(*ld('_SC_Rest')); CF=man(*ld('HatCuff')); DG=man(*ld('PlushDog'))
big=1000
# outline at ZK+0.5 (outer loop), polar
NA=1440; th=np.linspace(-np.pi,np.pi,NA,endpoint=False); dirs=np.c_[np.cos(th),np.sin(th)]
def rpolar(o,z):
    r=np.full(NA,np.nan)
    for p in o.slice(z).to_polygons():
        q=np.array(p)-C; a=q; e=np.roll(q,-1,0)-q
        for i,d in enumerate(dirs):
            den=d[0]*e[:,1]-d[1]*e[:,0]
            with np.errstate(all='ignore'):
                s=(a[:,0]*e[:,1]-a[:,1]*e[:,0])/den; u=(a[:,0]*d[1]-a[:,1]*d[0])/den
            ok=(u>=0)&(u<=1)&(s>0)
            if ok.any(): r[i]=np.nanmax([r[i],s[ok].max()])
    return r
r_raw=rpolar(H,ZK+0.5); print('raw r',np.nanmin(r_raw).round(2),np.nanmax(r_raw).round(2),'nan',np.isnan(r_raw).sum())
dd=np.degrees(th)
for ka in (70.0,-170.0):
    m=np.abs(((dd-ka+180)%360)-180)<2.5; i0=np.where(~m)[0]
    r_raw=r_raw.copy(); r_raw[m]=np.interp(dd[m], dd[i0], r_raw[i0], period=360)
# circular gaussian smoothing (SIG deg)
k=np.arange(-NA//2,NA//2); g=np.exp(-0.5*(k*360/NA/SIG)**2); g/=g.sum()
r_s=np.real(np.fft.ifft(np.fft.fft(r_raw)*np.fft.fft(np.fft.ifftshift(g))))
print('smooth dev max %.2f'%np.abs(r_s-r_raw).max())
# rim plane fit to cuff bottom
cv,cfc=ld('HatCuff'); q=cv[:,:2]-C; ca=np.arctan2(q[:,1],q[:,0])
bins=np.linspace(-np.pi,np.pi,181); P=[]
for i in range(180):
    m=(ca>=bins[i])&(ca<bins[i+1])
    if m.sum()>5: j=np.argmin(cv[m,2]); P.append(cv[m][j])
P=np.array(P); P=P[P[:,2]<263.8]; A=np.c_[np.ones(len(P)),P[:,0]-C[0],P[:,1]-C[1]]; cz=np.linalg.lstsq(A,P[:,2],rcond=None)[0]
res=np.abs(A@cz-P[:,2]); P=P[res<0.6]; A=np.c_[np.ones(len(P)),P[:,0]-C[0],P[:,1]-C[1]]; cz=np.linalg.lstsq(A,P[:,2],rcond=None)[0]
print('rim plane z=%.3f + %.4f dx + %.4f dy ; fit resid max %.2f'%(cz[0],cz[1],cz[2],np.abs(A@cz-P[:,2]).max()))
print('rim z at deg -90,-45,0,20:',[round(cz[0]+cz[1]*62*np.cos(np.radians(a))+cz[2]*62*np.sin(np.radians(a)),2) for a in (-90,-45,0,20)])
def zrim(xy): return cz[0]+cz[1]*(xy[...,0]-C[0])+cz[2]*(xy[...,1]-C[1])
# cuff inner radius (below ZK) -> lower outline never outside cuff
qa=np.degrees(ca); cr=np.hypot(q[:,0],q[:,1]); rc=np.full(NA,np.inf)
mz=cv[:,2]<ZK+0.5; bi=((qa[mz]+180)/360*NA).astype(int)%NA
np.minimum.at(rc,bi,cr[mz])
# fill tiny holes in rc (bins w/o verts) inside cuff span
fin=np.isfinite(rc); 
for i in range(NA):
    if not fin[i] and fin[(i-1)%NA] and fin[(i+1)%NA]: rc[i]=min(rc[(i-1)%NA],rc[(i+1)%NA])
def gs(r,sig):
    g=np.exp(-0.5*(k*360/NA/sig)**2); g/=g.sum(); return np.real(np.fft.ifft(np.fft.fft(r)*np.fft.fft(np.fft.ifftshift(g))))
from scipy.ndimage import minimum_filter1d
rcm=minimum_filter1d(np.where(np.isfinite(rc),rc,999.0),size=int(6*NA/360)|1,mode='wrap')
r1=np.minimum(r_s,rcm); r_s=gs(r1,CSIG)
print('outline over cuff inner: max %.3f mm, bins %d'%(np.max(r_s-rc),(r_s>rc).sum()))
print('cuff-limited outline: bins changed',(r_s<r1-0.01).sum(),'min r %.2f'%r_s.min())
# ---- v2: free (uncovered) arc wall rebuilt Zrim..ZT, smooth Hermite into clean wall above
ZT=298.0; ZBT=286.9; LR=0.6; ZS=287.5; A0,A1=-122.0,21.0; RAMP=0.3
dd=np.degrees(th)
wr=np.load(D+'/wall_raw.npz'); RW=wr['R']; zw=wr['zs']
def raw_at(z):
    i=np.clip(np.searchsorted(zw,z)-1,0,len(zw)-2); t=(z-zw[i])/(zw[i+1]-zw[i]); return RW[i]*(1-t)+RW[i+1]*t
pT=rpolar(H,ZT); mT=gs((rpolar(H,ZT+1.0)-pT),3.0)
rc0=gs(raw_at(289.0),3.0)                 # crown radius at band top (smoothed)
rb=r_s; rc0=rb-1.2
st=rb-rc0; fr=(dd>A0)&(dd<A1)
for a_ in range(-124,23,8): j=np.argmin(abs(dd-a_)); print(a_, 'band %.2f crown %.2f step %.2f'%(rb[j],rc0[j],st[j]))
print('band step min %.2f mean %.2f'%((rb-rc0)[(dd>A0)&(dd<A1)].min(),(rb-rc0)[(dd>A0)&(dd<A1)].mean()))
def crown(z):
    t=np.clip((z-ZS)/(ZT-ZS),0,1); h00=2*t**3-3*t**2+1; h01=-2*t**3+3*t**2; h11=t**3-t**2
    return h00*rc0+h01*pT+h11*mT*(ZT-ZS)
afree=np.clip(np.minimum((dd-(A0-RAMP))/RAMP,((A1+RAMP)-dd)/RAMP),0,1)
afree[(dd>=A0)&(dd<=A1)]=1; afree=0.5-0.5*np.cos(np.pi*afree)
def r_cuffmode(z):
    if z<=ZK+0.5:
        w=np.clip((z-(ZK-4))/4,0,1); w=0.5-0.5*np.cos(np.pi*w); return r_s*(1-w)+r_raw*w
    return raw_at(z)-0.02
# free profile rings: (z, r_free)
prof=[(z,rb) for z in np.arange(ZK-6,ZBT+1e-6,0.5)]
for ph in np.linspace(0,np.pi/2,7)[1:]:
    prof.append((ZBT+LR*np.sin(ph), rb-LR*(1-np.cos(ph))))
prof.append((ZS, np.minimum(rc0, rb-LR-0.05)))
for z in np.arange(ZS+0.25,ZT+1e-6,0.25): prof.append((z,crown(z)))
def r_ring(z,rf,off=0.0): return afree*rf+(1-afree)*r_cuffmode(z)+off
def loft(off=0.0, top=None):
    rings=[]
    xy=C+dirs*(r_s+off)[:,None]; rings.append(np.c_[xy,zrim(xy)])
    pl=prof if top is None else [(z,r) for z,r in prof if z<=top]
    for z,rf in pl:
        rr=r_ring(z,rf,off); xy=C+dirs*rr[:,None]; rings.append(np.c_[xy,np.full(NA,z)])
    V=np.vstack(rings); nr=len(rings); F=[]
    for k_ in range(nr-1):
        for i in range(NA):
            a_=k_*NA+i; b_=k_*NA+(i+1)%NA; F+=[[a_,b_,b_+NA],[a_,b_+NA,a_+NA]]
    cb=len(V); V=np.vstack([V,[C[0],C[1],zrim(C)]]); ct=len(V); V=np.vstack([V,[C[0],C[1],pl[-1][0]]])
    for i in range(NA): F.append([cb,(i+1)%NA,i]); F.append([ct,(nr-1)*NA+i,(nr-1)*NA+(i+1)%NA])
    return man(V,np.array(F))
L=loft()
# wall-removal zone W in free arc: sector z ZK-0.1..ZT, outside (r_new-1.5)
ang=np.radians(np.linspace(A0,A1,600)); sec=[tuple(C)]+[tuple(C+100*np.array([np.cos(x),np.sin(x)])) for x in ang]
Sec=m3.Manifold.extrude(m3.CrossSection([sec]),ZT-(ZK-0.1)).translate([0,0,ZK-0.1])
core=loft(-2.5)
W=Sec-core
U=(H^m3.Manifold.cube([400,400,200]).translate([C[0]-200,C[1]-200,ZK]))-W
cav=(m3.Manifold.cylinder(ZT+1-284.0,57.0,57.0,720).translate([C[0],C[1],284.0]))-H
L=L-cav
print('W vol %.0f cav vol %.0f'%(W.volume(),cav.volume()))
# head offset
hb=DG^m3.Manifold.cube([300,300,30]).translate([C[0]-150,C[1]-150,245])
me=hb.to_mesh(); hv=np.array(me.vert_properties)[:,:3].astype(float); hf=np.array(me.tri_verts)
# merge duplicate verts for normals
uv,inv=np.unique(np.round(hv,5),axis=0,return_inverse=True); inv=inv.ravel(); hf2=inv[hf]
fn=np.cross(uv[hf2[:,1]]-uv[hf2[:,0]],uv[hf2[:,2]]-uv[hf2[:,0]])
vn=np.zeros_like(uv)
for j in range(3):
    e1=uv[hf2[:,(j+1)%3]]-uv[hf2[:,j]]; e2=uv[hf2[:,(j+2)%3]]-uv[hf2[:,j]]
    ang=np.arccos(np.clip((e1*e2).sum(1)/(np.linalg.norm(e1,axis=1)*np.linalg.norm(e2,axis=1)+1e-12),-1,1))
    np.add.at(vn,hf2[:,j],fn/(np.linalg.norm(fn,axis=1,keepdims=True)+1e-12)*ang[:,None])
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
HO=man(uv+CLR*vn,hf2); print('head off',HO.status(),round(hb.volume()),'->',round(HO.volume()))
HO=HO+m3.Manifold.cube([300,300,50]).translate([C[0]-150,C[1]-150,200]) ^ m3.Manifold.cube([300,300,50]).translate([C[0]-150,C[1]-150,200]) if False else HO
t0=time.time(); L=L-HO; print('L-head',round(L.volume()),round(time.time()-t0,1),'s',flush=True)
# cuff sweep up from below
t0=time.time(); tv=0
for d in np.r_[0.0,np.arange(0.5,40.01,0.5)]:
    sh=CF.translate((0,0,-float(d))); x=(sh^L).volume()
    if x>1e-4: L=L-sh; tv+=x
print('cuff trim',round(tv,1),round(time.time()-t0,1),'s',flush=True)
# key slots
for n in ['GlueKey14','GlueKey15']:
    kv,_=ld(n); cen=kv.mean(0); q=cen[:2]-C; u=np.r_[q/np.linalg.norm(q),0]; t=np.array([-u[1],u[0],0]); z=np.array([0,0,1.])
    rel=kv-cen; hu=np.abs(rel@u).max(); ht=np.abs(rel@t).max(); hz=np.abs(rel@z).max()
    corners=[cen+u*a+t*b+z*c for a in (-hu-0.15,0.5) for b in (-ht-0.15,ht+0.15) for c in (-80,hz+0.15)]
    print(n,'half',round(hu,2),round(ht,2),round(hz,2))
    L=L-m3.Manifold.hull_points([tuple(c) for c in corners])
N=U+L
parts=sorted(N.decompose(),key=lambda x:-x.volume()); N=parts[0]
print('hat old %.0f new %.0f  crumbs %s genus old %d new %d'%(H.volume(),N.volume(),[round(p.volume(),3) for p in parts[1:5]],H.genus(),N.genus()))
print('head clash (orig head) %.3f  cuff clash %.3f'%((N^DG).volume(),(N^CF).volume()))
me=N.to_mesh(); v=np.array(me.vert_properties)[:,:3]; f=np.array(me.tri_verts)
np.savez(D+'/hat_new3.npz',v=v,f=f); print('verts',len(v))
