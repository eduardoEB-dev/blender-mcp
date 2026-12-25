# vertical rays through the brim: gap width of the inner slit. args: npz png-data
import sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
f=sys.argv[-1]; d=np.load(f); c,t=d["c"],d["t"]; T=BVHTree.FromPolygons(c.tolist(),t.tolist()); p=c[t]; N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,2]
X=np.arange(420,556,1.); Y=np.arange(-93,27,1.); G=np.zeros((len(X),len(Y))); Zs=G*np.nan; ins=G.copy(); odd=0
for i,x in enumerate(X):
    for j,y in enumerate(Y):
        z=250.; h=[]
        while 1:
            r=T.ray_cast(Vector((x+.0137,y+.0171,z)),Vector((0,0,1)),60)
            if r[0] is None or len(h)>40: break
            h.append((r[0].z,-1 if N[r[2]]<0 else 1)); z=r[0].z+1e-5
        if len(h)<2: continue
        ins[i,j]=1
        if len(h)%2: odd+=1; continue
        for (a,_),(b,_) in zip(h[1:-1:2],h[2::2]):
            if b-a>G[i,j]: G[i,j]=b-a; Zs[i,j]=a
np.savez(f.replace(".npz","_gap.npz"),X=X,Y=Y,G=G,ins=ins,Zs=Zs); k=G>0; print("[",f[-12:],"columns",int(ins.sum()),"with slit",int(k.sum()),"odd",odd,"gap mm pct 5/50/95/max",np.percentile(G[k],[5,50,95,100]).round(4) if k.any() else "")
