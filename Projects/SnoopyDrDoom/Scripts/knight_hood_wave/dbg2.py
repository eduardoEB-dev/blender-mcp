import numpy as np
from scipy.spatial import cKDTree
d=np.load('shell.npz');W=d['W'];bd=np.load('bd_all.npy')
kd=cKDTree(W)
e=kd.query([421.30645751953125, -1.6619935035705566, 100.173828125])[1]
p19=kd.query([419.0067443847656,-3.1466457843780518,99.82137298583984])[1]
seen={e,p19};fr=[e]
for k in range(300):
    nf=[]
    for v in fr:
        nb=np.r_[bd[bd[:,0]==v,1],bd[bd[:,1]==v,0]]
        for u in nb:
            if u not in seen: seen.add(u);nf.append(u)
    fr=nf
    if not fr: print('dead end at',k);break
    if k%6==0 or len(fr)>1: print(k,[tuple(W[u].round(1)) for u in fr])
