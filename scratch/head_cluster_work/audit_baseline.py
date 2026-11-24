import bpy,numpy as np
from pathlib import Path
W=Path(r'D:\Blender\blender-mcp\scratch\head_cluster_work');o=bpy.data.objects['head_PRE_FOLDED_CLUSTER_BACKUP'];o.data.calc_loop_triangles();np.save(W/'before_triangles.npy',np.array([t.vertices[:] for t in o.data.loop_triangles]));print('baseline triangles exported')
