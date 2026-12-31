import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
g=np.load('g.npz'); f,b,h=g['feet'],g['body'],g['hat']
for t in(.05,.3,1): 
    s=f[f[:,2]<t]; print('feet z<',t,len(s),s.min(0).round(1),s.max(0).round(1))
# recess
c0=h[:,:2].mean(0)
s=h[(h[:,2]>300)&(h[:,2]<308)]; r=np.hypot(*(s[:,:2]-[452,0]).T); 
s=s[r<np.percentile(r,40)]
q=least_squares(lambda p:np.hypot(s[:,0]-p[0],s[:,1]-p[1])-p[2],[452,0,53],loss='soft_l1',f_scale=.1).x; print('recess c,r',q.round(2))
i=h[np.hypot(h[:,0]-q[0],h[:,1]-q[1])<40]; print('floor z cand',np.percentile(i[:,2],[0,5,50,95,100]).round(2)); zf=i[:,2].max()
# masses g : wall 1.7mm + 15% infill, 1.24
P=dict(hat=(320,553.8,[451.5,8.6,281.8]),earL=(107,136.3,[392.6,-25.6,223.4]),eyes=(12.8,82,[463,-52,246]),nose=(7.1,21.9,[462.8,-82.4,223.7]),body=(2290.4,1114.6,[462.5,-8.8,101.1]),brim=(98.8,301.7,[492.6,-39,270.9]),cuff=(122.5,244.4,[434.5,31.2,280.6]),head=(1101,684.8,[461.5,-6.6,216.3]),peg=(14.4,33.7,[461,30.6,189.1]),aL=(112.1,136.5,[382.7,-29.9,127.1]),aR=(111.4,136.3,[540.3,-26.3,128.5]),earR=(112.7,139.5,[531.9,-2.2,224.6]),feet=(595.1,606.1,[462.7,-14.2,23.3]),tail=(14.4,32,[461.2,78.3,60.3]))
def mass(V,A,inf): 
    sh=min(V,A*.17*.95); return 1.24*(sh+inf*(V-sh))
def hull(p): p=np.asarray(p); return p[ConvexHull(p).vertices]
def edge(H,c):
    m=(1e9,0)
    for a,bb in zip(H,np.roll(H,-1,0)):
        n=np.array([bb[1]-a[1],-(bb[0]-a[0])]); n=n/np.linalg.norm(n); d=(a-c)@n; m=min(m,(d,np.degrees(np.arctan2(n[1],n[0]))))
    return m
def rep(name,items,H,ztop,z0=0):
    M=sum(x[0] for x in items); c=sum(x[0]*np.array(x[1]) for x in items)/M; c[2]-=z0
    d,az=edge(H,c[:2]); ang=np.degrees(np.arctan2(d,c[2])); F=M/1000*9.81*d/(ztop-z0)
    print(f'{name:44s} M {M:5.0f} cgz {c[2]:5.0f} cgxy {c[:2].round(0)} margin {d:5.1f} (dir {az:4.0f}) tip {ang:4.1f}deg push@top {F:4.1f}N ({F/9.81*1000:.0f} g) top {ztop-z0:.0f} foot {np.ptp(H,0).round(0)}')
H0=hull(f[f[:,2]<.3][:,:2])
def off(H,r): 
    a=np.linspace(0,2*np.pi,48,endpoint=False); return hull((H[:,None]+r*np.c_[np.cos(a),np.sin(a)][None]).reshape(-1,2))
for cm in(0,450,850):
  hc=90; can=[(cm,[q[0],q[1],zf+hc*.42])] if cm else []; top=zf+hc if cm else 318
  print('--- candle g',cm)
  for inf in(.15,1.):
    it=[(mass(V,A,inf),c) for V,A,c in P.values()]+can
    rep(f'standing inf {inf}',it,H0,top)
  it=[(mass(V,A,.15),c) for V,A,c in P.values()]+can
  for r in(15,25,35):
    H=off(H0,r); x,y=H.T; A=.5*abs(x@np.roll(y,1)-y@np.roll(x,1)); m=1.24*A*12/1000
    rep(f'base +{r} mm, 12 thick solid ({m:.0f} g)',[(a,[c[0],c[1],c[2]+12]) for a,c in it]+[(m,[*H.mean(0),6])],H,top+12)
  for cut in(15,):
    zc=45+cut; s=b[abs(b[:,2]-zc)<1.5][:,:2]; ft=[[462+sx*45+38*np.cos(t),-75+30*np.sin(t)] for sx in(-1,1) for t in np.linspace(0,6.28,24)]
    H=hull(np.vstack([s,ft])); its=[(mass(V,A,.15),([462,-70,zc+45] if k=='feet' else c)) for k,(V,A,c) in P.items()]+can
    rep(f'seated body+feet fwd, drop {zc}',its,H,top,zc)
    rep(f'seated, body only (feet off table)',its,hull(s),top,zc)
  a=np.linspace(0,2*np.pi,120,endpoint=False)
  for A_,B_,cy in((90,80,-5),(95,85,-5),(100,90,-3)):
    H=hull(np.c_[460+A_*np.cos(a),cy+B_*np.sin(a)]); m=1.24*np.pi*A_*B_*12/1000
    fo=hull(f[:,:2]); out=(((fo[:,0]-460)/A_)**2+((fo[:,1]-cy)/B_)**2>1).sum()
    rep(f'oval base {2*A_}x{2*B_}x12 ({m:.0f} g) feet pts outside {out}/{len(fo)}',[(x,[c[0],c[1],c[2]+12]) for x,c in it]+[(m,[460,cy,6])],H,top+12)
