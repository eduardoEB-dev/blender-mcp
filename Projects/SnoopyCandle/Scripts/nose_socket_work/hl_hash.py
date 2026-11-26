import bpy, hashlib, numpy as np
o=bpy.data.objects["_TMP_Head_V5SmoothEyes_EyesMirrorClean"]; a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a)
print("HH", hashlib.md5(a.tobytes()).hexdigest()[:12])
