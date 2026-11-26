# Live Blender (socket): build/replace dup object from a state npz, keep source untouched, verify vs source. NEVER saves.
# globals expected: STATE (file name in work dir)
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
SRC = '_TMP_Head_V5SmoothEyes_UpperFace'; DUP = '_TMP_Head_V5SmoothEyes_EyeRPerim'
EYE = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome']; EYEL = ['_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
src = bpy.data.objects[SRC]
assert np.allclose(np.array(src.matrix_world), np.eye(4))
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYE + EYEL}
S = np.load(SD + STATE); V = S['V']; _lv = S['lv']; F = [_lv[s:s + t].tolist() for s, t in zip(S['ls'], S['lt'])]
me = bpy.data.meshes.new(DUP + '_tmpmesh'); me.from_pydata(V.tolist(), [], F); me.update()
bad = me.validate(verbose=False)
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
if DUP in bpy.data.objects:
    dup = bpy.data.objects[DUP]; old = dup.data; dup.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
else:
    dup = bpy.data.objects.new(DUP, me)
    for c in src.users_collection: c.objects.link(dup)
me.name = DUP
dup.matrix_world = src.matrix_world.copy()
dup.color = src.color
dup.hide_set(False); src.hide_set(True)
print('DUP', dup.name, 'verts', len(me.vertices), 'faces', len(me.polygons), 'validate changed', bad, '| src verts', len(src.data.vertices))

C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized()
def wverts(o):
    M = o.matrix_world; return [M @ v.co for v in o.data.vertices]
def bvh(o):
    vs = wverts(o); return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons]), vs
Teye = {n: bvh(bpy.data.objects[n]) for n in EYE + EYEL}
TA, VA = bvh(src); TB, VB = bvh(dup)
RAD = 26
def eye_stats(vs, tag, names):
    loc = [v for v in vs if (v - C0).length < RAD]; out = {}
    for n in names:
        T = Teye[n][0]; cont = []; pen = []
        for v in loc:
            co, nrm, idx, d = T.find_nearest(v, 1.0)
            if co is None: continue
            if d < 0.05: cont.append(v.copy())
            if (v - co).dot(nrm) < 0 and d > 1e-5: pen.append((d, v.copy()))
        out[n] = (cont, pen)
        print('EYE %s %-26s contacts(<0.05) %4d  head verts inside %3d  max depth %.4f' % (tag, n, len(cont), len(pen), max([p[0] for p in pen], default=0)))
    return out
eA = eye_stats(VA, 'source', EYE + EYEL); eB = eye_stats(VB, 'repair', EYE + EYEL)
for n in EYE + EYEL:
    ca, cb = eA[n][0], eB[n][0]
    kb = KDTree(max(len(cb), 1))
    for i, v in enumerate(cb): kb.insert(v, i)
    kb.balance()
    dd = [kb.find(v)[2] if cb else 99 for v in ca]
    ka = KDTree(max(len(ca), 1))
    for i, v in enumerate(ca): ka.insert(v, i)
    ka.balance()
    newc = [v for v in cb if not ca or ka.find(v)[2] > 0.01]
    print('CONTACT %-26s source contacts kept (<0.01): %d/%d worst %.4f | new contact locations %d' % (n, sum(d < 0.01 for d in dd), len(ca), max(dd, default=0), len(newc)))
def eye_in_head(T, tag):
    for n in EYE + EYEL:
        cnt = 0; mx = 0
        for v in wverts(bpy.data.objects[n]):
            co, nrm, idx, d = T.find_nearest(v, 1.0)
            if co is not None and (v - co).dot(nrm) < 0 and d > 1e-5: cnt += 1; mx = max(mx, d)
        print('EYEVERTS-IN-HEAD %s %-26s %d max %.4f' % (tag, n, cnt, mx))
eye_in_head(TA, 'source'); eye_in_head(TB, 'repair')
def exposure(Th, d, names):
    d = Vector(d).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u.cross(d); hits = []
    for a in np.arange(-24, 24.01, 0.2):
        for b in np.arange(-20, 20.01, 0.2):
            o = C0 + Vector((-8, 0, 0)) + u * a + w * b - d * 60
            hh = Th.ray_cast(o, d, 200); best = (hh[3] if hh[0] else 1e9, 'H')
            for n in names:
                r = Teye[n][0].ray_cast(o, d, 200)
                if r[0] and r[3] < best[0]: best = (r[3], n)
            hits.append(best[1] in EYE)
    return np.array(hits)
for dv in [(0, 0.913, -0.407), tuple(-AX), (-0.35, 0.9, -0.2), (0.35, 0.9, -0.2), (0, 0.75, 0.63), (0, 0.97, 0.25)]:
    ea = exposure(TA, dv, EYE + EYEL); eb = exposure(TB, dv, EYE + EYEL)
    print('EXPOSURE EyeR view %s: eye rays source %d repair %d changed %d (eye->head %d, head->eye %d)' % (
        tuple(round(x, 2) for x in dv), ea.sum(), eb.sum(), (ea != eb).sum(), (ea & ~eb).sum(), (~ea & eb).sum()))
for n, m in mw0.items(): assert [list(r) for r in bpy.data.objects[n].matrix_world] == m
print('EYE poses unchanged: yes')
def mq(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); M = o.matrix_world
    nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
    wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    lo = sum(1 for v in bm.verts if not v.link_faces)
    Fl = [f for f in bm.faces if (M @ f.calc_center_median() - C0).length < RAD]
    deg = sum(1 for f in Fl if f.calc_area() < 1e-6)
    vs = [M @ v.co for v in bm.verts]; fl = [tuple(v.index for v in f.verts) for f in Fl]
    T = BVHTree.FromPolygons(vs, fl); pairs = T.overlap(T)
    si = sum(1 for i, j in pairs if i < j and not (set(fl[i]) & set(fl[j])))
    bm.free(); return nm, op, wn, lo, deg, si, len(Fl)
for o in (src, dup):
    r = mq(o)
    print('MESH %-36s nonmanifold %d open %d inconsistent-winding %d loose %d | local faces %d degenerate %d self-int pairs %d' % ((o.name,) + r[:4] + (r[6], r[4], r[5])))
print('NOT SAVED')
