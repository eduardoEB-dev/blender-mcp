import numpy as np,json
from scipy.spatial import cKDTree
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat'];sel=d['sel']
A,B=[np.array(x) for x in json.load(open('picks.json'))]
kd=cKDTree(W)
for nm,P in (('A',A),('B',B)):
    dd,ii=kd.query(P);print(nm,'dist max',dd.max().round(4),'mean',dd.mean().round(4))
# boundary edges
off=np.r_[0,np.cumsum(lens)[:-1]]
e=[]
for s,l in zip(off,lens):
    f=flat[s:s+l];e.append(np.c_[f,np.roll(f,-1)])
E=np.vstack(e);Es=np.sort(E,1)
u,c=np.unique(Es,axis=0,return_counts=True)
bd=u[c==1];print('boundary edges',len(bd),'nonmanifold',(c>2).sum())
bv=np.unique(bd)
print('selected verts',W[sel].round(1)[:30])
for nm,P in (('A',A),('B',B)):
    dd,ii=kd.query(P);print(nm,'picks on boundary',np.isin(ii,bv).sum(),'/',len(P))
np.save('bd.npy',bd)
