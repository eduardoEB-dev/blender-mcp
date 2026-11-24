# Cuff<->hat glue interface: 2 vertical biscuits (separate GlueKey parts) glued in CUFF closed pockets first; hat slots open down to hat bottom
# (cuff slides up from below) + trim hat where cuff sweeps up from below. Shallow (2 mm each side) -> 2.7 mm bridges, no supports.
# py hat_cuff_biscuits.py <dir: cuff_final_seated.npz ex__SC_Rest_Smooth.npz> <pylib>
import sys, numpy as np, math
sys.path.insert(0, sys.argv[2]); import manifold3d as m3
from scipy.spatial import cKDTree
D=sys.argv[1]; cx,cy=234.3045,2.6945
ANG=(70.0,190.0); ZC=281.0; HU,HT,HZ=2.0,1.2,6.0; CL=0.15   # biscuit half sizes (radial, tangential, z), clearance per side
man=lambda V,F: m3.Manifold(m3.Mesh(np.asarray(V,np.float32),np.asarray(F,np.uint32)))
Cd=np.load(D+'/cuff_final_seated.npz'); Hd=np.load(D+'/ex__SC_Rest_Smooth.npz')
C=man(Cd['V'],Cd['F']); H=man(Hd['V'],Hd['F'])
# seat radius at each angle, z~ZC: cuff faces touching hat
V,F=Cd['V'],Cd['F']; cen=V[F].mean(1); dd=cKDTree(np.r_[Hd['V'],Hd['V'][Hd['F']].mean(1)]).query(cen)[0]; s=cen[dd<0.05]
def frame(A):
    a=math.radians(A); u=np.array([math.cos(a),math.sin(a),0]); t=np.array([-math.sin(a),math.cos(a),0]); z=np.array([0,0,1.0])
    sa=np.degrees(np.arctan2(s[:,1]-cy,s[:,0]-cx)); m=(np.abs(((sa-A+180)%360)-180)<1.5)&(np.abs(s[:,2]-ZC)<2)
    r=np.median(np.hypot(s[m,0]-cx,s[m,1]-cy)); return u,t,z,np.array([cx,cy,ZC])+u*r,r,m.sum()
def box(u,t,z,p,u0,u1,t0,t1,z0,z1):
    c=[p+u*a+t*b+z*cc for a in (u0,u1) for b in (t0,t1) for cc in (z0,z1)]
    return m3.Manifold.hull_points([tuple(x) for x in c]), np.array(c)
keys=[]; Ph=[]; Pc=[]
for A in ANG:
    u,t,z,p,r,n=frame(A); print('ang',A,'seat r',round(r,2),'n',n)
    k,kc=box(u,t,z,p,-HU,HU,-HT,HT,-HZ,HZ); keys.append(kc)
    Ph.append(box(u,t,z,p,-HU-CL,0.5,-HT-CL,HT+CL,-80,HZ+CL)[0])   # hat SLOT, open down to hat bottom (hidden)
    Pc.append(box(u,t,z,p,-0.5,HU+CL,-HT-CL,HT+CL,-HZ-CL,HZ+CL)[0])   # cuff closed POCKET (biscuit glued in cuff first)
# trim: hat swept by cuff sliding up from below -> subtract each shifted cuff one at a time (a union of 80 shifts hung >30 min)
import time; t0=time.time(); H2=H; tv=0.0; nsub=0
for d in np.arange(0.5,40.01,0.5):
    sh=C.translate((0,0,-float(d))); x=(sh^H2).volume()
    if x>1e-4: H2=H2-sh; tv+=x; nsub+=1
print('trim vol',round(tv,2),'subs',nsub,'s',round(time.time()-t0),flush=True)
for p_ in Ph: H2=H2-p_
C2=C
for p_ in Pc: C2=C2-p_
def big(m):
    p=sorted(m.decompose(),key=lambda x:-x.volume()); return p[0],[round(x.volume(),3) for x in p[1:4]]
H2,hc=big(H2); C2,cc=big(C2)
Km=[m3.Manifold.hull_points([tuple(x) for x in kc]) for kc in keys]
# checks
print('hat',round(H.volume()),'->',round(H2.volume()),'crumbs',hc,'| cuff',round(C.volume()),'->',round(C2.volume()),'crumbs',cc)
print('key in hat overlap',[round((k^H2).volume(),3) for k in Km],'key in cuff overlap',[round((k^C2).volume(),3) for k in Km])
mov=C2
for k in Km: mov=mov+k
print('cuff+biscuits slide-up from below clash (d: vol)',[(d,round((mov.translate((0,0,-d))^H2).volume(),3)) for d in (0,0.25,0.5,1,2,3.7,5,8,12,16,20,25,30,40)])
for n,m in [('hat',H2),('cuff',C2)]:
    me=m.to_mesh(); V_=np.array(me.vert_properties)[:,:3]; F_=np.array(me.tri_verts)
    e=np.sort(np.r_[F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]],1); _,cnt=np.unique(e,axis=0,return_counts=True)
    print(n,'verts',len(V_),'nonmanifold',(cnt!=2).sum()); np.savez(D+f'/bisc_{n}.npz',V=V_,F=F_)
np.save(D+'/bisc_keys.npy',np.array(keys))
