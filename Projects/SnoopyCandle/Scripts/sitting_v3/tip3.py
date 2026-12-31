import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
h=np.load('v2__TMP_Hat_GreenCurve.npz')['c']; f=np.load('foot_print.npz'); F=float(f['F'])
s=h[(h[:,2]>300)&(h[:,2]<308)]; r=np.hypot(*(s[:,:2]-[452,0]).T); s=s[r<np.percentile(r,40)]
q=least_squares(lambda p:np.hypot(s[:,0]-p[0],s[:,1]-p[1])-p[2],[452,0,53],loss='soft_l1',f_scale=.1).x; i=h[np.hypot(h[:,0]-q[0],h[:,1]-q[1])<40]; zf=i[:,2].max(); print('jar centre',q.round(1),'jar floor z',zf.round(1))
P=dict(hat=(320,553.8,[451.5,8.6,281.8]),earL=(107,136.3,[392.6,-25.6,223.4]),eyes=(12.8,82,[463,-52,246]),nose=(7.1,21.9,[462.8,-82.4,223.7]),brim=(98.8,301.7,[492.6,-39,270.9]),cuff=(122.5,244.4,[434.5,31.2,280.6]),head=(1101,684.8,[461.5,-6.6,216.3]),peg=(14.4,33.7,[461,30.6,189.1]),aL=(112.1,136.5,[382.7,-29.9,127.1]),aR=(111.4,136.3,[540.3,-26.3,128.5]),earR=(112.7,139.5,[531.9,-2.2,224.6]),tail=(14.4,32,[461.2,78.3,60.3]),
 body=(float(f['vol'])/1000,1230.,[462.6,-9.5,92.]),feet=(380.,420.,[462.7,-103.,70.]))
mass=lambda V,A,n:1.24*(min(V,A*.17*.95)+n*(V-min(V,A*.17*.95)))
H=np.vstack([f['base'],f['feet']]); H=H[ConvexHull(H).vertices]
for g,low in((0,0),(450,0),(850,0),(850,30),(850,45)):
    A_=.5*abs(np.dot(f['base'][:,0]-460,np.roll(f['base'][:,1],1))-np.dot(f['base'][:,1],np.roll(f['base'][:,0]-460,1))); extra=1.24*.85*.8*A_*1.15*low/1000; it=[(extra,[*f['base'].mean(0),F+low*.53])]+[(mass(V,A,.15),c) for V,A,c in P.values()]+([(g,[q[0],q[1],zf+38])] if g else []); M=sum(x[0] for x in it); c=sum(x[0]*np.array(x[1]) for x in it)/M; best=None
    for a,b in zip(H,np.roll(H,-1,0)):
        n=np.array([b[1]-a[1],a[0]-b[0]]); n/=np.linalg.norm(n); d=(a-c[:2])@n; best=min(best or(1e9,0),(d,np.degrees(np.arctan2(n[1],n[0]))))
    print(f'jar {g} g, solid bottom {low} mm (+{extra:.0f} g): total {M:.0f} g, weight centre {c[2]-F:.0f} mm up, margin {best[0]:.0f} mm dir {best[1]:.0f}, tips at {np.degrees(np.arctan2(best[0],c[2]-F)):.1f} deg; jar top {zf+90-F:.0f} mm; model {318.6-F:.0f}')
