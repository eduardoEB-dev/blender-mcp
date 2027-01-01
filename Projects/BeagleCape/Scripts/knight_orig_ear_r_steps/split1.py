# classify boolean ear faces: skin vs cutter (S); get crossing curve points
import numpy as np, sys, bmesh, bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
d=np.load(S+'/orig.npz'); VO,FO=d['V'],d['F']; tO=BVHTree.FromPolygons(VO.tolist(),FO.tolist())
e=np.load(S+'/ear_out.npz'); V,F=e['V'],e['F']
cen=V[F].mean(1); dist=np.array([tO.find_nearest(Vector(p))[3] for p in cen])
cut=dist>0.01
print('ear faces',len(F),'cutter faces',cut.sum(),'skin',(~cut).sum())
# boundary edges between cutter and skin faces = crossing curve
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fi=np.tile(np.arange(len(F)),3)
k=np.sort(E,1); o=np.lexsort((k[:,1],k[:,0])); ks=k[o]; fo=fi[o]
same=np.all(ks[1:]==ks[:-1],1); e2=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
x=cut[f1]!=cut[f2]; cross=e2[x]
P=V[np.unique(cross.ravel())]
np.save(S+'/cross_pts.npy',P); np.savez(S+'/cross_edges.npz',V=V,E=cross); np.save(S+'/ear_cutmask.npy',cut)
print('crossing edges',len(cross),'pts',len(P))
