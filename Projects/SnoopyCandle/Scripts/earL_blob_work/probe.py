import bpy, json, numpy as np
from mathutils.kdtree import KDTree
P=np.array(json.load(open(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_blob_work/picks.json')))
out=[bpy.data.filepath, 'mode', bpy.context.mode, 'active', getattr(bpy.context.active_object,'name',None), 'n',len(P)]
for o in bpy.data.objects:
    if o.type!='MESH' or not o.visible_get(): continue
    M=o.matrix_world; V=[M@v.co for v in o.data.vertices]
    if not V: continue
    a=np.array([v[:] for v in V])
    if (a.min(0)>P.max(0)+3).any() or (a.max(0)<P.min(0)-3).any(): continue
    kd=KDTree(len(V))
    for i,v in enumerate(V): kd.insert(v,i)
    kd.balance()
    d=np.array([kd.find(p)[2] for p in P])
    out.append((o.name,len(V),round(float(d.max()),4),int((d<1e-3).sum())))
e=bpy.data.objects['PlushEarL']; a=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices])
out.append(('earL bbox',a.min(0).round(2).tolist(),a.max(0).round(2).tolist()))
e=bpy.data.objects['PlushEarR']; a=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices])
out.append(('earR bbox',a.min(0).round(2).tolist(),a.max(0).round(2).tolist()))
print(out)
result=str(out)
