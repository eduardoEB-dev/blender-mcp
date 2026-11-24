# Brim corners (2026-11-15, user: thin corner pieces off, brim = clean crescent). Run after brim_loft.py + load into _SC_Piece/_SC_Rest.
# Straight vertical plane cuts (boolean) -> clean flat ends. Cut-off bits merged into hat.
# Boxes in PlushHat world frame (hat placed +80 Z). Rerun-safe only from freshly loaded loft pieces.
import bpy, bmesh, numpy as np
BOXES = globals().get("BC_BOXES", [
    (205.0, 220.0, -30.6, -15.0, 240.0, 285.0),   # L corner: user's selection (y > -30.6, x < 220)
    (268.0, 300.0, -9.3, 25.0, 240.0, 285.0),     # R corner: flap beside earflap
])
H = bpy.data.objects["PlushHat"]; po = bpy.data.objects["_SC_Piece"]; ro = bpy.data.objects["_SC_Rest"]
if bpy.context.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
def boolean(ob, cut, op):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = cut; m.solver = "MANIFOLD"
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = nm; assert ob.data == nm; bpy.data.meshes.remove(old)
def dup(src, name):
    ob = bpy.data.objects.new(name, src.data.copy()); ob.matrix_world = H.matrix_world; bpy.context.scene.collection.objects.link(ob); return ob
def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = ((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
B = dup(po, "_BC_b"); Hh = dup(ro, "_BC_h")
X = None
for k, bx in enumerate(BOXES):
    b = box(f"_BC_box{k}", *bx)
    if X is None: X = b
    else: boolean(X, b, 'UNION'); bpy.data.objects.remove(b)
Cut = dup(po, "_BC_cut"); boolean(Cut, X, 'INTERSECT')       # brim corner bits
boolean(B, X, 'DIFFERENCE'); boolean(Hh, Cut, 'UNION')
out = []
sc = H.matrix_world.to_scale()[0] ** 3
for src, dst, nm in ((B, po, "brim"), (Hh, ro, "hat")):
    bm = bmesh.new(); bm.from_mesh(src.data)
    seen = set(); comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; c = 0; seen.add(v.index)
        while st:
            x = st.pop(); c += 1
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        comps.append(c)
    out.append(f"{nm}: {len(bm.verts)} v, shells {sorted(comps, reverse=True)[:4]}, bad {sum(not e.is_manifold for e in bm.edges)}, vol {bm.calc_volume()*sc/1000:.2f} cm3")
    bm.free()
    old = dst.data; dst.data = src.data; assert dst.data == src.data; bpy.data.meshes.remove(old)
cv = 0
bm = bmesh.new(); bm.from_mesh(Cut.data); cv = bm.calc_volume() * sc / 1000; bm.free()
out.append(f"corner bits moved to hat: {cv*1000:.0f} mm3")
for ob in (B, Hh, Cut, X): bpy.data.objects.remove(ob)
print("\n".join(out))
