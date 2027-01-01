import numpy as np, collections
from scipy.spatial import cKDTree
f=dict(np.load('final2.npz')); live=np.load('live2/orig.npz')
LV=live['V']; LL=live['L']; LFf=live['F']; li=np.r_[0,np.cumsum(LL)]; LF=[LFf[li[i]:li[i+1]] for i in range(len(LL))]
BV,BL,BF=f['bodyV'],f['bodyL'],f['bodyF']; idx=np.r_[0,np.cumsum(BL)]
bfaces=[BF[idx[i]:idx[i+1]] for i in range(len(BL))]
def ecount(faces):
    E=collections.Counter()
    for fc in faces:
        for k in range(len(fc)): E[tuple(sorted((int(fc[k]),int(fc[(k+1)%len(fc)]))))]+=1
    return E
print('live own bad',sum(1 for c in ecount(LF).values() if c!=2))
XC=190.8
keepB=[fc for fc in bfaces if BV[fc].mean(0)[0]<=XC]
keepL=[fc for fc in LF if LV[fc].mean(0)[0]>XC]
bB=sorted(set(v for e,c in ecount(keepB).items() if c==1 for v in e)); bL=sorted(set(v for e,c in ecount(keepL).items() if c==1 for v in e))
t=cKDTree(BV[bB]); d,j=t.query(LV[bL]); print('open',len(bB),len(bL),'unmatched L',(d>1e-4).sum())
mapL={bL[i]:bB[j[i]] for i in range(len(bL)) if d[i]<1e-4}
used=sorted(set(int(i) for fc in keepB for i in fc)); used2=sorted(set(int(i) for fc in keepL for i in fc if int(i) not in mapL))
mp={u:k for k,u in enumerate(used)}; m2={u:k+len(used) for k,u in enumerate(used2)}
NV=np.r_[BV[used],LV[used2]]
NF=[[mp[int(i)] for i in fc] for fc in keepB]+[[mp[mapL[int(i)]] if int(i) in mapL else m2[int(i)] for i in fc] for fc in keepL]
print('verts',len(NV),'faces',len(NF),'bad',sum(1 for c in ecount(NF).values() if c!=2))
f['bodyV']=NV; f['bodyL']=np.array([len(x) for x in NF]); f['bodyF']=np.concatenate(NF)
np.savez('final2_live.npz',**f)
