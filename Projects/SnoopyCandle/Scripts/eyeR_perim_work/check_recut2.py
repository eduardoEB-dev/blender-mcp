# Verify flagged items: cut-surface crossings (locations), eye samples 'inside head' by ray parity, flipped pocket faces location.
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src = bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; rc = bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRRecut']
J = bpy.data.objects['_TMP_V5_EyeR_SmoothJoin']; Dm = bpy.data.objects['V5_EyeR_dome']; CJ = bpy.data.objects['_CUT_EyeR_Join']; CD = bpy.data.objects['_CUT_EyeR_Dome']
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized(); B1 = Vector((0.919, 0.395, 0)).normalized(); B2 = AX.cross(B1)
def pol(p): y = p - C0; return round(math.degrees(math.atan2(y.dot(B2), y.dot(B1)))), round(math.hypot(y.dot(B1), y.dot(B2)), 1), round(y.dot(AX), 1)
def region(t): return 'bridge' if (t > 110 or t < -150) else ('lower' if -150 <= t <= -30 else 'upper/outer')
def bvh(o, rad=None):
    M = o.matrix_world; vs = [M @ v.co for v in o.data.vertices]; fl = [tuple(p.vertices) for p in o.data.polygons]
    if rad: fl = [f for f in fl if (vs[f[0]] - C0).length < rad]
    return BVHTree.FromPolygons(vs, fl), vs, fl
TR, VR, FR = bvh(rc, 28); TCJ, _, _ = bvh(CJ); TCD, _, _ = bvh(CD)
sr = [(i, j) for i, j in TR.overlap(TR) if i < j and not set(FR[i]) & set(FR[j])]
def cen(f): return sum((VR[k] for k in FR[f]), Vector()) / len(FR[f])
def oncut(c): return TCJ.find_nearest(c, 0.05)[0] is not None or TCD.find_nearest(c, 0.05)[0] is not None
cut_pairs = [p for p in sr if oncut(cen(p[0])) or oncut(cen(p[1]))]
print('cut-surface crossings at (theta,r,h):', sorted(set(pol(cen(p[0])) for p in cut_pairs)))
ar = [min(rc.data.polygons[FR.index(FR[p[0]])].area if False else 0, 0) for p in cut_pairs]
# parity: count head-surface crossings along a fixed ray; odd = inside
TA, _, _ = bvh(src); TB, _, _ = bvh(rc)
def inside(T, p, d=Vector((0.31, -0.8, 0.51)).normalized()):
    c = 0; o = p.copy()
    for _ in range(60):
        h = T.ray_cast(o + d * 1e-5, d, 500)
        if h[0] is None: break
        c += 1; o = h[0]
    return c % 2 == 1
def inside2(T, p): return inside(T, p) and inside(T, p, Vector((-0.6, -0.3, 0.74)).normalized())
samp = []
for o in (J, Dm):
    Mo = o.matrix_world; vv = [Mo @ v.co for v in o.data.vertices]
    samp += vv + [sum((vv[k] for k in p.vertices), Vector()) / len(p.vertices) for p in o.data.polygons]
res = {}
for s in samp:
    h = TB.find_nearest(s, 1.0)
    if h[0] is None or (s - h[0]).dot(h[1]) > -0.02: continue
    r = region(pol(s)[0]); k = res.setdefault(r, [0, 0, 0.0])
    k[0] += 1
    if inside2(TB, s): k[1] += 1; k[2] = max(k[2], h[3])
print('EYE samples flagged inside recut head (nearest-normal) vs confirmed by 2-ray parity [flagged, confirmed, max depth]:', res)
res0 = {}
for s in samp:
    h = TA.find_nearest(s, 1.0)
    if h[0] is None or (s - h[0]).dot(h[1]) > -0.02: continue
    r = region(pol(s)[0]); k = res0.setdefault(r, [0, 0, 0.0]); k[0] += 1
    if inside2(TA, s): k[1] += 1; k[2] = max(k[2], h[3])
print('same for SOURCE head:', res0)
