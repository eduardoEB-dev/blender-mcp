# Move the leftover silver wall wedge (straight cutter wall r_cut left the outward-leaning wall bottom on body, visible seam
# z ~93.8) from Original_DogKnight onto Clean_Collar. Bulge profile R(theta, t) from knight_collar_recut_R.json (ray cast of real
# wall on restored copy, +0.1, capped 0.1 short of green flaps). Only angles with bulge > 0.05.
# Cutter A: inner r_cut - 0.3 (socket void), outer R + 0.1, bottom = collar bottom plane + 0.02, top ZT (all void/air there).
# Wedge = Original ∩ A (scraps dropped); Original -= A; collar cut-wall verts at those angles pushed 0.05 out (overlap), ∪ wedge.
# Globals: APPLY, NV0, NC0.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Clean_Collar']
assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0, (len(O.data.vertices), len(K.data.vertices))
SD = r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json")); RJ = json.load(open(SD + r"\knight_collar_recut_R.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
cx, cy = J['centre']; th0 = np.array(J['theta_deg']); rw0 = np.array(J['r_wall']) + J['pad']; D = J['depth_below_neck_cap']; ZT = J['zt']
def zb(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2] - D / ln[2]
def rcut(a): return float(np.interp(a, th0, rw0, period=360))
ths = np.array(RJ['theta']); ts = np.array(RJ['t']); R = np.array(RJ['R'])
rc = np.array([rcut(a) for a in ths]); ext = (R - rc[:, None]).max(1)
on = ext > 0.05
NA = len(ths); off = int(np.where(~on)[0][0])     # start index at a non-bulge angle so the run doesn't wrap
idx = np.array([(off + j) for j in range(NA) if on[(off + j) % NA]])
runs = np.split(idx, np.where(np.diff(idx) != 1)[0] + 1)
print('bulge runs (deg)', [(ths[r[0] % NA], ths[r[-1] % NA], len(r)) for r in runs], 'max', ext.max().round(3))
assert len(runs) == 1
ii = list(range(idx[0] - 1, idx[-1] + 2))          # one guard angle each side (outer = r_cut - 0.1 there -> closes in void)
Mw = O.matrix_world; Mi = Mw.inverted()
def P(a, r, t):
    x, y = cx + r * np.cos(np.radians(a)), cy + r * np.sin(np.radians(a)); z0 = zb(x, y) + 0.02
    return Mi @ Vector((x, y, z0 + t * (ZT - z0)))
bm = bmesh.new(); OUTR, INR = [], []
for i in ii:
    a = ths[i % len(ths)]; inner = rc[i % len(ths)] - 0.3
    outer = R[i % len(ths)] + 0.05 if on[i % len(ths)] else np.full(len(ts), rc[i % len(ths)] - 0.1)
    OUTR.append([bm.verts.new(P(a, outer[k], t)) for k, t in enumerate(ts)])
    INR.append([bm.verts.new(P(a, inner, t)) for k, t in enumerate(ts)])
n, m = len(ii), len(ts)
for i in range(n - 1):
    for k in range(m - 1):
        bm.faces.new((OUTR[i][k], OUTR[i + 1][k], OUTR[i + 1][k + 1], OUTR[i][k + 1]))
        bm.faces.new((INR[i][k], INR[i][k + 1], INR[i + 1][k + 1], INR[i + 1][k]))
    bm.faces.new((OUTR[i][0], INR[i][0], INR[i + 1][0], OUTR[i + 1][0]))
    bm.faces.new((OUTR[i][-1], OUTR[i + 1][-1], INR[i + 1][-1], INR[i][-1]))
for k in range(m - 1):
    bm.faces.new((OUTR[0][k], OUTR[0][k + 1], INR[0][k + 1], INR[0][k]))
    bm.faces.new((OUTR[-1][k], INR[-1][k], INR[-1][k + 1], OUTR[-1][k + 1]))
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_SkinCut'); bm.to_mesh(me); bm.free()
A = bpy.data.objects.new('_SkinCut', me); bpy.context.scene.collection.objects.link(A); A.matrix_world = Mw

def islands(bm):
    seen = set(); comps = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        comps.append(comp)
    comps.sort(key=len, reverse=True); return comps
def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    nmv = sum(1 for v in bm.verts if not v.is_manifold); isl = [len(c) for c in islands(bm)]; bm.free(); return bad, nmv, isl[:8]
def dup(src, name):
    o = bpy.data.objects.new(name, src.data.copy()); o.matrix_world = src.matrix_world
    bpy.context.scene.collection.objects.link(o); return o
def boolean_m(o, cut, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def keep_big(o, minf):
    bm = bmesh.new(); bm.from_mesh(o.data); comps = islands(bm); M = o.matrix_world; drop = []
    for c in comps:
        if len(c) < minf:
            drop.append((len(c), tuple(round(v, 2) for v in sum((M @ f.calc_center_median() for f in c), Vector()) / len(c))))
    bmesh.ops.delete(bm, geom=[f for c in comps if len(c) < minf for f in c], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return drop
print('cutter', stats(A))
W = dup(O, '_Wedge'); boolean_m(W, A, 'INTERSECT'); print('wedge raw', len(W.data.vertices), stats(W))
d = keep_big(W, 30); print('wedge scraps dropped', len(d), d[:6]); print('wedge', stats(W), [round(x, 2) for x in W.dimensions])
Bd = dup(O, '_Body'); boolean_m(Bd, A, 'DIFFERENCE'); print('body', len(Bd.data.vertices), stats(Bd))
Kn = dup(K, '_Coll'); Mk = Kn.matrix_world; Mki = Mk.inverted(); npush = 0
for v in Kn.data.vertices:
    w = Mk @ v.co; a = float(np.degrees(np.arctan2(w.y - cy, w.x - cx))); r = float(np.hypot(w.x - cx, w.y - cy))
    j = int(np.argmin(np.abs(((ths - a + 180) % 360) - 180)))
    if on[j] and abs(r - rcut(a)) < 3e-3 and w.z < 95.0:
        v.co = Mki @ (w + Vector(((w.x - cx) / r, (w.y - cy) / r, 0)) * 0.05); npush += 1
    elif on[j] and rcut(a) - 0.08 <= r < rcut(a) and 91.3 < w.z < 93.5:   # strip moved inward by lowering step: close 0.03 gap
        v.co = Mki @ (w + Vector(((w.x - cx) / r, (w.y - cy) / r, 0)) * (rcut(a) + 0.03 - r)); npush += 1
Kn.data.update(); print('collar wall verts pushed', npush)
boolean_m(Kn, W, 'UNION')
d = keep_big(Kn, 30); print('collar scraps', d); sk = stats(Kn); print('collar', len(Kn.data.vertices), sk, [round(x, 2) for x in Kn.dimensions])
sb = stats(Bd)
if len(sb[2]) > 1:
    d = keep_big(Bd, 30); print('body scraps', d); sb = stats(Bd)
Kn.color = (0.75, 0.75, 0.8, 1); Bd.color = (0.2, 0.5, 0.25, 1)
if APPLY:
    assert sb[:2] == (0, 0) and len(sb[2]) == 1 and sk[:2] == (0, 0) and len(sk[2]) == 1, (sb, sk)
    assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0
    for tgt, src in ((O, Bd), (K, Kn)):
        old = tgt.data; tgt.data = src.data; assert tgt.data == src.data
        bpy.data.objects.remove(src); bpy.data.meshes.remove(old)
    O.data.name = 'Original_DogKnight'; K.data.name = 'Clean_Collar'
    for nm in ('_Wedge', '_SkinCut'):
        o = bpy.data.objects.get(nm)
        if o: mm = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(mm)
    bpy.ops.wm.save_mainfile()
    print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices), len(bpy.data.objects['Clean_Collar'].data.vertices))
