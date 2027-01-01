import numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=np.load('shell.npz');W=d['W'];bd=np.load('bd.npy');n=len(W)
g=coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n));nc,lab=connected_components(g,directed=False)
A,B=[np.array(x) for x in json.load(open('picks.json'))]
eb=bd[lab[bd[:,0]]==10043]
m=(W[:,0]>360)&(W[:,0]<435)&(W[:,1]>-15)&(W[:,1]<40)&(W[:,2]>80)&(W[:,2]<110)
fig,ax=plt.subplots(1,3,figsize=(24,8))
for k,(i,j) in enumerate([(0,1),(0,2),(1,2)]):
    a=ax[k];a.scatter(W[m,i],W[m,j],s=0.2,c='lightgray')
    for e in eb:a.plot(W[e,i],W[e,j],'k-',lw=0.8)
    a.plot(A[:,i],A[:,j],'r.',ms=5);a.plot(B[:,i],B[:,j],'b.',ms=5);a.set_aspect('equal');a.set_title(f'{"xyz"[i]}{"xyz"[j]}')
plt.tight_layout();plt.savefig('p1.png',dpi=70)
