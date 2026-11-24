import bpy,json,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
from mathutils import Vector
coords=np.array(json.loads(Path('C:/Users/eduar/.codex/attachments/1783eb77-89e1-41d2-8de7-c82314e84613/Pasted text.txt').read_text()))
out={}
for name in ['_SC_Rest_Rebuild','HatCuff']:
 o=bpy.data.objects[name]
 if o.mode=='EDIT':o.update_from_editmode()
 k=KDTree(len(o.data.vertices))
 for v in o.data.vertices:k.insert(o.matrix_world@v.co,v.index)
 k.balance();d=np.array([k.find(Vector(p))[2] for p in coords])
 out[name]={'exact_matches':int((d<.002).sum()),'samples':len(d),'distance_p50_p95':np.percentile(d,[50,95]).tolist()}
print(json.dumps(out))
