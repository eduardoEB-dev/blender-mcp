import bpy, numpy as np, bmesh
o=bpy.data.objects["V5_PlushNose"]; mw=o.matrix_world; m3=mw.to_3x3()
V=np.array([mw@v.co for v in o.data.vertices])
P=o.data.polygons
N=np.array([np.array((m3@p.normal).normalized()) for p in P]); A=np.array([p.area for p in P]); F=[p.vertices[:] for p in P]
i=int(np.argmax(A*(N@np.array([0.012,0.914,-0.406])>0.99)))
n=N[i]; print("n",n, "area",A[i])
al=np.where(N@n>0.99999)[0]
dd=np.array([V[list(F[j])].mean(0)@n for j in al])
vals,cnt=np.unique(dd.round(3),return_counts=True); print(list(zip(vals,cnt)))
d0=V[list(F[i])].mean(0)@n
flat=[j for j in al if abs(V[list(F[j])].mean(0)@n-d0)<0.005]
fv=sorted(set(k for j in flat for k in F[j]))
print("d0",d0,"flat faces",len(flat),"verts",len(fv),"area",A[flat].sum())
dv=V@n-d0
print("verts above plane >0.005:",(dv>0.005).sum(),"max",dv.max())
# by z bins count
h,b=np.histogram(dv,bins=[-25,-6,-4,-3,-2,-1.5,-1,-0.5,-0.25,-0.05,-0.005,0.005,0.3]); print(list(zip(b.round(3),h)))
np.save(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work\plane.npy",np.r_[n,[d0]])
