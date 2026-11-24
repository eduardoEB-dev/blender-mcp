import numpy as np, sys, math
sys.path.insert(0,'../pylib')
import manifold3d as m3
from scipy.spatial import cKDTree
cx,cy=234.3045,2.6945
C=np.load('now_HatCuff.npz'); H=np.load('now__SC_Rest.npz'); O=np.load('_SC_Rest.npz'); K=np.load('cutter_1.5.npz')
d=C['M'][:3,3]-H['M'][:3,3]; Cv=C['V']-d; Cf=C['F']
# interface faces of cuff = touching hat
cen=Cv[Cf].mean(1); dh=cKDTree(np.r_[H['V'],H['V'][H['F']].mean(1)]).query(cen)[0]
inter=dh<0.05
cnt_i=np.zeros(len(Cv),int); cnt_o=np.zeros(len(Cv),int)
for k in range(3): np.add.at(cnt_i,Cf[inter,k],1); np.add.at(cnt_o,Cf[~inter,k],1)
bv=Cv[(cnt_i>0)&(cnt_o>0)]
th=np.degrees(np.arctan2(bv[:,1]-cy,bv[:,0]-cx)); r=np.hypot(bv[:,0]-cx,bv[:,1]-cy)
NB=180; bins=((th+180)/360*NB).astype(int)%NB
top=np.full((NB,2),np.nan); bot=np.full((NB,2),np.nan)
for b in range(NB):
    m=bins==b
    if m.sum()<4: continue
    z=bv[m,2]; zt=z.max(); zb=z.min()
    if zt-zb<10: continue   # end caps / partial
    t=m.copy(); t[m]=z>zt-1.5; bm_=m.copy(); bm_[m]=z<zb+1.5
    top[b]=[np.median(r[t]),np.median(bv[t,2])]; bot[b]=[np.median(r[bm_]),np.median(bv[bm_,2])]
ok=~np.isnan(top[:,0]); print('bins ok',ok.sum(),'of',NB)
# fill gaps circularly by interpolation, then light circular smoothing
idx=np.arange(NB)
def fill(a):
    out=a.copy()
    for j in range(2):
        out[:,j]=np.interp(idx,np.r_[idx[ok]-NB,idx[ok],idx[ok]+NB],np.r_[a[ok,j],a[ok,j],a[ok,j]])
    k=np.array([1,2,3,2,1],float); k/=k.sum()
    return np.array([np.convolve(np.r_[out[-2:,j],out[:,j],out[:2,j]],k,'valid') for j in range(2)]).T
top=fill(top); bot=fill(bot)
print('top r/z range',top.min(0).round(1),top.max(0).round(1),'bot',bot.min(0).round(1),bot.max(0).round(1))
# OUT solid: per angle, quad in (r,z): inner line through top&bot extended to zlo/zhi, outer r=200
zlo,zhi=245.0,320.0; R2=200.0
ang=np.radians(idx*360/NB-180+180/NB)
def rin(z,b):
    (rt,zt),(rb,zb)=top[b],bot[b]; return rb+(rt-rb)*(z-zb)/(zt-zb)
V=[];
for b in range(NB):
    ca,sa=math.cos(ang[b]),math.sin(ang[b])
    for (rr,zz) in [(rin(zlo,b),zlo),(rin(zhi,b),zhi),(R2,zhi),(R2,zlo)]:
        V.append([cx+rr*ca,cy+rr*sa,zz])
V=np.array(V); F=[]
for b in range(NB):
    a0=4*b; a1=4*((b+1)%NB)
    for q in range(4):
        i,j=q,(q+1)%4
        F+= [[a0+i,a1+i,a1+j],[a0+i,a1+j,a0+j]]
F=np.array(F)
out=m3.Manifold(m3.Mesh(V.astype(np.float32),F.astype(np.uint32)))
if out.volume()<0: F=F[:,::-1]; out=m3.Manifold(m3.Mesh(V.astype(np.float32),F.astype(np.uint32)))
print('OUT',out.status(),round(out.volume()))
orig=m3.Manifold(m3.Mesh(O['V'].astype(np.float32),O['F'].astype(np.uint32)))
kut=m3.Manifold(m3.Mesh(K['v'].astype(np.float32),K['t'].astype(np.uint32)))
cutter=kut^out
cuff=orig^cutter; hat=orig-cutter
def big(m):
    p=sorted(m.decompose(),key=lambda x:-x.volume()); return p[0],[round(x.volume(),2) for x in p[1:6]],len(p)-1
cuff,cc,nc=big(cuff); hat,hc,nh=big(hat)
print('cuff',round(cuff.volume(),1),'crumbs',nc,cc,'| hat',round(hat.volume(),1),'crumbs',nh,hc)
for n,m in [('cuff',cuff),('hat',hat)]:
    me=m.to_mesh(); np.savez(f'cres_{n}.npz',V=np.array(me.vert_properties)[:,:3],F=np.array(me.tri_verts))
np.savez('cres_out.npz',V=V,F=F,top=top,bot=bot)
