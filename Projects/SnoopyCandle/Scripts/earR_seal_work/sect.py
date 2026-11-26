# READ-ONLY: post-cut fate of flagged areas on _TMP_Head_V5_EarRSealed using cutter proxy = seated ear + CL mm (removed if signed dist
# to ear < CL). Classes: removed / covered by ear / under hat / visible. Back band: outward rise vs ear exposure (orig vs sealed).
import bpy, bmesh, math, numpy as np, pickle
from collections import Counter, defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
CL = 0.15
new = pickle.load(open(SD + 'verify_new.pkl', 'rb'))['new']
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; bm = bmesh.new(); bm.from_mesh(D.data); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.normal_update()
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']; BS = BVHTree.FromPolygons([v.co for v in Sx.data.vertices], [tuple(p.vertices) for p in Sx.data.polygons])
BD = BVHTree.FromBMesh(bm)
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0)); M3 = M.to_3x3()
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons]); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
def hb(nm, zero=False):
    g = bpy.data.objects[nm]; Mg = g.matrix_world.copy()
    if zero: Mg.translation = Vector((0, 0, 0))
    return BVHTree.FromPolygons([Mg @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons])
BG = hb('_TMP_Hat_GreenCurve', True); BB = hb('V5_Brim')
def sdE(p):
    co, n, i, d = BE.find_nearest(p, 40.0); return (p - co).dot(n) if co is not None else 99.0
def fate(f):
    c = f.calc_center_median()
    if sdE(c) < CL: return 'removed'
    o = c + f.normal * 0.01
    if BE.ray_cast(o, f.normal, 25.0)[0] is not None: return 'covered-ear'
    if BG.ray_cast(o, f.normal, 25.0)[0] is not None or BB.ray_cast(o, f.normal, 25.0)[0] is not None: return 'under-hat'
    return 'visible'
def dih(f): return max([math.degrees(f.normal.angle(g.normal, 0)) for e in f.edges for g in e.link_faces if g is not f] or [0])
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
# A) red fold neighbourhood + big boundary face
for lab, c0, r in (('RED top-back fold', Vector((518.0, 19.5, 257.8)), 2.5), ('TOP-FRONT', Vector((517.5, -20.5, 254.5)), 2.5)):
    fs = [f for f in bm.faces if (f.calc_center_median() - c0).length < r and any(new[v.index] for v in f.verts)]
    cnt = Counter(); rough = Counter(); worst = defaultdict(float)
    for f in fs:
        k = fate(f); a = dih(f); cnt[k] += 1
        if a > 3.9: rough[k] += 1; worst[k] = max(worst[k], a)
    print('%s (r %.1f): new faces %d by fate %s | rough(>3.9) by fate %s | worst %s' % (lab, r, len(fs), dict(cnt), dict(rough), {k: round(v, 1) for k, v in worst.items()}))
big = [f for f in bm.faces if f.calc_area() > 20 and (f.calc_center_median() - Vector((520.2, 22.9, 250.3))).length < 6]
for f in big: print('BIG boundary face %d area %.1f centre %s: fate %s, dihedral %.1f, verts %s' % (f.index, f.calc_area(), tuple(round(x, 2) for x in f.calc_center_median()), fate(f), dih(f), [tuple(round(x, 2) for x in v.co) for v in f.verts]))
# B) back band: verts moved out > 0.3 mm in back region
rows = []
for v in bm.verts:
    if not new[v.index] or not (v.co.y > cy and 212 < v.co.z < 259.6): continue
    co, n, i, d = BS.find_nearest(v.co, 10.0)
    if co is None: continue
    rise = (v.co - co).dot(n)
    if rise < 0.3: continue
    fs = [fate(f) for f in v.link_faces]; ft = 'visible' if 'visible' in fs else Counter(fs).most_common(1)[0][0]
    rows.append((rise, ft, round(sdE(v.co), 3), tuple(round(x, 2) for x in v.co)))
print('BACK band verts risen > 0.3 mm: %d by fate %s' % (len(rows), dict(Counter(r[1] for r in rows))))
vis = [r for r in rows if r[1] == 'visible']
if vis:
    a = np.array([r[0] for r in vis]); e = np.array([r[2] for r in vis]); print('  surviving visible rise: n %d p50 %.2f p95 %.2f max %.2f | dist to ear p50 %.2f min %.2f max %.2f' % (len(a), np.median(a), np.percentile(a, 95), a.max(), np.median(e), e.min(), e.max()))
    for zb in range(212, 260, 6):
        s = [r for r in vis if zb <= r[3][2] < zb + 6]
        if s: w = max(s); print('   z %d-%d: n %3d max rise %.2f at %s (ear dist %.2f)' % (zb, zb + 6, len(s), w[0], w[3], w[2]))
# C) ear exposure, original head vs sealed head (outside head = exposed), back region detail
O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; BO = BVHTree.FromPolygons([O.matrix_world @ v.co for v in O.data.vertices], [tuple(p.vertices) for p in O.data.polygons])
ex = defaultdict(lambda: [0.0, 0.0]); lost = []
for p in E.data.polygons:
    c = M @ p.center; g = reg(c); st = []
    for B in (BO, BD):
        co, n, i, d = B.find_nearest(c, 3.0); st.append(co is None or (c - co).dot(n) > 0.05)
    if st[0]: ex[g][0] += p.area
    if st[1]: ex[g][1] += p.area
    if st[0] and not st[1]: lost.append((p.area, tuple(round(x, 1) for x in c), g))
print('EAR exposed area (outside head by >0.05) original -> sealed (pre-cut; cut will only expose more):')
for g in ('front', 'lower', 'back', 'top'): print('   %-5s %.0f -> %.0f mm2' % (g, ex[g][0], ex[g][1]))
lc = Counter(r[2] for r in lost); print('  ear faces exposed on original but covered on sealed: %d (%.1f mm2) by region %s' % (len(lost), sum(r[0] for r in lost), dict(lc)))
lb = [r for r in lost if r[2] == 'back']
if lb: P = np.array([r[1] for r in lb]); print('  back ones bbox %s..%s' % (P.min(0), P.max(0)))
pickle.dump(dict(rows=rows, lost=lost), open(SD + 'sect.pkl', 'wb'))
bm.free()
