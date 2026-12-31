import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
from matplotlib.collections import LineCollection as L
from sl import cut
np.set_printoptions(precision=3,suppress=True,linewidth=200)
g=np.load('glb.npz'); c,t=g['c'],g['t']; C=np.array([.03,.075])
Z=np.arange(.012,.5,.004); A=np.radians(np.arange(-20,111,5))   # clean sector: right side to back
R=np.full((len(A),len(Z)),np.nan)
for j,z in enumerate(Z):
    S=cut(c,t,z).reshape(-1,2)-C; a=np.arctan2(S[:,1],S[:,0]); r=np.hypot(*S.T)
    for i,x in enumerate(A):
        k=abs(a-x)<.03
        if k.any(): R[i,j]=np.median(r[k])
np.savez('prof.npz',Z=Z,A=A,R=R)
print('z   side(-20..20)  diag(35..55) back(80..100)')
for j in range(0,len(Z),5): print('%.3f'%Z[j],np.nanmean(R[:9,j]).round(3),np.nanmean(R[11:16,j]).round(3),np.nanmean(R[20:25,j]).round(3))
b=np.load('v2_V5_Body.npz'); f,ax=p.subplots(2,4,figsize=(20,10))
for a,z in zip(ax.flat,(50,60,70,78,82,86,95,110)):
    for n,col in(('V5_Body','k'),('V5_PlushArmL','r'),('V5_PlushArmR','r'),('V5_PlushTail','b')):
        q=np.load(f'v2_{n}.npz'); a.add_collection(L(cut(q['c'],q['t'],z),lw=1,color=col))
    a.set(xlim=(350,575),ylim=(-100,110),title=z,aspect='equal')
p.tight_layout(); p.savefig('v2sl.png',dpi=60)
