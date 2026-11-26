import bpy, hashlib, numpy as np
o=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]; s=bpy.data.objects["V5_PlushNose"]
print(len(o.data.vertices), [list(map(lambda x: round(x,4), r)) for r in o.matrix_world], "loc", tuple(o.location), "parent", o.parent)
print("eq src matrix", o.matrix_world==s.matrix_world, "basis eq", o.matrix_basis==s.matrix_basis)
a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a)
print("verts hash", hashlib.md5(a.tobytes()).hexdigest()[:12])
