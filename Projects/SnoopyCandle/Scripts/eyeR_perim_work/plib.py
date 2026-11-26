import numpy as np, sys
from collections import defaultdict
sys.path.insert(0,'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from lib2 import frame, polar, Rof, pnormal, edges_of, triangulate_polys
SD='G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
def load_parts():
    return np.load(SD+'parts.npz')
def polys(D,k):
    ls,lt,lv=D['ls%d'%k],D['lt%d'%k],D['lv%d'%k]; return [lv[s:s+t] for s,t in zip(ls,lt)]
def tri_mesh(D,k):
    P=polys(D,k); T=[]
    for f in P:
        for j in range(1,len(f)-1): T.append((f[0],f[j],f[j+1]))
    return D['v%d'%k],np.array(T)
