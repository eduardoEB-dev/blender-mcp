import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R0 = bpy.data.objects["_TMP_Head_V5SmoothEyes_NoseRecut"].data; R1 = bpy.data.objects["_TMP_Head_V5SmoothEyes_NoseRelief"].data
A = np.empty(len(R0.vertices) * 3); R0.vertices.foreach_get("co", A); A = A.reshape(-1, 3)
Bv = np.empty(len(R1.vertices) * 3); R1.vertices.foreach_get("co", Bv); Bv = Bv.reshape(-1, 3)
D = Bv - A; mvd = np.where(np.linalg.norm(D, axis=1) > 1e-7)[0]
Nn = bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]
TN = BVHTree.FromPolygons([Nn.matrix_world @ v.co for v in Nn.data.vertices], [tuple(p.vertices) for p in Nn.data.polygons])
bad = 0; nearkey = []
for i in mvd:
    p = Vector(A[i]); h = TN.find_nearest(p)
    s = Vector(D[i]).dot(h[1])   # >0 = moved along nose outward normal = away from nose (good)
    if s < 0: bad += 1
    c = fr(A[i])
    if math.hypot(c[0], c[1]) < 9 or s < 0:
        nearkey.append((round(s, 4), tuple(np.round(c, 4)), round(float(np.linalg.norm(D[i])), 4), round(h[3], 4)))
print("moved", len(mvd), "moved toward nose", bad)
for r in sorted(nearkey)[:25]: print("  dot %s at (x,y,z) %s mag %s dist_to_nose %s" % r)
