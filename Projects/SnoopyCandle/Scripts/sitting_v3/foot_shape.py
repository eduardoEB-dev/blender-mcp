# keep the clean front of the foot, close the hidden back smoothly
import numpy as np
from scipy.ndimage import gaussian_filter as G, binary_erosion
q=np.load('foot.npz'); R,D=q['R'],q['D']; nt,nf=R.shape; th=np.degrees((np.arange(nt)+.5)*np.pi/nt)[:,None]; ph=np.degrees(np.arange(nf)*2*np.pi/nf)[None]
side=(ph>35)&(ph<335); ok=np.isfinite(R)&(R<.185)&(th<np.where(side,94,72))
Rv=np.where(ok,np.nan_to_num(R),0); an=np.broadcast_to(th>128,R.shape); Rv=np.where(an,.125,Rv); m=(ok|an).astype(float)
F=np.zeros_like(R); W=np.zeros_like(R)
for s in(3,6,12,25,50,90):   # fine to coarse fill
    gm=G(m,s,mode=('nearest','wrap')); gv=G(Rv*m,s,mode=('nearest','wrap')); f=gv/np.maximum(gm,1e-9); w=np.clip(gm*3,0,1)*(1-W); F+=w*f; W+=w
F/=np.maximum(W,1e-9); F=G(F,8,mode=('nearest','wrap'))
d=G(binary_erosion(ok,iterations=22,border_value=1).astype(float),7,mode=('nearest','wrap')); d=np.where(ok,d,0)
S=F*(1-d)+np.nan_to_num(R)*d; np.savez('foot_s.npz',S=S,D=D); P=S[...,None]*D*288; print('foot size mm',np.ptp(P.reshape(-1,3),0).round(1),P.reshape(-1,3).min(0).round(1),P.reshape(-1,3).max(0).round(1))
