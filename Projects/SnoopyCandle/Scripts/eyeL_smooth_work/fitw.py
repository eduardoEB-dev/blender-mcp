import bpy, numpy as np
from mathutils.bvhtree import BVHTree
def wb(n):
    o=bpy.data.objects[n]; M=o.matrix_world; me=o.data
    return BVHTree.FromPolygons([M@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
parts=['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushEarL','_TMP_Hat_GreenCurve','V5_PlushNose']
PB={p:wb(p) for p in parts}
for h in HEADS:
    H=wb(h); print(h,[(p.replace('_TMP_','').replace('V5_',''),len(H.overlap(PB[p]))) for p in parts])
