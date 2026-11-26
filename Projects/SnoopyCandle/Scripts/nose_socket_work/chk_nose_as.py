import bpy, hashlib, numpy as np
o=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]
print("AS", [list(map(lambda x: round(x,4), r)) for r in o.matrix_world], tuple(o.location))
a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a)
print("AS verts hash", hashlib.md5(a.tobytes()).hexdigest()[:12])
