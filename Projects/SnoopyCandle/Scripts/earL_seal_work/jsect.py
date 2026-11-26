# restore pre-step mesh, then READ-ONLY sections through the knife corner: planes normal to the knife-edge direction at offsets along it.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.geometry import intersect_line_plane
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bk = bpy.data.meshes['_TMP_Head_V5_EarLSealed_prejunction2']
old = D.data; D.data = bk; bk.name = '_TMP_Head_V5_EarLSealed'
if old.users == 0: bpy.data.meshes.remove(old)
bk2 = D.data.copy(); bk2.name = '_TMP_Head_V5_EarLSealed_prejunction2'
print('restored pre-step mesh')
bm = bmesh.new(); bm.from_mesh(D.data)
k0 = Vector((424.578, -39.906, 264.9)); k1 = Vector((425.078, -39.195, 264.157)); kd = (k1 - k0).normalized()
print('knife dir', tuple(round(x, 3) for x in kd))
NW = Vector((-0.82, 0.57, 0)).normalized(); a = (NW - kd * NW.dot(kd)).normalized(); b = kd.cross(a)
hats = {}
from mathutils.bvhtree import BVHTree
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
for off in (-0.3, 0.0, 0.3, 0.6):
    pc = k0 + kd * off; segs = []
    for f in bm.faces:
        if (f.calc_center_median() - pc).length > 3.5: continue
        vs = [v.co for v in f.verts]; pts = []
        for i in range(len(vs)):
            p, q = vs[i], vs[(i + 1) % len(vs)]; dp, dq = (p - pc).dot(kd), (q - pc).dot(kd)
            if dp * dq < 0: t = dp / (dp - dq); pts.append(p + (q - p) * t)
        if len(pts) == 2: segs.append(pts)
    P = [((p - pc).dot(a), (p - pc).dot(b)) for s in segs for p in s]
    P = sorted(set((round(x, 2), round(y, 2)) for x, y in P if abs(x) < 2.5 and abs(y) < 2.5), key=lambda t: math.atan2(t[1], t[0]))
    print('section off %.1f (a=toward hat side/wall normal, b=perp): %s' % (off, P[::max(1, len(P) // 24)]))
print('a axis', tuple(round(x, 3) for x in a), 'b axis', tuple(round(x, 3) for x in b))
bm.free()
