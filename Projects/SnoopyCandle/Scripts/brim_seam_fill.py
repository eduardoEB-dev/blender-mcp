# Brim/hat seam fill: extend clean lower hat band wall (z 280 -> just under band crease) straight down to brim top,
# trim ragged lip outside that wall, keep brim slide-in (insertion sweep + clearance).
# Builds helper solids _BS_Fill (union) and _BS_Trim (difference); APPLY=True applies to _SC_Rest.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
assert Path(bpy.data.filepath).name == 'SnoopyCandle_V4.blend'
APPLY = globals().get('APPLY', False)
CLR = 0.10          # clearance above brim insertion sweep
W = 4.0             # fill thickness inward of wall
T0, T1, DT = -117.0, 17.0, 0.5
C = Vector((234.3045, 2.6945, 0))
D = Vector((-0.36615505814552307, 0.9305539131164551, 0))

def wb(n):
    o = bpy.data.objects[n]; m = o.matrix_world
    return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
H, B = wb('_SC_Rest'), wb('_SC_Piece')

def top(p):
    h = B.ray_cast(Vector((p.x, p.y, 320)), Vector((0, 0, -1)))
    return h[0].z if h[0] else None
def sweep(p):
    zs = [top(p + D * s) for s in np.arange(0, 40.01, 0.25)]
    zs = [z for z in zs if z is not None]
    return max(zs) if zs else None
def gsmooth(a, sig):
    k = np.arange(-3 * sig, 3 * sig + 1); k = np.exp(-k**2 / (2 * sig**2)); k /= k.sum()
    pad = len(k) // 2; ap = np.pad(a, pad, mode='edge'); return np.convolve(ap, k, 'valid')

TH = np.arange(T0, T1 + 1e-6, DT)
dirs = [Vector((math.cos(math.radians(t)), math.sin(math.radians(t)), 0)) for t in TH]
def wall_r(d, z):
    h = H.ray_cast(C + d * 130 + Vector((0, 0, z)), -d)
    return (h[0] - C).to_2d().length if h[0] else np.nan
# 0. band crease per angle (first inward drop >0.4 mm going up from z 282); fill top ZT = crease - 0.5
CZ = np.arange(282.0, 290.01, 0.25); ZT = np.zeros(len(TH))
for i, d in enumerate(dirs):
    r = np.array([wall_r(d, z) for z in CZ]); dr = r[:-1] - r[1:]
    k = np.where(dr > 0.4)[0]; ZT[i] = (CZ[k[0]] if len(k) else 286.0) - 0.5
ZT = np.clip(gsmooth(np.minimum(ZT, gsmooth(ZT, 4)), 3), 283.0, 287.0)
print('ZT range', ZT.min().round(2), ZT.max().round(2))
# 1. wall line fit r = a + b z per angle
A = []; Bc = []
for d in dirs:
    zs, rs = [], []
    for z in np.arange(280.0, ZT[i] - 0.49, 0.25):
        r = wall_r(d, z)
        if not np.isnan(r): zs.append(z); rs.append(r)
    zs, rs = np.array(zs), np.array(rs)
    b, a = np.polyfit(zs, rs, 1)
    keep = abs(rs - (a + b * zs)) < 0.3
    b, a = np.polyfit(zs[keep], rs[keep], 1)
    A.append(a); Bc.append(b)
A = gsmooth(np.array(A), 6); Bc = gsmooth(np.array(Bc), 6)
line0 = lambda i, z: A[i] + Bc[i] * z
# real wall up to crease, smoothed over angle; outer surface blends line -> real wall over ZT-2..ZT (no ledge at top)
WZ = np.arange(280.0, 288.01, 0.25); WR = np.zeros((len(TH), len(WZ)))
for i, d in enumerate(dirs):
    for k, z in enumerate(WZ):
        r = wall_r(d, z); WR[i, k] = line0(i, z) if np.isnan(r) else r
for k in range(len(WZ)): WR[:, k] = gsmooth(WR[:, k], 2)
# full real wall z 270-283.5 for end taper (fill fades into original wall over last TAPER deg each end)
TAPER = 5.0
GZ = np.arange(270.0, 288.01, 0.25); GR = np.zeros((len(TH), len(GZ)))
for i, d in enumerate(dirs):
    for k, z in enumerate(GZ):
        h = H.ray_cast(C + d * 130 + Vector((0, 0, z)), -d)
        GR[i, k] = (h[0] - C).to_2d().length if h[0] else np.nan
tau = np.clip(np.minimum(TH - T0, T1 - TH) / TAPER, 0, 1); tau = tau * tau * (3 - 2 * tau)
def line1(i, z):
    z0 = ZT[i] - 2.0
    if z <= z0: return line0(i, z)
    w = np.interp(z, WZ, WR[i]); t = min(1.0, (z - z0) / 2.0); t = t * t * (3 - 2 * t)
    return line0(i, z) + (w - line0(i, z)) * t
def line(i, z):
    l = line1(i, z)
    if tau[i] >= 1: return l
    g = GR[i]; ok = ~np.isnan(g)
    w = np.interp(z, GZ[ok], g[ok]) if ok.any() else l
    return w + (l - w) * tau[i]
# 2. outer bottom z (sweep + clr), iterate since r depends on z
zb = np.full(len(TH), 278.0)
for it in range(3):
    for i, d in enumerate(dirs):
        s = sweep(C + d * line(i, zb[i]))
        zb[i] = (s + CLR) if s is not None else np.nan
    bad = np.isnan(zb); print("nan zb at", TH[bad]); assert bad.sum() < 16, np.where(bad)
    zb[bad] = np.interp(TH[bad], TH[~bad], zb[~bad])   # end angles: brim curls away, use neighbour
zraw = zb.copy(); zb = np.maximum(gsmooth(zraw, 3), zraw)
# 3. underside columns
NU = 8
under = np.zeros((len(TH), NU + 1))
for i, d in enumerate(dirs):
    ro = line(i, zb[i])
    for j in range(NU + 1):
        r = ro - W + W * j / NU
        s = sweep(C + d * r)
        under[i, j] = max(s + CLR, zb[i]) if s is not None else zb[i]
    under[i, NU] = zb[i]
for j in range(NU):
    under[:, j] = np.maximum(gsmooth(under[:, j], 3), under[:, j])

def loft(name, profiles):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in prof] for prof in profiles]
    n = len(profiles[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.get(name)
    if o: old = o.data; o.data = me; assert o.data == me; bpy.data.meshes.remove(old)
    else: o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.hide_render = True; o.hide_set(True); o.display_type = 'WIRE'
    return o

P = lambda d, r, z: C + d * r + Vector((0, 0, z))
NZ = 20
fill, trim = [], []
for i, d in enumerate(dirs):
    ro = line(i, zb[i])
    prof = [P(d, ro - W + W * j / NU, under[i, j]) for j in range(NU + 1)]
    zz = np.linspace(zb[i], ZT[i], NZ + 1)[1:]
    prof += [P(d, line(i, z), z) for z in zz]
    prof += [P(d, np.interp(ZT[i] + 0.4, WZ, WR[i]) - 0.08, ZT[i] + 0.4), P(d, line(i, ZT[i]) - W, ZT[i] + 0.4)]
    fill.append(prof)
    zz = np.linspace(zb[i] - 0.3, ZT[i], NZ + 1)   # trim sits 0.02 inside fill, top = fill outer = real wall: no coincident faces
    tp = [P(d, line(i, z) - 0.02, z) for z in zz][::-1]
    tp += [P(d, line(i, zb[i] - 0.3) + 15, zb[i] - 0.3), P(d, line(i, ZT[i]) + 15, ZT[i])]
    trim.append(tp)
F = loft('_BS_Fill', fill); K = loft('_BS_Trim', trim)
for o in (F, K):
    bm = bmesh.new(); bm.from_mesh(o.data)
    print(o.name, 'bad', sum(not e.is_manifold for e in bm.edges), 'vol', round(bm.calc_volume(), 1)); bm.free()
print('zb range', zb.min().round(2), zb.max().round(2), 'line r@zb', min(line(i, zb[i]) for i in range(len(TH))), max(line(i, zb[i]) for i in range(len(TH))))

if APPLY:
    hat = bpy.data.objects['_SC_Rest']
    dog = bpy.data.objects['PlushDog']
    # fill minus head
    m = F.modifiers.new('nohead', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = dog; m.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); fm = bpy.data.meshes.new_from_object(F.evaluated_get(dg))
    F.modifiers.clear(); old = F.data; F.data = fm; assert F.data == fm; bpy.data.meshes.remove(old)
    for op, ob in (('DIFFERENCE', K), ('UNION', F)):
        m = hat.modifiers.new('bs_' + op, 'BOOLEAN'); m.operation = op; m.object = ob; m.solver = 'EXACT'
        bpy.context.view_layer.objects.active = hat
        with bpy.context.temp_override(object=hat, active_object=hat):
            bpy.ops.object.modifier_apply(modifier=m.name)
    bm = bmesh.new(); bm.from_mesh(hat.data)
    print('hat bad', sum(not e.is_manifold for e in bm.edges), 'verts', len(bm.verts)); bm.free()
    hat['brim_seam_fill'] = f'wall z280-crease extended to brim sweep +{CLR}'
