import bpy, numpy as np
OUT=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
def W(n):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world)
    v=np.array([x.co[:] for x in o.data.vertices]); v=v@M[:3,:3].T+M[:3,3]
    f=[list(p.vertices) for p in o.data.polygons]
    return v,f
names=['_TMP_Head_V5SmoothEyes_UpperFace','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','V5_GlueKey12','V5_GlueKey13','V5_PlushEarL','V5_PlushEarR']
d={}
for k,n in enumerate(names):
    v,f=W(n)
    L=max(len(x) for x in f); F=np.full((len(f),L),-1)
    for i,x in enumerate(f): F[i,:len(x)]=x
    d['v%d'%k]=v; d['f%d'%k]=F
    print(n,len(v),len(f),'maxpoly',L,'bbox',v.min(0).round(2),v.max(0).round(2))
np.savez_compressed(OUT+'parts.npz',names=np.array(names),**d)
