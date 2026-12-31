import numpy as np
from scipy.spatial import ConvexHull
f=np.load('foot_print2.npz'); f0=np.load('foot_print.npz'); F=float(f['F']); q=(454.3,2.7); zf=285.6
P=dict(hat=(320,553.8,[451.5,8.6,281.8]),earL=(107,136.3,[392.6,-25.6,223.4]),eyes=(12.8,82,[463,-52,246]),nose=(7.1,21.9,[462.8,-82.4,223.7]),brim=(98.8,301.7,[492.6,-39,270.9]),cuff=(122.5,244.4,[434.5,31.2,280.6]),head=(1101,684.8,[461.5,-6.6,216.3]),peg=(14.4,33.7,[461,30.6,189.1]),aL=(112.1,136.5,[382.7,-29.9,127.1]),aR=(111.4,136.3,[540.3,-26.3,128.5]),earR=(112.7,139.5,[531.9,-2.2,224.6]),tail=(20,45,[462,95,F+14]),feet=(380.,420.,[462.7,-103.,70.]))
mass=lambda V,A,n:1.24*(min(V,A*.17*.95)+n*(V-min(V,A*.17*.95))); hull=lambda x:x[ConvexHull(x).vertices]
def run(nm,vol,cy,H,g,extra):
    it=[(mass(V,A,.15),c) for V,A,c in P.values()]+[(mass(vol/1000,1240.,.15),[462.6,cy,92.])]+([(g,[*q,zf+38])] if g else [])+([(extra,[462.7,-8,F+24])] if extra else []); M=sum(x[0] for x in it); c=sum(x[0]*np.array(x[1]) for x in it)/M; o=[]
    for a,b in zip(H,np.roll(H,-1,0)): n=np.array([b[1]-a[1],a[0]-b[0]]); n/=np.linalg.norm(n); o.append(((a-c[:2])@n,np.degrees(np.arctan2(n[1],n[0]))%360))
    d,z=min(o); print(f'{nm:34s} jar {g} extra {extra}: weakest {np.degrees(np.arctan2(d,c[2]-F)):.1f} deg toward {z:.0f} (90=back)')
A=hull(np.vstack([f0['base'],f0['feet']])); B=hull(np.vstack([f['base'],f['feet']])); C=hull(np.vstack([f['base'],f['feet'],f['tail']]))
for g,e in((0,0),(850,0),(850,660)):
    run('step 1',float(f0['vol']),-9.5,A,g,e); run('rounder back',float(f['vol']),-7.5,B,g,e); run('rounder back + tail on floor',float(f['vol']),-7.5,C,g,e)
