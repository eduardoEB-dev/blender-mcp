import numpy as np
d=np.load('shell.npz');lens=d['lens'];flat=d['flat']
off=np.r_[0,np.cumsum(lens)[:-1]]
E=np.vstack([np.c_[flat[s:s+l],np.roll(flat[s:s+l],-1)] for s,l in zip(off,lens)])
u,c=np.unique(np.sort(E,1),axis=0,return_counts=True)
np.save('bd_all.npy',u[c!=2]);print((c==1).sum(),(c>2).sum())
