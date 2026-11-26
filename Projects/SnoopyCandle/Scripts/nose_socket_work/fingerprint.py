# Fingerprint approved objects (verts, faces, matrix). Prints FP lines; used live and headless.
import bpy, hashlib, numpy as np
NAMES = ["_TMP_Head_V5SmoothEyes_NoseRelief", "_TMP_V5_PlushNose_BackSmooth", "V5_GlueKey12", "V5_GlueKey13",
         "_TMP_V5_EyeR_SmoothJoin", "V5_EyeR_dome", "_TMP_V5_EyeL_SmoothJoin", "V5_EyeL_dome"]
for nm in NAMES:
    o = bpy.data.objects.get(nm)
    if o is None: print("FP", nm, "MISSING"); continue
    me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    ps = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", ps)
    mw = np.array(o.matrix_world, np.float64).round(6)
    h = hashlib.md5(co.tobytes() + lv.tobytes() + ps.tobytes() + mw.tobytes()).hexdigest()[:16]
    print("FP %-36s v%7d f%7d %s lib=%s" % (nm, len(me.vertices), len(me.polygons), h, o.library or me.library))
print("FILE", bpy.data.filepath)
