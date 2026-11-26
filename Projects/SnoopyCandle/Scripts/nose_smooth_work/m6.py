import bpy, bmesh, numpy as np
WD=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl=np.load(WD+r"\plane.npy"); n=pl[:3]; d0=pl[3]
cen=np.array([462.955,-73.308,221.626]); cen=cen-(cen@n-d0)*n
u=np.cross(n,[0,0,1.0]); u/=np.linalg.norm(u); w=np.cross(n,u)
o=bpy.data.objects["V5_PlushNose"]; mw=o.matrix_world
V=np.array([mw@v.co for v in o.data.vertices])-cen
x,y,z=V@u,V@w,V@n
for k in ["V5_GlueKey12","V5_GlueKey13"]:
    K=np.load(WD+rf"\{k}.npy")-cen; print(k,"x",(K@u).min().round(2),(K@u).max().round(2),"y",(K@w).min().round(2),(K@w).max().round(2))
m=(np.abs(x)<9)&(np.abs(y)<5)&(z<-0.001)&(z>-5)
idx=np.where(m)[0]
for i in idx[np.argsort(z[idx])][:400:1]:
    pass
print("pocket-ish verts",m.sum())
import collections
print(sorted(collections.Counter(np.round(z[m],2)).items()))
sel=m&(z>-0.5); print(np.c_[x[sel],y[sel],z[sel]].round(3))
