import bpy,numpy as np,json
from pathlib import Path
o=bpy.data.objects['_SC_Rest_Rebuild'];a=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(o.matrix_world);w=a@m[:3,:3].T+m[:3,3]
for p in [(201.2,-51.7,265.1),(297.6,29.7,265.9)]:
 d=np.linalg.norm(w-np.array(p),axis=1);idx=np.argsort(d)[:5];print([(int(i),w[i].tolist()) for i in idx])
np.savez('D:/Blender/blender-mcp/scratch/hat_drop_before.npz',world=w)
