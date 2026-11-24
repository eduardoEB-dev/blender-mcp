import bpy, numpy as np
out={}
for n in ('EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushNose','PlushTongue','PlushEarL','PlushEarR'):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v)
    out[n]=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
np.savez(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work\parts.npz',**out); print('ok')
