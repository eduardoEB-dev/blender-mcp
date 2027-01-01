import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
from skimage.measure import marching_cubes
B=np.load('tmp.npz'); U=np.load('tmp_user.npz'); A=np.load('orig.npz')
gone=cKDTree(U['V']).query(B['V'])[0]>1e-3; G=B['V'][gone]
z=np.load('vox.npz'); D,lo,h=z['D'],z['lo'],float(z['h']); n=np.array(D.shape)
ZL=np.load('ZL.npy')
o9=np.load('outerf9.npy'); V,F=A['V'],A['F']; T=V[F[o9]]
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
S=np.concatenate([T.mean(1)]+[(T[:,a]+T[:,b])/2 for a,b in((0,1),(1,2),(2,0))]+[T[:,k] for k in range(3)]); SN=np.tile(N,(7,1))
# rim = boundary edges of outer face set
Fo=F[o9]; E=np.sort(np.concatenate([Fo[:,[0,1]],Fo[:,[1,2]],Fo[:,[2,0]]]),1)
u,c=np.unique(E,axis=0,return_counts=True); be=u[c==1]
Bp=np.concatenate([V[be[:,0]],V[be[:,1]],(V[be[:,0]]+V[be[:,1]])/2])
z0=np.load('ZL.npy')
bi=np.clip(((Bp-lo)/h).astype(int),0,n-1); Bp=Bp[Bp[:,2]>z0[bi[:,0],bi[:,1]]+1.0]
print('rim pts',len(Bp))
# region near deleted
seed=np.zeros(n,bool); gi=((G-lo)/h).astype(int); seed[tuple(gi.T)]=True
dg=ndimage.distance_transform_edt(~seed,sampling=h)
R=6.0
cand=np.where((dg<R+1)&(D<5))
P=lo+(np.stack(cand,1)+.5)*h
dd,j=cKDTree(S).query(P,workers=-1)
s=((P-S[j])*SN[j]).sum(1)
f=np.full(n,-1,np.float32)
val=np.minimum(np.minimum(3.47-dd,dd-0.3),R-dg[cand])
val=np.where(s<0,val,-1)
rd=cKDTree(Bp).query(P,workers=-1)[0]
val=np.minimum(val,rd-3.5)
zs=P[:,2]; zl=ZL[cand[0],cand[1]]; val=np.minimum(val,zs-zl)
f[cand]=val
f=ndimage.gaussian_filter(f,0.5/h*0.9)
print('adder vox',(f>0).sum())
f=np.pad(f,1,constant_values=-1)
v,fa,_,_=marching_cubes(f,0.0,spacing=(h,h,h)); v=v-h+lo+h/2
from scipy.sparse import coo_matrix
E=np.concatenate([fa[:,[0,1]],fa[:,[1,2]],fa[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]])
Am=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(v),)*2).tocsr(); Am.data[:]=1; deg=np.asarray(Am.sum(1)).ravel()
for it in range(10):
    for lam in (0.5,-0.53): v=v+lam*(Am@v/deg[:,None]-v)
def vol(V,F): T=V[F]; return np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6
if vol(v,fa)<0: fa=fa[:,::-1]
print('adder verts',len(v),'vol mm3',round(vol(v,fa),1))
np.savez('adder2.npz',V=v,F=fa)
