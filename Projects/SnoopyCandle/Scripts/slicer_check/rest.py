"""best resting face: hull face with the most real surface within 0.1 / 0.2 mm of the plate"""
import sys,numpy as np
from scipy.spatial import ConvexHull
k=sys.argv[1]; d=np.load(k+"_p.npz"); c,t=d["c"],d["t"]; T=c[t]; f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(f,axis=1)/2; u=f/np.maximum(2*a,1e-12)[:,None]
def con(n,lim):
    top=(c@n).max(); h=top-(T@n).max(1); return a[(h<lim)&((top-(T@n).min(1))<lim+.1)&(u@n>.9)].sum()
H=ConvexHull(c); q=H.equations[:,:3]; v=c[H.simplices]; ha=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)/2; down=q[:,2]<-.95; q,ha=q[down],ha[down]; i=np.argsort(-ha)[:150]
r=sorted([(con(n,.1),con(n,.2),tuple(n)) for n in q[i]],reverse=True)
z=np.array([0,0,-1.]); print("[",k,"as tested: touching <.1mm",round(con(z,.1)),"<.2mm",round(con(z,.2)),"<.4",round(con(z,.4)),"<.6",round(con(z,.6)))
for x in r[:3]: n=np.array(x[2]); print("[    best rest: <.1",round(x[0]),"<.2",round(x[1]),"<.4",round(con(n,.4)),"tilt deg",round(np.degrees(np.arccos(-n[2])),2),n.round(4))
