# READ-ONLY: surface quality + visibility + hat overlap of the right-ear seal on _TMP_Head_V5_EarRSealed.
import bpy, bmesh, math, numpy as np, pickle
from collections import defaultdict, Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
new = pickle.load(open(SD + 'verify_new.pkl', 'rb'))['new']
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; me = D.data
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']
BS = BVHTree.FromPolygons([v.co for v in Sx.data.vertices], [tuple(p.vertices) for p in Sx.data.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons]); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
def hb(nm, zero=False):
    g = bpy.data.objects[nm]; Mg = g.matrix_world.copy()
    if zero: Mg.translation = Vector((0, 0, 0))
    return BVHTree.FromPolygons([Mg @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons])
BG = hb('_TMP_Hat_GreenCurve', True); BR = hb('V5_HatRest'); BB = hb('V5_Brim')
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.normal_update()
nf = [f for f in bm.faces if any(new[v.index] for v in f.verts)]
# classify new faces after seal: inside ear (to be cut), covered by ear, under hat, visible
cls = {}
for f in nf:
    c = f.calc_center_median(); co, n, i, d = BE.find_nearest(c, 40.0); s = (c - co).dot(n) if co is not None else 9
    if s < 0: cls[f.index] = 'inside'
    elif BE.ray_cast(c + f.normal * 0.01, f.normal, 25.0)[0] is not None: cls[f.index] = 'covered'
    elif any(B.ray_cast(c + f.normal * 0.01, f.normal, 25.0)[0] is not None for B in (BG, BB)): cls[f.index] = 'hat'
    else: cls[f.index] = 'visible'
print('new faces by class:', dict(Counter(cls.values())), '| area', {k: round(sum(bm.faces[i].calc_area() for i in cls if cls[i] == k)) for k in set(cls.values())})
vis = set(i for i in cls if cls[i] == 'visible')
def dihed(fs, pool):
    out = {}
    for i in fs:
        f = bm.faces[i]; a = [math.degrees(f.normal.angle(g.normal, 0)) for e in f.edges for g in e.link_faces if g is not f and g.index in pool]
        if a: out[i] = max(a)
    return out
dv = dihed(vis, vis | set(f.index for f in bm.faces if not any(new[v.index] for v in f.verts) and (f.calc_center_median() - Vector((525, 0, 220))).length < 60))
by = defaultdict(list)
for i, a in dv.items(): by[reg(bm.faces[i].calc_center_median())].append(a)
print('SURFACE visible new faces, max dihedral to neighbours (reference clean skin: p50 1.3 p95 2.8 p99 3.9):')
for g in ('front', 'lower', 'back', 'top'):
    if by[g]: a = np.array(by[g]); print('   %-5s faces %4d p50 %.1f p95 %.1f p99 %.1f max %.1f | >3.9 deg: %d' % (g, len(a), np.median(a), np.percentile(a, 95), np.percentile(a, 99), a.max(), (a > 3.9).sum()))
# boundary normal jump: edges between new visible face and kept face
jump = []
for i in vis:
    f = bm.faces[i]
    for e in f.edges:
        for g in e.link_faces:
            if g is not f and not any(new[v.index] for v in g.verts): jump.append(math.degrees(f.normal.angle(g.normal, 0)))
if jump: j = np.array(jump); print('BOUNDARY normal jump (visible new vs kept): n %d p50 %.1f p95 %.1f max %.1f' % (len(j), np.median(j), np.percentile(j, 95), j.max()))
# displacement of visible new verts from the source (pre-seal) surface
vv = set(v.index for i in vis for v in bm.faces[i].verts if new[v.index]); dd = []
for x in vv:
    co, n, i, d = BS.find_nearest(bm.verts[x].co, 10.0)
    if co is not None: dd.append(((bm.verts[x].co - co).dot(n), reg(bm.verts[x].co)))
dd_ = np.array([a for a, _ in dd]); print('DISPLACEMENT visible new verts from pre-seal skin (+ = outward): n %d p5 %.3f p50 %.3f p95 %.3f min %.3f max %.3f' % (len(dd_), np.percentile(dd_, 5), np.median(dd_), np.percentile(dd_, 95), dd_.min(), dd_.max()))
for g in ('front', 'lower', 'back', 'top'):
    a = np.array([x for x, r in dd if r == g])
    if len(a): print('   %-5s n %4d p5 %.3f p50 %.3f p95 %.3f |max| %.3f' % (g, len(a), np.percentile(a, 5), np.median(a), np.percentile(a, 95), np.abs(a).max()))
# on-plane new verts: under hat?
op = [v for v in bm.verts if new[v.index] and abs(v.co.z - 259.62) < 1e-4]
uh = sum(1 for v in op if BG.ray_cast(v.co + Vector((0, 0, 0.01)), Vector((0, 0, 1)), 30.0)[0] is not None or BB.ray_cast(v.co + Vector((0, 0, 0.01)), Vector((0, 0, 1)), 30.0)[0] is not None)
inear = sum(1 for v in op if (lambda r: r[0] is not None and (v.co - r[0]).dot(r[1]) < 0)(BE.find_nearest(v.co, 30.0)))
print('ON-PLANE new verts (z=259.62) %d: under hat/brim %d, inside ear %d, other (visible flat) %d' % (len(op), uh, inear, len(op) - uh - inear))
# hat overlap of new verts (off seat plane)
for lab, B in (('GreenCurve seated', BG), ('V5_HatRest', BR), ('V5_Brim', BB)):
    dep = []
    for x in np.nonzero(new)[0]:
        p = bm.verts[x].co
        if abs(p.z - 259.62) < 1e-4: continue
        co, n, i, d = B.find_nearest(p, 1.0)
        if co is not None and (p - co).dot(n) < -1e-4: dep.append((d, tuple(round(c, 2) for c in p)))
    dep.sort(reverse=True); print('HAT %-18s new verts inside %d max %.4f %s' % (lab, len(dep), dep[0][0] if dep else 0, dep[:3]))
# long edges
le = sorted([(e.calc_length(), tuple(round(c, 2) for c in e.verts[0].co), tuple(round(c, 2) for c in e.verts[1].co)) for f in nf for e in f.edges], reverse=True)[:3]
print('longest edges on new faces:', le)
pickle.dump(dict(cls=cls), open(SD + 'verify2_cls.pkl', 'wb'))
bm.free()
