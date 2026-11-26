# Chain off Original_DogKnight in one piece. Params knight_orig_chain.json: frame (c, n, e1, e2), chest fit h(u,w) = basis . co
# (cubic, fit to chest round chain + user crease picks knight_chain_picks.json), footprint polygon poly (raised > 0.35 over fit, +0.4).
# Cutter = footprint prism from h -4 to top, minus chest slab (below fit + back_off). Piece = Original ∩ cutter (Clean_Chain),
# Original -= cutter, so chain back + body patch share the fitted chest surface (sealed). Loose bits dropped.
# Globals: APPLY (False = temp _O/_PC), NV0.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
J = json.load(open(r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_orig_chain.json"))
O = bpy.data.objects['Original_DogKnight']; assert len(O.data.vertices) == NV0, len(O.data.vertices)
c, n, e1, e2 = (Vector(J[k]) for k in ('c', 'n', 'e1', 'e2')); co = J['co']
def W(u, w, h): return c + e1 * u + e2 * w + n * h
def fit(u, w): return float(np.dot([1, u, w, u*u, u*w, w*w, u**3, u*u*w], co))

def prism(name, poly, h0, h1):
    bm = bmesh.new()
    vs = [bm.verts.new(W(u, w, h0)) for u, w in poly]; f = bm.faces.new(vs)
    bmesh.ops.reverse_faces(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); top = [v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]
    for v in top: v.co += n * (h1 - h0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, 'RefOriginal')

def slab(name):
    u0, u1, w0, w1 = J['box']; st = 0.2; us = np.arange(u0, u1 + 1e-6, st); ws = np.arange(w0, w1 + 1e-6, st)
    bm = bmesh.new(); nu, nw = len(us), len(ws)
    T = [[bm.verts.new(W(u, w, fit(u, w) + J['back_off'])) for u in us] for w in ws]
    B = [[bm.verts.new(W(u, w, -12)) for u in us] for w in ws]
    for j in range(nw - 1):
        for i in range(nu - 1):
            bm.faces.new((T[j][i], T[j][i+1], T[j+1][i+1], T[j+1][i])); bm.faces.new((B[j][i], B[j+1][i], B[j+1][i+1], B[j][i+1]))
    def ring(L): return L
    edges = [(T[0][i], T[0][i+1], B[0][i+1], B[0][i]) for i in range(nu-1)] + [(T[-1][i+1], T[-1][i], B[-1][i], B[-1][i+1]) for i in range(nu-1)] \
          + [(T[j+1][0], T[j][0], B[j][0], B[j+1][0]) for j in range(nw-1)] + [(T[j][-1], T[j+1][-1], B[j+1][-1], B[j][-1]) for j in range(nw-1)]
    for q in edges: bm.faces.new(q)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, 'RefOriginal')

def boolean_m(o, cut, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)

def bad(o):
    bm = bmesh.new(); bm.from_mesh(o.data); k = sum(1 for e in bm.edges if len(e.link_faces) != 2); bm.free(); return k

def islands(o):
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
    comps.sort(key=len, reverse=True); return bm, comps

def keep_main(o, keep=1):
    bm, comps = islands(o)
    print(o.name, 'islands', [len(x) for x in comps[:12]])
    drop = [v for cc in comps[keep:] for v in cc]
    bmesh.ops.delete(bm, geom=drop, context='VERTS'); bm.to_mesh(o.data); bm.free()

cut = prism('_cutC', J['poly'], -4.0, J['top']); sl = slab('_slab')
boolean_m(cut, sl, 'DIFFERENCE'); bpy.data.objects.remove(sl, do_unlink=True)
cut.hide_render = True
print('cutter', len(cut.data.vertices), 'bad', bad(cut))
if APPLY: base = O
else:
    for nm in ('_O', '_PC'):
        if bpy.data.objects.get(nm): bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    base = bpy.data.objects.new('_O', O.data.copy()); base.matrix_world = O.matrix_world.copy()
    bpy.context.scene.collection.objects.link(base); link(base, 'RefOriginal')
pn = 'Clean_Chain' if APPLY else '_PC'
if bpy.data.objects.get(pn): bpy.data.objects.remove(bpy.data.objects[pn], do_unlink=True)
p = bpy.data.objects.new(pn, base.data.copy()); p.data.name = pn; p.matrix_world = base.matrix_world.copy()
bpy.context.scene.collection.objects.link(p); link(p, 'RefOriginal', 'gold')
boolean_m(p, cut, 'INTERSECT'); boolean_m(base, cut, 'DIFFERENCE')
keep_main(base); keep_main(p, PIECE_KEEP)
for o in (base, p): print(o.name, len(o.data.vertices), 'bad', bad(o), bbox(o))
bpy.data.objects.remove(cut, do_unlink=True)
if APPLY:
    bpy.ops.wm.save_mainfile(); print('saved', bpy.data.filepath)
