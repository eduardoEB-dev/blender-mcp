# build signed fields in snoopy frame
import numpy as np, time
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
exec(open('vox.py').read()); exec(open('seclib.py').read())
T0=time.time()
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']
to_s=lambda P: s_*P@R_.T+T_
h=0.47; o=np.array([-60.,-112.,78.]); top=np.array([60.,88.,226.])
shape=tuple(np.ceil((top-o)/h).astype(int)+1); print('shape',shape, np.prod(shape)/1e6,'M')
D=np.load('clean_head.npz'); Dv=to_s(D['v']); Dt=D['t']
S=np.load('snoopy.npz'); C=np.load('candle_head.npz')
inD=parity_inside(Dv,Dt,o,h,shape); print('inD',inD.sum(),time.time()-T0)
inS=parity_inside(S['v'],S['t'],o,h,shape); inC=parity_inside(C['v'],C['t'],o,h,shape); print('inS inC',time.time()-T0)
X,Y,Z=[o[k]+h*np.arange(shape[k]) for k in range(3)]
# W(y) from candle section z=188
P=section(C['v'],C['t'],np.array([0,0,1.]),188.0).reshape(-1,3)
yb=np.arange(-60,90,1.0); Wy=np.zeros(len(yb))
for k,y in enumerate(yb):
    q=P[np.abs(P[:,1]-y)<0.6]; Wy[k]=np.abs(q[:,0]).max() if len(q) else 0
Wg=np.interp(Y,yb,Wy)
zlo=Z<189; dow=((X[:,None]-0)**2+(Y[None,:]-17)**2)<16.5**2
inSk=np.where(zlo[None,None,:], inC | (inS & dow[:,:,None] & (Z>165)[None,None,:]), inS & (np.abs(X)[:,None]<=Wg[None,:])[:,:,None])
inSk=ndi.binary_opening(inSk,iterations=1)
lab,n=ndi.label(inSk); sz=np.bincount(lab.ravel()); sz[0]=0; inSk=lab==sz.argmax(); print('skull comps',n)
np.savez_compressed('grid1.npz',inD=inD,inSk=inSk,o=o,h=h)
print('done',time.time()-T0)
