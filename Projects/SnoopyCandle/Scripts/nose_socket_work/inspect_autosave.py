# headless: list key objects + mesh hashes in the opened file
import bpy, hashlib, numpy as np
def h(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a)
    return hashlib.md5(a.tobytes() + np.array(o.matrix_world, np.float32).tobytes()).hexdigest()[:12]
print("FILE", bpy.data.filepath)
for n in ["_TMP_Head_V5SmoothEyes_EyesMirrorClean", "_TMP_V5_PlushNose_BackSmooth", "V5_PlushNose", "V5_GlueKey12", "V5_GlueKey13",
          "_TMP_V5_EyeR_SmoothJoin", "V5_EyeR_dome", "_TMP_V5_EyeL_SmoothJoin", "V5_EyeL_dome"]:
    o = bpy.data.objects.get(n)
    print("OBJ", n, None if not o else (o.data.name, len(o.data.vertices), h(o)))
print("NOBJ", len(bpy.data.objects))
