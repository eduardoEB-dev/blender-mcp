# coverage field + filled pockets -> surface nets. args: SIG_small SIG_fill STEP
import numpy as np, sys
from scipy import ndimage as ndi
s1,s2,ST=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]); S=0.5
g=np.load('cov.npz'); cov=g['cov']; xs,ys,zs=g['xs'],g['ys'],g['zs']
add=np.load('added.npz')['added']
G=np.load('cov_filled.npz')['cov']
w=ndi.gaussian_filter(ndi.binary_dilation(add,iterations=3).astype(np.float32),2.0); w=np.clip(w*2,0,1)
F=(1-w)*ndi.gaussian_filter(G,s1/S)+w*ndi.gaussian_filter(G,s2/S)-0.5
np.save('field_full.npy',F.astype(np.float32)); np.save('field.npy',F[::ST,::ST,::ST]); np.save('field_meta.npy',np.array([xs[0],ys[0],zs[0],S*ST,ST]))
print('field ok',F.shape)
