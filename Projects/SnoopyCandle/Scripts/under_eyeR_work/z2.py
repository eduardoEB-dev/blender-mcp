import numpy as np, zone
from collections import defaultdict
SD='G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
D=np.load(SD+'parts2.npz'); V=D['v0']; ls,lt,lv=D['ls0'],D['lt0'],D['lv0']
print('M0 identity',np.allclose(D['M0'],np.eye(4)))
PL=[lv[s:s+t] for s,t in zip(ls,lt)]
F=np.load(SD+'frame.npz'); c0,ax,b1,b2,R=[F[k] for k in 'c0 ax b1 b2 R'.split()]
near=np.linalg.norm(V-c0,axis=1)<25
cand=[i for i,f in enumerate(PL) if near[f].all()]
N=np.zeros((len(PL),3)); N[cand]=zone.pnormals(V,[PL[i] for i in cand])
Z,th,rho,h=zone.select(V,PL,N,c0,ax,b1,b2,R,local=cand)
sz=np.array([len(PL[i]) for i in Z]); print('zone polys',len(Z),'ngons',(sz>3).sum(),'max',sz.max())
loops,bad=zone.boundary_loops(PL,Z); print('loops',[len(l) for l in loops],'bad',len(bad))
P2=np.c_[(V-c0)@b1,(V-c0)@b2]
for l in loops: print(len(l),'cross',zone.seg_intersections(P2,l))
