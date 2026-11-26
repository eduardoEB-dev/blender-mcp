import bpy, hashlib, numpy as np
o=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]; a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a)
print("NH", hashlib.md5(a.tobytes()).hexdigest()[:12], [list(r) for r in o.matrix_world] == [list(r) for r in bpy.data.objects["V5_PlushNose"].matrix_world])
