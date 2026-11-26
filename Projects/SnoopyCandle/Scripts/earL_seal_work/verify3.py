# Live Blender READ-ONLY (+ removes failed helper _TMP_CUT_EarL_Clean): crease ends, bulge outside seated ear, robust exposure, rim gap.
import bpy, bmesh, math, pickle, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
o = bpy.data.objects.get('_TMP_CUT_EarL_Clean')
if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m); print('removed helper _TMP_CUT_EarL_Clean')
O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; R = bpy.data.objects['_TMP_Head_V5_EarLSealed']; E = bpy.data.objects['V5_PlushEarL']
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
def T(o, Mx=None):
    Mx = Mx or o.matrix_world; return BVHTree.FromPolygons([Mx @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TO, TR, TE = T(O), T(R), T(E, M)
c0 = Vector((404, -22, 225))
# crease ends
bm = bmesh.new(); bm.from_mesh(R.data); bm.verts.ensure_lookup_table()
for p in [Vector((413.3, -31.5, 259.6)), Vector((398.8, 0.9, 258.4)), Vector((398.8, -0.9, 258.4))]:
    de = TE.find_nearest(p, 10)
    fs = [f for f in bm.faces if (f.calc_center_median() - p).length < 1.0]
    dh = []
    for f in fs:
        for e in f.edges:
            if len(e.link_faces) == 2: dh.append(math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)))
    print('CREASE END', tuple(p), 'dist to seated ear %.3f' % de[3], '| recut faces within 1 mm %d, dihedral p50 %.1f p95 %.1f max %.1f' % ((len(fs),) + (tuple(np.percentile(dh, [50, 95])) + (max(dh),) if dh else (0, 0, 0))))
bm.free()
# bulge: patch verts surviving in recut, outside ear contact (>0.05 from ear), deviation from original head skin
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb')); NP = [Vector(p.tolist()) for p in P['NP']]
kd = KDTree(len(R.data.vertices))
for v in R.data.vertices: kd.insert(R.matrix_world @ v.co, v.index)
kd.balance()
S = np.load(SD + 's0.npz'); sock = S['sock']
rows = []
for p in NP:
    if kd.find(p)[2] > 1e-5: continue           # cut away
    de = TE.find_nearest(p, 50)[3]
    co, n, i, d = TO.find_nearest(p, 5)
    if co is None: continue
    rows.append((de, (p - co).dot(n), sock[i], tuple(round(x, 2) for x in p)))
A = np.array([(r[0], r[1], r[2]) for r in rows])
vis = A[:, 0] > 0.05
ext = vis & (A[:, 2] == 0)
print('PATCH verts surviving %d / %d; visible (>0.05 from seated ear) %d' % (len(rows), len(NP), vis.sum()))
for lo, hi in [(0.05, 1), (1, 3), (3, 99)]:
    k = ext & (A[:, 0] >= lo) & (A[:, 0] < hi)
    if k.sum(): print('   %4.2f-%-4.0f mm from ear: n %4d dev vs old skin (+out) p50 %.3f p95 %.3f max %.3f' % (lo, hi, k.sum(), *np.percentile(A[k, 1], [50, 95]), A[k, 1].max()))
big = [r for r, v in zip(rows, ext) if v and r[1] > 0.3]
print('   visible verts >0.3 mm above old skin: %d' % len(big), sorted(big, key=lambda r: -r[1])[:6])
ov = [r for r, v in zip(rows, vis) if v and r[2]]
print('   visible verts over old SOCKET area (old mouth now skinned): %d, dist-to-ear max %.2f' % (len(ov), max([r[0] for r in ov] or [0])))
# robust exposure: ear face area clearly outside head (>0.05 from head surface and outside by nearest-normal) ; contact band <=0.05
def expo(TH):
    out = {}
    for p in E.data.polygons:
        c = M @ p.center
        if (c - c0).length > 60: continue
        reg = 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < -25 else 'back'))
        co, n, i, d = TH.find_nearest(c, 50)
        st = 'contact' if d <= 0.05 else ('out' if (c - co).dot(n) > 0 else 'in')
        out.setdefault(reg, {'out': 0, 'contact': 0, 'in': 0})[st] += p.area
    return out
eo, er = expo(TO), expo(TR)
print('EXPOSURE (mm2 ear surface: exposed / contact<=0.05 / buried)')
for k in eo: print('   %-6s original %7.1f / %7.1f / %7.1f   recut %7.1f / %7.1f / %7.1f' % (k, eo[k]['out'], eo[k]['contact'], eo[k]['in'], er[k]['out'], er[k]['contact'], er[k]['in']))
# visible rim gap: recut head verts on skin (not cutter) within 1.5 mm of ear, distance to ear, by region
K = bpy.data.objects['_TMP_CUT_EarL']; TK = T(K)
rg = {}
for v in R.data.vertices:
    p = R.matrix_world @ v.co
    if (p - c0).length > 60: continue
    dk = TK.find_nearest(p, 0.002)
    if dk[0] is not None: continue
    de = TE.find_nearest(p, 1.5)
    if de[0] is None: continue
    reg = 'top' if p.z > 252 else ('lower' if p.z < 215 else ('front' if p.y < -25 else 'back'))
    rg.setdefault(reg, []).append(de[3])
print('RIM (head skin verts <1.5 mm of ear, off pocket walls) gap to ear:', {k: 'n%d min %.3f p50 %.3f' % (len(v), min(v), np.median(v)) for k, v in rg.items()})
