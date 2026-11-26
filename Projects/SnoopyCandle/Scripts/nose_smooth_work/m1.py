import bpy, bmesh, numpy as np
from mathutils import Vector
def W(o):
    v=np.array([o.matrix_world@x.co for x in o.data.vertices]); return v
for n in ["V5_PlushNose","V5_GlueKey12","V5_GlueKey13","PlushNose","_TMP_Head_V5SmoothEyes_EyesMirrorClean"]:
    o=bpy.data.objects[n]; v=W(o)
    print(n, [c.name for c in o.users_collection], "loc",tuple(round(x,3) for x in o.location),"rot",tuple(round(x,4) for x in o.rotation_euler),"sc",tuple(round(x,4) for x in o.scale))
    print("  min",v.min(0).round(2),"max",v.max(0).round(2))
o=bpy.data.objects["V5_PlushNose"]
mw=o.matrix_world; m3=mw.to_3x3()
# face normals clusters: flat back plane
import collections
P=o.data.polygons
N=np.array([(m3@p.normal).normalized() for p in P]); A=np.array([p.area for p in P]); C=np.array([mw@p.center for p in P])
print("faces",len(P),"tris?",all(len(p.vertices)==3 for p in P))
# biggest area normal direction
idx=np.argsort(-A)[:10]
for i in idx: print(" bigface",A[i].round(2),N[i].round(3),C[i].round(2))
bm=bmesh.new(); bm.from_mesh(o.data)
print("nonman",sum(1 for e in bm.edges if not e.is_manifold),"verts",len(bm.verts))
