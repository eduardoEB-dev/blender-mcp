import sys; sys.path.insert(0,r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *; import zone
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
D=load(); V=D['v0']; PL=zone.polys(D['f0'])
F=np.load(SD+'frame.npz'); c0,ax,b1,b2,R=[F[k] for k in 'c0 ax b1 b2 R'.split()]
# restrict normals to local polys for speed
loc=np.nonzero(np.linalg.norm(V-c0,axis=1)<30)[0]; locset=set(loc.tolist())
cand=[i for i,f in enumerate(PL) if f[0] in locset]
N=np.zeros((len(PL),3)); N[cand]=zone.pnormals(V,[PL[i] for i in cand])
Z,th,rho,h=zone.select(V,PL,N,c0,ax,b1,b2,R,local=cand)
print('zone polys',len(Z),'max poly size',max(len(PL[i]) for i in Z))
loops,bad=zone.boundary_loops(PL,Z); print('loops',[len(l) for l in loops],'bad verts',len(bad))
P2=np.c_[(V-c0)@b1,(V-c0)@b2]
for l in loops: print('loop',len(l),'crossings',zone.seg_intersections(P2,l))
np.save(SD+'Z.npy',Z)
fig,A=plt.subplots(figsize=(26,14))
pc=PolyCollection([np.c_[th[PL[i]],rho[PL[i]]] for i in Z],array=np.array([N[i]@ax for i in Z]),cmap='turbo',clim=(-1,1),edgecolors='k',linewidths=.1); A.add_collection(pc)
for l in loops: L=np.array(l+[l[0]]); A.plot(th[L],rho[L],'m-',lw=.8)
A.set_xlim(-175,-35); A.set_ylim(-1,4.5); A.grid(True,alpha=.4); plt.colorbar(pc)
plt.savefig(SD+'zone.png',dpi=45)
