import bpy, numpy as np
o=bpy.data.objects["V5_PlushNose"]; mw=o.matrix_world; m3=mw.to_3x3()
V=np.array([mw@v.co for v in o.data.vertices])
F=np.array([p.vertices[:] for p in o.data.polygons])
N=np.array([(m3@p.normal).normalized() for p in o.data.polygons]); A=np.array([p.area for p in o.data.polygons]); C=V[F].mean(1)
n=np.array([0.012,0.914,-0.406]); n/=np.linalg.norm(n)
d=C@n
on=(N@n>0.999)
print("faces aligned +n",on.sum(),"area",A[on].sum().round(1))
h,b=np.histogram(d[on],bins=20); print(list(zip(b.round(3),h)))
on2=(N@n<-0.999); print("faces -n",on2.sum(), np.unique(d[on2].round(2)))
dv=V@n; print("vert d range",dv.min().round(3),dv.max().round(3))
h,b=np.histogram(dv,bins=30); print(list(zip(b.round(2),h)))
for k in ["V5_GlueKey12","V5_GlueKey13"]:
    k=bpy.data.objects[k]; KV=np.array([k.matrix_world@v.co for v in k.data.vertices]); print(k.name,"d",(KV@n).min().round(3),(KV@n).max().round(3))
