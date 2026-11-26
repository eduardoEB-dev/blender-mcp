# Measure fold fins above/left of nose on NoseSealed (read-only) + frame viewport on the strip.
import bpy, bmesh, numpy as np, math
from mathutils import Vector
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(p): p = np.array(p) - cen; return np.array([p @ u, p @ w, p @ n])
S = bpy.data.objects["_TMP_Head_V5SmoothEyes_NoseSealed"]
bm = bmesh.new(); bm.from_mesh(S.data); bm.normal_update()
from mathutils.kdtree import KDTree
kd = KDTree(len(bm.verts))
for v in bm.verts: kd.insert(v.co, v.index)
kd.balance(); bm.verts.ensure_lookup_table()
fold = []
for e in bm.edges:
    if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) > math.radians(120):
        c = fr((e.verts[0].co + e.verts[1].co) / 2)
        if math.hypot(c[0], c[1]) < 30 and abs(c[2]) < 9: fold.append(e)
# cluster
cl = []
for e in fold:
    c = (e.verts[0].co + e.verts[1].co) / 2
    for g in cl:
        if any((c - x).length < 2.0 for x in g['c']): g['e'].append(e); g['c'].append(c); break
    else: cl.append({'e': [e], 'c': [c]})
for g in cl:
    fs = {f for e in g['e'] for f in e.link_faces}; vs = {v for f in fs for v in f.verts}
    C = sum(g['c'], Vector()) / len(g['c'])
    ring = [bm.verts[i] for (_, i, d) in kd.find_range(C, 2.5) if bm.verts[i] not in vs]
    P = np.array([v.co for v in ring]); m = P.mean(0); U, s, Vt = np.linalg.svd(P - m); nn = Vt[2]
    # local quadratic fit height
    A = np.c_[np.ones(len(P)), (P - m) @ Vt[0], (P - m) @ Vt[1], ((P - m) @ Vt[0]) ** 2, ((P - m) @ Vt[0]) * ((P - m) @ Vt[1]), ((P - m) @ Vt[1]) ** 2]
    cf = np.linalg.lstsq(A, (P - m) @ nn, rcond=None)[0]
    def hres(p):
        q = np.array(p) - m; a, b = q @ Vt[0], q @ Vt[1]; return q @ nn - np.array([1, a, b, a * a, a * b, b * b]) @ cf
    hr = [hres(v.co) for v in vs]
    span = max((a.co - b.co).length for a in vs for b in vs)
    cc = fr(C)
    print("FOLD cluster: %d fold edges, %d faces, extent %.2f mm, fin height off local surface max %.3f mm | phi %.0f rho %.1f | world %s | fold-face area %.4f mm2" % (
        len(g['e']), len(fs), span, max(abs(x) for x in hr), math.degrees(math.atan2(cc[1], cc[0])), math.hypot(cc[0], cc[1]), tuple(np.array(C).round(2)), sum(f.calc_area() for f in fs)))
bm.free()
# frame: strip above nose between phi -165 and -90
tgt = Vector((453.0, -67.0, 231.0))
dirv = Vector((0.15, 0.85, -0.5)).normalized()   # view direction (from front-left, slightly above)
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; sp.shading.type = 'SOLID'; r3 = sp.region_3d
            if r3: r3.view_location = tgt; r3.view_distance = 45; r3.view_perspective = 'PERSP'; r3.view_rotation = dirv.to_track_quat('-Z', 'Y')
print("framed strip; visible heads:", [o.name for o in bpy.data.objects if o.type == 'MESH' and o.visible_get() and 'Head' in o.name])
