"""colour islands of the print parts (connected triangles of one colour): size, bounds, depth"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W="G:/Blender/blender-mcp/Projects/NPMixUp/Work/"
for p in ("ElfGirl","ElfBoy","Machine"):
    q=np.load(W+f"print_{p}.npz"); V,T,M=q["V"],q["T"],q["M"]; nm=[str(s) for s in q["names"]]; n=len(T)
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); f=np.tile(np.arange(n),3); k=E[:,0].astype("i8")*len(V)+E[:,1]; o=np.argsort(k); k,f=k[o],f[o]; i=np.flatnonzero(k[1:]==k[:-1]); a,b=f[i],f[i+1]; s=M[a]==M[b]
    c,l=connected_components(coo_matrix((np.ones(s.sum()),(a[s],b[s])),(n,n)),directed=False); X=V[T]; cr=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); ar=np.linalg.norm(cr,axis=1)/2
    A=np.bincount(l,ar); print("==",p,"tris",n,"islands",c,"bounds",V.min(0).round(1),V.max(0).round(1))
    for j in np.argsort(-A):
        if A[j]<3: break
        m=l==j; v=X[m].reshape(-1,3); near=M[np.r_[b[(l[a]==j)&~s],a[(l[b]==j)&~s]]]; print(f"  #{j} {nm[M[m][0]][4:]:10s} area {A[j]:7.0f} x {v[:,0].min():.0f}..{v[:,0].max():.0f} z {v[:,2].min():.0f}..{v[:,2].max():.0f} y {v[:,1].min():.1f}..{v[:,1].max():.1f} touches", {nm[g][4:]:int((near==g).sum()) for g in np.unique(near)})
