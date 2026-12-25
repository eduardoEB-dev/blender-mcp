# head skin height along the insertion axis on a (u,v) grid
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
f=np.load("ear/smp.npz"); h=np.load("ear/H.npz"); c,t=h["c"],h["t"]; out={}
for k in("EL","ER"):
    fr=f[k+"_fr"]; N,cen,ex,ey=fr[:3],fr[4:7],fr[7:10],fr[10:13]; b=BVHTree.FromPolygons(c.tolist(),t[np.linalg.norm(c[t].mean(1)-cen,axis=1)<85].tolist())
    U=np.arange(-46,46.01,.5); V=np.arange(-50,60.01,.5); H=np.full((len(U),len(V)),np.nan)
    for i,u in enumerate(U):
        for j,v in enumerate(V):
            p=b.ray_cast(Vector(cen+ex*u+ey*v+N*45),Vector(-N),70)[0]
            if p: H[i,j]=(np.array(p)-cen)@N
    out[k]=H
np.savez("ear/skin.npz",U=U,V=V,**out)
