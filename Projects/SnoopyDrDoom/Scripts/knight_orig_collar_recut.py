# Collar recut from _Restored (= Original ∪ Clean_Collar, built by knight_orig_collar_restore.py), one boolean pass.
# User: collar top = neck cut, outer seam = bottom edge of silver wall (picks z ~90.4-90.6 at V notch), first straight wall
# (r_wall + pad) left a wedge of the outward-leaning silver wall on the body (visible seam at z ~93.8).
# Cutter: per angle theta (2 deg) and height, R = max(r_cut(theta), r1 + 0.1) where r1 = silver wall surface found by a
# horizontal ray from r 8.3 inside the collar, only when air gap behind it (next hit r2 > r1 + 0.25), capped at r2 - 0.1.
# Bottom = plane parallel to neck cap, depth from knight_collar_cut.json (4.623, through user bottom picks). Top z 98.4.
# Piece = R ∩ C -> collar + head neck stub; body = (R - C) ∪ stub. Globals: APPLY, NV0, NC0.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Clean_Collar']; R0 = bpy.data.objects['_Restored']
assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0, (len(O.data.vertices), len(K.data.vertices))
SD = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
cx, cy = J['centre']; th0 = np.array(J['theta_deg']); rw0 = np.array(J['r_wall']) + J['pad']; D = J['depth_below_neck_cap']; ZT = J['zt']
def zb(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2] - D / ln[2]
def rcut(a): return float(np.interp(a, th0, rw0, period=360))
Mw = O.matrix_world; Mi = Mw.inverted()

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
    nmv = sum(1 for v in bm.verts if not v.is_manifold); isl = [len(c) for c in islands(bm)]; bm.free(); return bad, nmv, isl[:6]
def dup(src, name, data=None):
    o = bpy.data.objects.new(name, (data or src.data).copy()); o.matrix_world = src.matrix_world
    bpy.context.scene.collection.objects.link(o); return o
def boolean_m(o, cut, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def keep_only(o, keep):   # keep list of island indices (sorted by size)
    bm = bmesh.new(); bm.from_mesh(o.data); comps = islands(bm)
    bmesh.ops.delete(bm, geom=[f for i, c in enumerate(comps) if i not in keep for f in c], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()

for n in ('_RC', '_Cut', '_Piece', '_Body', '_Stub', '_Coll'):
    o = bpy.data.objects.get(n)
    if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
# clean restored: main solid only (drop internal voids + scraps)
RC = dup(R0, '_RC'); print('restored islands', stats(RC)[2]); keep_only(RC, [0]); print('restored clean', stats(RC))
# BVH in world coords
bm = bmesh.new(); bm.from_mesh(RC.data); bm.transform(RC.matrix_world); bvh = BVHTree.FromBMesh(bm); bm.free()
NA, NZ = 180, 110
ths = np.linspace(-180, 180, NA, endpoint=False)
ts = np.linspace(0, 1, NZ)
Rg = np.zeros((NA, NZ)); bul = 0
for i, a in enumerate(ths):
    u = Vector((np.cos(np.radians(a)), np.sin(np.radians(a)), 0)); rc = rcut(a)
    x0, y0 = cx + 8.3 * u.x, cy + 8.3 * u.y
    for k, t in enumerate(ts):
        z = zb(x0, y0) + t * (ZT - zb(x0, y0)); o = Vector((x0, y0, z)); Rv = rc
        hit = bvh.ray_cast(o, u, 3.0)
        if hit[0] is not None and hit[1].dot(u) > 0:      # exiting solid: wall outer face
            r1 = 8.3 + hit[3]; h2 = bvh.ray_cast(hit[0] + u * 1e-4, u, 4.0); r2 = r1 + (h2[3] if h2[0] is not None else 9)
            if r1 < 10.4 and r2 - r1 > 0.25:
                Rv = max(rc, min(r1 + 0.1, r2 - 0.1))
        Rg[i, k] = Rv
        if Rv > rc + 1e-6: bul += 1
# smooth bulge in z (median of 5) and theta (mean of 3), never below rcut
from statistics import median
R2 = Rg.copy()
for i in range(NA):
    for k in range(NZ):
        R2[i, k] = median(Rg[i, max(0, k - 2):k + 3])
R3 = (np.roll(R2, 1, 0) + R2 + np.roll(R2, -1, 0)) / 3
R3 = np.maximum(R3, np.array([[rcut(a)] for a in ths]))
print('bulge samples', bul, 'max extra', round(float((R3 - np.array([[rcut(a)] for a in ths])).max()), 3))
json.dump({'theta': ths.tolist(), 't': ts.tolist(), 'R': R3.round(4).tolist()}, open(SD + r"\knight_collar_recut_R.json", 'w'))
# cutter mesh
bm = bmesh.new(); G = []
for i, a in enumerate(ths):
    u = (np.cos(np.radians(a)), np.sin(np.radians(a))); row = []
    for k, t in enumerate(ts):
        x, y = cx + R3[i, k] * u[0], cy + R3[i, k] * u[1]; z = zb(x, y) + t * (ZT - zb(x, y))
        row.append(bm.verts.new(Mi @ Vector((x, y, z))))
    G.append(row)
cb = bm.verts.new(Mi @ Vector((cx, cy, zb(cx, cy)))); ct = bm.verts.new(Mi @ Vector((cx, cy, ZT)))
for i in range(NA):
    j = (i + 1) % NA
    for k in range(NZ - 1):
        bm.faces.new((G[i][k], G[j][k], G[j][k + 1], G[i][k + 1]))
    bm.faces.new((G[j][0], G[i][0], cb)); bm.faces.new((G[i][-1], G[j][-1], ct))
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update()
me = bpy.data.meshes.new('_Cut'); bm.to_mesh(me); bm.free()
C = bpy.data.objects.new('_Cut', me); bpy.context.scene.collection.objects.link(C); C.matrix_world = Mw
print('cutter', stats(C))
# piece
Pc = dup(RC, '_Piece'); boolean_m(Pc, C, 'INTERSECT')
bm = bmesh.new(); bm.from_mesh(Pc.data); comps = islands(bm)
info = [(len(c), sum((Mw @ f.calc_center_median()).z for f in c) / len(c)) for c in comps]; bm.free()
print('piece islands', [(n, round(z, 2)) for n, z in info[:6]])
ic = [i for i, (n, z) in enumerate(info) if z < lc[2] + 0.2][0]; isb = [i for i, (n, z) in enumerate(info) if z >= lc[2] + 0.2][0]
Kc = dup(Pc, '_Coll'); keep_only(Kc, [ic]); St = dup(Pc, '_Stub'); keep_only(St, [isb])
print('dropped piece islands', [info[i] for i in range(len(info)) if i not in (ic, isb)])
Bd = dup(RC, '_Body'); boolean_m(Bd, C, 'DIFFERENCE'); boolean_m(Bd, St, 'UNION')
sb = stats(Bd); print('body', len(Bd.data.vertices), sb)
if len(sb[2]) > 1: keep_only(Bd, [0]); sb = stats(Bd); print('body after scrap drop', sb)
sk = stats(Kc); print('collar', len(Kc.data.vertices), sk, [round(x, 2) for x in Kc.dimensions])
Kc.color = (0.75, 0.75, 0.8, 1); Bd.color = (0.2, 0.5, 0.25, 1)
if APPLY:
    assert sb[:2] == (0, 0) and len(sb[2]) == 1 and sk[:2] == (0, 0) and len(sk[2]) == 1, (sb, sk)
    assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0
    for tgt, src in ((O, Bd), (K, Kc)):
        old = tgt.data; tgt.data = src.data; assert tgt.data == src.data
        bpy.data.objects.remove(src); bpy.data.meshes.remove(old)
    O.data.name = 'Original_DogKnight'; K.data.name = 'Clean_Collar'
    for n in ('_RC', '_Cut', '_Piece', '_Stub', '_Restored', '_KPush'):
        o = bpy.data.objects.get(n)
        if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    bpy.ops.wm.save_mainfile()
    print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices), len(bpy.data.objects['Clean_Collar'].data.vertices))
