import numpy as np, time, bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=r'C:\Users\eduar\AppData\Local\Temp\hood'
d=np.load(S+'/orig.npz'); V,F=d['V'],d['F']
o7=np.load(S+'/outerf7.npy')
T=V[F]; C=T.mean(1); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
AV=[V]; AF=[F]; nv=len(V)
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith('Clean_') or not o.visible_get(): continue
    if o.name in ('Clean_Ear_L','Clean_Ear_R'): continue
    me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world)
    v=np.array([x.co[:] for x in me.vertices]); v=v@M[:3,:3].T+M[:3,3]
    if o.name in ('Clean_Head','Clean_Ear_R_Smooth','Clean_Ear_L_Smooth'): v=v-np.array([0,-158.04,70])
    v=v-np.array([200,0,0])
    f=np.array([t.vertices[:] for t in me.loop_triangles])+nv; nv+=len(v); AV.append(v); AF.append(f)
AV=np.concatenate(AV); AF=np.concatenate(AF)
bvh=BVHTree.FromPolygons(AV.tolist(),AF.tolist(),all_triangles=True)
k=np.arange(160)+.5; ph=np.arccos(1-2*k/160); th=np.pi*(1+5**.5)*k
Dd=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
idx=np.where(o7&(C[:,2]>86)&(C[:,0]>150)&(C[:,0]<245)&(C[:,1]<50))[0]
vis=np.zeros(len(idx),np.int16); t=time.time()
for j,i in enumerate(idx):
    o=Vector(C[i]+N[i]*0.03); n=N[i]
    for dd in Dd[Dd@n>0.1]:
        if bvh.ray_cast(o,Vector(dd),1000)[0] is None: vis[j]+=1
np.savez(S+'/vis.npz',idx=idx,vis=vis)
print(len(idx),(vis>0).sum(),(vis>2).sum(),round(time.time()-t,1))
