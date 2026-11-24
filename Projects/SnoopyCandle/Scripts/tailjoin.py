# Rejoin tail to body (user 2026-11-01: support under tail OK; seam fixes not converging). Remix = Remix ∪ Tail(-n*OVERLAP) ∪ plug
# (GlueKey11 scaled to fill both pockets, no internal void). Keeps accepted underside fixes (tail fair, valley + run-in).
# Backup of split body: hidden Remix_split. Tail / GlueKey11 hidden. Rerun-safe from Remix_split.
# NOTE: rerunning tail.py re-splits from Remix_pretail -> then rerun this.
import bpy, bmesh
from mathutils import Matrix
OVERLAP = globals().get("OVERLAP", 0.05)                      # mm tail pushed into body before union

src = bpy.data.objects["Remix"]; assert src.mode == 'OBJECT'
tail = bpy.data.objects["Tail"]; key = bpy.data.objects["GlueKey11"]
bak = bpy.data.objects.get("Remix_split")
if not bak:
    bak = src.copy(); bak.data = src.data.copy(); bak.name = bak.data.name = "Remix_split"
    for c in src.users_collection: c.objects.link(bak)
    bak.hide_set(True); bak.hide_render = True
else:
    old = src.data; src.data = bak.data.copy(); bpy.data.meshes.remove(old)
src.data.name = "Remix"


def boolean(target, cut, op):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)


plug = key.copy(); plug.data = key.data.copy(); plug.name = "_plug"; bpy.context.scene.collection.objects.link(plug)
plug.data.transform(Matrix.Scale(6.0 / 5.7 + 0.01, 4))        # 5.7 key -> fills 6.0 pocket (+ overlap)
from mathutils import Vector
tj = tail.copy(); tj.data = tail.data.copy(); tj.name = "_tj"; bpy.context.scene.collection.objects.link(tj)
tj.data.transform(Matrix.Translation(-Vector(tail["print_up"]) * OVERLAP))   # push into body: overlap, not coincident faces
boolean(src, tj, 'UNION'); boolean(src, plug, 'UNION')
me = tj.data; bpy.data.objects.remove(tj, do_unlink=True); bpy.data.meshes.remove(me)
me = plug.data; bpy.data.objects.remove(plug, do_unlink=True); bpy.data.meshes.remove(me)
for o in (tail, key): o.hide_set(True); o.hide_render = True

b = bmesh.new(); b.from_mesh(src.data); nm = sum(1 for e in b.edges if not e.is_manifold); seen = set(); shells = 0
for v0 in b.verts:
    if v0.index in seen: continue
    shells += 1; st = [v0]; seen.add(v0.index)
    while st:
        q = st.pop()
        for e in q.link_edges:
            w = e.other_vert(q)
            if w.index not in seen: seen.add(w.index); st.append(w)
print(f"Remix joined: verts {len(b.verts)} shells {shells} nonmanifold {nm} vol {b.calc_volume(signed=True) / 1000:.2f} cm3")
b.free()

# drop zero-volume seam debris (3-4 face flat shells from coincident joint faces)
b = bmesh.new(); b.from_mesh(src.data); b.faces.ensure_lookup_table(); seen = set(); kill = []
for f0 in b.faces:
    if f0.index in seen: continue
    st = [f0]; seen.add(f0.index); F = []
    while st:
        f = st.pop(); F.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    if len(F) < 100: kill += F
vk = {v for f in kill for v in f.verts}
bmesh.ops.delete(b, geom=kill, context='FACES'); bmesh.ops.delete(b, geom=[v for v in vk if v.is_valid and not v.link_faces], context='VERTS')
nm = sum(1 for e in b.edges if not e.is_manifold)
b.to_mesh(src.data); b.free(); src.data.update()
print(f"debris shells removed: {len(kill)} faces; nonmanifold {nm}")
