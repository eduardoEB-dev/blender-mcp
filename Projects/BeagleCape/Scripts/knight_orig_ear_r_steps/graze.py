import numpy as np, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
d=np.load(S+'/orig.npz'); t=BVHTree.FromPolygons(d['V'].tolist(),d['F'].tolist())
f=np.load(S+'/frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']; A,B=np.load(S+'/grid.npy')
ff=np.load(S+'/final_fields.npz'); Tf,R=ff['Tf'],ff['R']; Om=np.load(S+'/fields.npz')['Om']
out=np.full(A.shape+(2,),np.nan)
for k,F in enumerate([R,Tf]):
    for i,j in zip(*np.where(Om)):
        p=c+A[i,j]*a+B[i,j]*b+F[i,j]*n
        out[i,j,k]=t.find_nearest(Vector(p))[3]
np.save(S+'/graze.npy',out)
