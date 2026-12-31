import numpy as np,glob
from scipy.spatial import ConvexHull
def sq(H,rs):
    best=(1e9,)
    for a in rs: 
        c,s=np.cos(a),np.sin(a); x=H[:,0]*c-H[:,1]*s; y=H[:,0]*s+H[:,1]*c; m=max(np.ptp(x),np.ptp(y))
        if m<best[0]: best=(m,round(np.degrees(a),1),np.ptp(x).round(1),np.ptp(y).round(1))
    return best
for f in sorted(glob.glob('v2_*.npz')):
    n=f[3:-4]
    if 'Glue' in n or 'dome' in n: continue
    c=np.load(f)['c']; h=c[ConvexHull(c).vertices]; b=sq(h[:,:2],np.radians(np.arange(0,90,.5)))
    print(f'{n:32s} as posed {np.ptp(c,0).round(1)}  best turn {b[1]} deg -> {b[2]} x {b[3]} x {np.ptp(c[:,2]):.1f}')
c=np.load('v2_V5_Body.npz')['c']; h=c[ConvexHull(c).vertices]; best=[]
for t in np.radians(np.arange(0,91,3)):
    for p in np.radians(np.arange(0,360,10)):
        k=np.array([np.cos(p),np.sin(p),0]); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K; q=h@R.T; b=sq(q[:,:2],np.radians(np.arange(0,90,3))); best.append((max(b[0],np.ptp(q[:,2])),round(np.degrees(t)),round(np.degrees(p)),b,np.ptp(q[:,2]).round(1)))
print('body, any tilt: smallest cube',min(best))
