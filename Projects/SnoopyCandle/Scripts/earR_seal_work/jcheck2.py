import bpy, bmesh, math, numpy as np
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
C0 = Vector((518.3, 19.8, 257.6)); CB = Vector((520.17, 22.85, 250.26))
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
def hb(nm, zero=False):
    g = bpy.data.objects[nm]; Mg = g.matrix_world.copy()
    if zero: Mg.translation = Vector((0, 0, 0))
    return BVHTree.FromPolygons([Mg @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons])
BG = hb('_TMP_Hat_GreenCurve', True); BB = hb('V5_Brim'); BR = hb('V5_HatRest')
def sdE(p): co, n, i, d = BE.find_nearest(p, 40.0); return (p - co).dot(n)
def fate(f):
    c = f.calc_center_median()
    if sdE(c) < 0.15: return 'removed'
    o = c + f.normal * 0.01
    if BE.ray_cast(o, f.normal, 25.0)[0] is not None: return 'covered-ear'
    if BG.ray_cast(o, f.normal, 25.0)[0] is not None or BB.ray_cast(o, f.normal, 25.0)[0] is not None: return 'under-hat'
    return 'visible'
def minang(f):
    vs = [v.co for v in f.verts]; return min(math.degrees((vs[(k + 1) % 3] - vs[k]).angle(vs[k - 1] - vs[k], 0)) for k in range(3))
for name in ('_TMP_Head_V5_EarRSealed_preJunction', None):
    me = bpy.data.meshes[name] if name else bpy.data.objects['_TMP_Head_V5_EarRSealed'].data
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bm.faces.ensure_lookup_table()
    reg = [f for f in bm.faces if (f.calc_center_median() - C0).length < 4.0 or (f.calc_center_median() - CB).length < 6.5]
    vis = [f for f in reg if fate(f) == 'visible']
    from mathutils.kdtree import KDTree
    if 'KS' not in globals():
        Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; KS = KDTree(len(Sx.vertices))
        for v in Sx.vertices: KS.insert(v.co, v.index)
        KS.balance(); globals()['KS'] = KS
    isnew = lambda f: any(KS.find(v.co)[2] > 1e-7 for v in f.verts) and all(v.co.z < 259.62 - 1e-4 for v in f.verts)
    vis = [f for f in vis if isnew(f)]
    dh = [max([math.degrees(f.normal.angle(g.normal, 0)) for e in f.edges for g in e.link_faces if g is not f and isnew(g)] or [0]) for f in vis]
    dh = np.array(dh) if dh else np.zeros(1)
    print('%-38s junction faces %d, visible %d: dihedral p50 %.1f p95 %.1f max %.1f, >3.9: %d | min angle %.2f, area<1e-6 %d | largest visible face %.1f mm2' % (
        name or 'NOW _TMP_Head_V5_EarRSealed', len(reg), len(vis), np.median(dh), np.percentile(dh, 95), dh.max(), (dh > 3.9).sum(), min(minang(f) for f in reg), sum(1 for f in reg if f.calc_area() < 1e-6), max([f.calc_area() for f in vis] or [0])))
    worst = sorted([(round(a, 1), tuple(round(x, 2) for x in f.calc_center_median())) for a, f in zip(dh, vis)], reverse=True)[:5]
    print('    worst visible: %s' % worst)
    # crossings in junction box
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.faces.ensure_lookup_table()
    rf = [f for f in bm.faces if (f.calc_center_median() - C0).length < 8 or (f.calc_center_median() - CB).length < 9]
    B = BVHTree.FromPolygons([v.co for v in bm.verts], [tuple(v.index for v in f.verts) for f in rf]); nx = 0
    for a, b in B.overlap(B):
        if a >= b: continue
        fa, fb = rf[a], rf[b]
        if set(fa.verts) & set(fb.verts): continue
        hit = False
        for A, Bt in ((fa, fb), (fb, fa)):
            tv = [v.co for v in Bt.verts]; va = [v.co for v in A.verts]
            for k in range(3):
                s0, s1 = va[k], va[(k + 1) % 3]; dd = s1 - s0; L = dd.length
                if L < 1e-9: continue
                q = intersect_ray_tri(tv[0], tv[1], tv[2], dd / L, s0, True)
                if q is not None and 1e-6 < (q - s0).length < L - 1e-6 and min((q - t).length for t in tv) > 1e-5: hit = True; break
            if hit: break
        nx += hit
    hat = sum(1 for v in bm.verts if (v.co - C0).length < 8 and abs(v.co.z - 259.62) > 1e-4 and any((lambda r: r[0] is not None and (v.co - r[0]).dot(r[1]) < -1e-4)(B_.find_nearest(v.co, 1.0)) for B_ in (BG, BR, BB)))
    print('    crossings in junction box %d | verts inside hat/brim %d' % (nx, hat))
    bm.free()
