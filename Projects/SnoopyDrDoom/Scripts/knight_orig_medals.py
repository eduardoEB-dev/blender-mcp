# Medals off Original_DogKnight. Cutter = Medal_R_prepeg lens placed on each original medal (R: +200 x, exact;
# L: ICP fit, rigid + scale 0.979), grown GROW along normals, + skirt cylinder r lens+SK_R, t SK_T0..SK_T1 on medal axis (FR: c, a, lens r).
# Body + piece share the cut surface, so the socket is sealed with the exact mirror of the piece back. Piece = Original ∩ cutter, Original -= cutter.
# Globals: GROW (mm), APPLY (False = temp copies _O/_PR/_PL only), MR/ML 4x4 lists.
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; src = bpy.data.objects['Medal_R_prepeg']
assert len(O.data.vertices) == NV0, len(O.data.vertices)

def cutter(name, M):
    bm = bmesh.new(); bm.from_mesh(src.data)
    bm.transform(Matrix(M) @ src.matrix_world)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * GROW
    o = mesh_obj(name, bm, 'RefOriginal'); o.hide_render = True
    # skirt: cylinder on medal axis, catches rim wall below lens back (sinks into chest), top under band
    c, a, r = FR[name]; c = Vector(c); a = Vector(a).normalized()
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=128, radius1=r + SK_R, radius2=r + SK_R, depth=SK_T1 - SK_T0)
    M = a.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = c + a * (SK_T0 + SK_T1) / 2; bm.transform(M)
    sk = mesh_obj(name + 'sk', bm, 'RefOriginal')
    m = o.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.object = sk; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(sk, do_unlink=True); return o

def bad(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    n = sum(1 for e in bm.edges if len(e.link_faces) != 2); bm.free(); return n

def isect(base, cut, name):
    p = bpy.data.objects.new(name, base.data.copy()); p.data.name = name; p.matrix_world = base.matrix_world.copy()
    bpy.context.scene.collection.objects.link(p); link(p, 'RefOriginal')
    m = p.modifiers.new('b', 'BOOLEAN'); m.operation = 'INTERSECT'; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier=m.name)
    # keep only islands (drop specks)
    return p

cR = cutter('_cutR', MR); cL = cutter('_cutL', ML)
if APPLY:
    base = O
else:
    base = bpy.data.objects.get('_O')
    if base: bpy.data.objects.remove(base, do_unlink=True)
    base = bpy.data.objects.new('_O', O.data.copy()); base.matrix_world = O.matrix_world.copy()
    bpy.context.scene.collection.objects.link(base); link(base, 'RefOriginal')
pre = 'Clean_Medal_' if APPLY else '_P'
for nm in (pre+'R', pre+'L'):
    if bpy.data.objects.get(nm): bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
pR = isect(base, cR, pre+'R'); pL = isect(base, cL, pre+'L')
for c in (cR, cL):
    m = base.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = base; bpy.ops.object.modifier_apply(modifier=m.name)
def keep_main(o):
    # drop loose islands (sculpt bits inside medal + rim slivers the cut freed), keep the largest
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); comps = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        comps.append(comp)
    comps.sort(key=len, reverse=True); drop = [v for c in comps[1:] for v in c]
    bmesh.ops.delete(bm, geom=drop, context='VERTS'); bm.to_mesh(o.data); bm.free()
    print(o.name, 'islands dropped', len(comps) - 1, 'verts', len(drop))
# body: Original had only 3-vert specks besides main, all at its origin; every new island is in a medal zone
for o in (base, pR, pL): keep_main(o)
for c, o in ((cR, bpy.data.objects.get('Clean_Arm_L')), (cL, None)):
    if o:
        t = bpy.data.objects.new('_chk', o.data.copy()); t.matrix_world = o.matrix_world.copy(); bpy.context.scene.collection.objects.link(t)
        m = t.modifiers.new('b', 'BOOLEAN'); m.operation = 'INTERSECT'; m.object = c; m.solver = 'MANIFOLD'
        bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
        print('cutter overlap with', o.name, 'verts', len(t.data.vertices)); bpy.data.objects.remove(t, do_unlink=True)
for o in (pR, pL): o.color = COL['gold']
for o in (base, pR, pL):
    print(o.name, len(o.data.vertices), 'bad', bad(o), bbox(o))
for c in (cR, cL): bpy.data.objects.remove(c, do_unlink=True)
if APPLY:
    bpy.ops.wm.save_mainfile(); print('saved', bpy.data.filepath)
