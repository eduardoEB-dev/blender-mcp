# Lower Clean_Collar bottom (user: cut at bottom of silver wall, picks PICKS ~z 90.3 at V notch, not mid wall).
# Slab cutter = same wall prism as knight_orig_collar.py, from new bottom plane (parallel to neck cap plane, through min pick z - 0.05)
# up to old bottom + 0.5 (into the empty socket, so no coincident faces with the cutter). Slab = Original ∩ cutter,
# Original -= cutter, Clean_Collar ∪= slab. Globals: APPLY, NV0, NC0, PICKS.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Clean_Collar']
assert O.mode == 'OBJECT' and K.mode == 'OBJECT'
assert len(O.data.vertices) == NV0, len(O.data.vertices); assert len(K.data.vertices) == NC0, len(K.data.vertices)
SD = r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
Mw = O.matrix_world; Mi = Mw.inverted(); cx, cy = J['centre']
def zcap(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2]
D0 = J['depth_below_neck_cap']
P = np.array(PICKS); Dn = max(zcap(p[0], p[1]) - p[2] for p in P) + 0.05 * 1.0   # plane 0.05 under lowest pick
print('old depth', D0, 'new depth', round(Dn, 3))
def zb(x, y, D): return zcap(x, y) - D / ln[2]

bm = bmesh.new(); B, T = [], []
for th, r in zip(J['theta_deg'], J['r_wall']):
    t = np.radians(th); x, y = cx + (r + J['pad']) * np.cos(t), cy + (r + J['pad']) * np.sin(t)
    B.append(bm.verts.new(Mi @ Vector((x, y, zb(x, y, Dn))))); T.append(bm.verts.new(Mi @ Vector((x, y, zb(x, y, D0) + 0.5))))
cb = bm.verts.new(Mi @ Vector((cx, cy, zb(cx, cy, Dn)))); ct = bm.verts.new(Mi @ Vector((cx, cy, zb(cx, cy, D0) + 0.5)))
n = len(B)
for i in range(n):
    j = (i + 1) % n; bm.faces.new((B[i], B[j], T[j], T[i])); bm.faces.new((T[i], T[j], ct)); bm.faces.new((B[j], B[i], cb))
bmesh.ops.triangulate(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_SlabCut'); bm.to_mesh(me); bm.free()
C = bpy.data.objects.new('_SlabCut', me); bpy.context.scene.collection.objects.link(C); C.matrix_world = Mw

def dup(src, name):
    o = bpy.data.objects.new(name, src.data.copy()); o.matrix_world = src.matrix_world
    bpy.context.scene.collection.objects.link(o); return o
def boolean_m(o, cut, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    nmv = sum(1 for v in bm.verts if not v.is_manifold)
    seen = set(); isl = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); k = 0
        while st:
            x = st.pop(); k += 1
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        isl.append(k)
    bm.free(); return bad, nmv, sorted(isl, reverse=True)[:5]

S = dup(O, '_Slab'); boolean_m(S, C, 'INTERSECT'); print('slab', len(S.data.vertices), stats(S))
# keep only biggest slab island (tiny slivers where cutter wall nicks the groove)
bm = bmesh.new(); bm.from_mesh(S.data); seen = set(); comps = []
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); comp = []
    while st:
        x = st.pop(); comp.append(x)
        for e in x.edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); st.append(g)
    comps.append(comp)
comps.sort(key=len, reverse=True)
for cp in comps[1:]:
    cc = sum((Mw @ f.calc_center_median() for f in cp), Vector()) / len(cp)
    print('drop slab bit', len(cp), 'faces at', tuple(round(v, 2) for v in cc), 'area mm2', round(sum(f.calc_area() for f in cp) * Mw.to_scale()[0] ** 2, 4))
bmesh.ops.delete(bm, geom=[f for cp in comps[1:] for f in cp], context='FACES')
bm.to_mesh(S.data); bm.free(); S.data.update(); print('slab kept', stats(S))
Bd = dup(O, '_BodyTest'); boolean_m(Bd, C, 'DIFFERENCE'); print('body', len(Bd.data.vertices), stats(Bd))
Kn = dup(K, '_CollarTest')
# push old flat bottom down 0.5 mm so it overlaps the slab (touching faces left an internal sheet)
Mk = Kn.matrix_world; Mki = Mk.inverted(); dv = Mki.to_3x3() @ Vector(tuple(-ln * 0.5)); nmv = 0
for v in Kn.data.vertices:
    w = Mk @ v.co
    if abs(w.z - zb(w.x, w.y, D0)) < 2e-3: v.co += dv; nmv += 1
Kn.data.update(); print('collar bottom verts pushed', nmv)
boolean_m(Kn, S, 'UNION')
bm = bmesh.new(); bm.from_mesh(Kn.data); seen = set(); comps = []
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); comp = []
    while st:
        x = st.pop(); comp.append(x)
        for e in x.edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); st.append(g)
    comps.append(comp)
comps.sort(key=len, reverse=True); print('collar scraps dropped', [len(c) for c in comps[1:]])
bmesh.ops.delete(bm, geom=[f for cp in comps[1:] for f in cp], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(Kn.data); bm.free(); Kn.data.update()
print('collar', len(Kn.data.vertices), stats(Kn), [round(x, 2) for x in Kn.dimensions])
if APPLY:
    sb, sk = stats(Bd), stats(Kn)
    assert sb[:2] == (0, 0) and sk[:2] == (0, 0) and len(sk[2]) == 1, (sb, sk)
    assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0
    for tgt, src in ((O, Bd), (K, Kn)):
        old = tgt.data; tgt.data = src.data; assert tgt.data == src.data
        bpy.data.objects.remove(src); bpy.data.meshes.remove(old)
    K.data.name = 'Clean_Collar'
    for o in (S, C):
        m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    bpy.ops.wm.save_mainfile()
    J['depth_below_neck_cap'] = round(Dn, 4); J['depth_note'] = 'was 3.0, lowered to user picks at wall bottom (V notch)'
    json.dump(J, open(SD + r"\knight_collar_cut.json", 'w'), indent=0)
    print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices), len(bpy.data.objects['Clean_Collar'].data.vertices))
