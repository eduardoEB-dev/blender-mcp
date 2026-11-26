# Live Blender READ-ONLY: pre-cut checks. Seated ear (copied matrix, translation 220,0,0), original seat footprint, pad levels,
# thin seat tris and raised lip vs cutter surface.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
N0 = np.array([0.9117, 0.3618, -0.1949]); N0 /= np.linalg.norm(N0)
U = np.cross([0, 0, 1], N0); U /= np.linalg.norm(U); VV = np.cross(N0, U)
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
VE = [M @ v.co for v in E.data.vertices]; TE = BVHTree.FromPolygons(VE, [tuple(p.vertices) for p in E.data.polygons])
A = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; B = bpy.data.objects['_TMP_Head_V5_EarLSealed']
# original head seat faces
seat = [p for p in A.data.polygons if (np.array(p.normal) @ N0) < -0.995 and abs(np.array(p.center) @ N0 - 322.369) < 0.02 and p.center.z > 180 and p.center.x < 430]
print('orig seat faces', len(seat), 'area %.1f' % sum(p.area for p in seat))
# ear +N faces by level, raster in (U,V) at 0.25 mm using point-in-tri sampling
def raster(tris, res=0.25):
    cells = set()
    for P in tris:
        uv = np.array([[p @ U, p @ VV] for p in P]); lo = np.floor(uv.min(0) / res).astype(int); hi = np.ceil(uv.max(0) / res).astype(int)
        a, b, c = uv; v0 = c - a; v1 = b - a; d00 = v0 @ v0; d01 = v0 @ v1; d11 = v1 @ v1; den = d00 * d11 - d01 * d01
        if abs(den) < 1e-12: continue
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                v2 = np.array([(i + .5) * res, (j + .5) * res]) - a; x = (d11 * (v2 @ v0) - d01 * (v2 @ v1)) / den; y = (d00 * (v2 @ v1) - d01 * (v2 @ v0)) / den
                if x >= -1e-9 and y >= -1e-9 and x + y <= 1 + 1e-9: cells.add((i, j))
    return cells
def tris_of(obj, polys, Mx):
    out = []
    for p in polys:
        vs = [np.array(Mx @ obj.data.vertices[i].co) for i in p.vertices]
        for k in range(1, len(vs) - 1): out.append((vs[0], vs[k], vs[k + 1]))
    return out
Hs = raster(tris_of(A, seat, A.matrix_world))
eA = [p for p in E.data.polygons if (np.array(M.to_3x3() @ p.normal) @ N0) > 0.995 and abs(np.array(M @ p.center) @ N0 - 322.22) < 0.05]
eB = [p for p in E.data.polygons if (np.array(M.to_3x3() @ p.normal) @ N0) > 0.995 and abs(np.array(M @ p.center) @ N0 - 322.369) < 0.02]
eC = [p for p in E.data.polygons if (np.array(M.to_3x3() @ p.normal) @ N0) < -0.995 and abs(np.array(M @ p.center) @ N0 - 322.22) < 0.05]
RA = raster(tris_of(E, eA, M)); RB = raster(tris_of(E, eB, M)); RC = raster(tris_of(E, eC, M))
c = 0.0625
print('cells(0.0625mm2): seat %d (%.0f mm2) | ear A@322.22 %d (%.0f) B@322.369 %d (%.0f) C(-N)@322.22 %d (%.0f)' % (len(Hs), len(Hs) * c, len(RA), len(RA) * c, len(RB), len(RB) * c, len(RC), len(RC) * c))
print('  seat&A %.0f  seat&B %.0f  seat&C %.0f  A&B %.0f  A&C %.0f  B&C %.0f  seat-(A|B) %.0f  (A|B)-seat %.0f mm2' % tuple(len(x) * c for x in [Hs & RA, Hs & RB, Hs & RC, RA & RB, RA & RC, RB & RC, Hs - (RA | RB), (RA | RB) - Hs]))
# thickness probe through pad: along N from points of B
for nm, R_ in [('B', RB), ('A-only', RA - RB)]:
    pts = list(R_)[::max(1, len(R_) // 6)][:6]
    for (i, j) in pts:
        u, v = (i + .5) * .25, (j + .5) * .25; p0 = Vector((u * U + v * VV + 300 * N0).tolist())
        hits = []; o = p0
        for k in range(8):
            h = TE.ray_cast(o, Vector(N0.tolist()), 60)
            if h[0] is None: break
            hits.append(round(np.array(h[0]) @ N0, 3)); o = h[0] + Vector(N0.tolist()) * 1e-4
        print('  ray along N through', nm, 'cell', (round(u, 1), round(v, 1)), 'ear surface hits at h =', hits)
# thin seat tris on sealed dup + lip vs ear surface
def wv(o, i): return o.matrix_world @ o.data.vertices[i].co
for xy in [(415.7, -16.9), (417.8, -22.0)]:
    best = []
    for p in B.data.polygons:
        if abs(p.center.x - xy[0]) > 1.5 or abs(p.center.y - xy[1]) > 1.5 or abs(p.center.z - 259.62) > 0.01: continue
        vs = [np.array(wv(B, i)) for i in p.vertices]; L = [np.linalg.norm(vs[k] - vs[(k + 1) % len(vs)]) for k in range(len(vs))]
        if min(L) < 0.05 or p.area < 0.005:
            co, nr, fi, d = TE.find_nearest(p.center); ins = (p.center - co).dot(nr) < 0
            best.append((p.index, len(vs), round(p.area, 5), round(min(L), 4), round(d, 3), 'inside ear' if ins else 'outside ear'))
    print('thin seat faces near', xy, len(best)); [print('   ', b) for b in best[:10]]
lip = [wv(A, v.index) for v in A.data.vertices if v.co.z > 259.625 and 405 < v.co.x < 425 and -40 < v.co.y < -26]
dl = []; ins = 0
for p in lip:
    co, nr, fi, d = TE.find_nearest(p, 5)
    if co is None: continue
    dl.append(d); ins += (p - co).dot(nr) < -1e-5
print('raised lip/brim verts x405-425 y-40..-26: %d; dist to seated ear min %.3f p5 %.3f; inside ear %d' % (len(lip), min(dl), np.percentile(dl, 5), ins))
