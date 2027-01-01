import numpy as np,json
from scipy.spatial import cKDTree
d=np.load('shell.npz');W=d['W'];bd=np.load('bd.npy')
kd=cKDTree(W)
for p in [[421.30645751953125, -1.6619935035705566, 100.173828125],[383.69873046875, -5.059525489807129, 93.88072204589844]]:
    i=kd.query(p)[1]
    seen={i};fr=[i]
    for k in range(25):
        nf=[]
        for v in fr:
            nb=np.r_[bd[bd[:,0]==v,1],bd[bd[:,1]==v,0]]
            for u in nb:
                if u not in seen: seen.add(u);nf.append(u)
        fr=nf
        print(k,[tuple(W[u].round(1)) for u in fr])
    print('---')
