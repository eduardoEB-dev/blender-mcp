import numpy as np
from scipy.ndimage import grey_closing,binary_opening,binary_dilation
q=np.load('foot_s.npz'); S=q['S']*288; n=S.shape[1]; k=24; T=np.concatenate([S[:,-90:],S,S[:,:90]],1); D=grey_closing(T,footprint=np.hypot(*np.mgrid[-k:k+1,-k:k+1])<=k)-T
D=D[:,90:-90]; th=(np.arange(S.shape[0])+.5)*180/S.shape[0]; M=(D>.45)&(th[:,None]<66)&(th[:,None]>2); P=S[...,None]*q['D']
print('groove depth max mm',D[th<66].max().round(2),'verts',M.sum(),'extent mm x/y/z',np.ptp(P[M],0).round(1)); np.save('groove.npy',np.r_[M.ravel(),False,False])
