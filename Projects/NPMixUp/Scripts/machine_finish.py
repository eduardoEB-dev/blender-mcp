"""After machine_rebuild.sh + machine_recolor.sh: remove Tripo_Machine_Src + re-import duplicates, check nonmanifold, save. Run via bx.py."""
import bpy, bmesh
for n in ("Tripo_Machine_Src", "Tripo_ElfBoy_Src"):
    if n not in bpy.data.objects: continue
    s = bpy.data.objects[n]; d = s.data; bpy.data.objects.remove(s)
    if d.users == 0: bpy.data.meshes.remove(d)
names = {m.name for m in bpy.data.materials}
for m in list(bpy.data.materials):
    if m.name.startswith("tripo_material_") and m.name[-4] == "." and m.name[:-4] in names: bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if i.name[-4:-3] == "." and i.name[-3:].isdigit() and i.name[:-4] in bpy.data.images and "_basecolor" in i.name: bpy.data.images.remove(i)
dg = bpy.context.evaluated_depsgraph_get()
for n in ("NP5_Elf", "NP6_Elf", "NP7_Machine", "NP7_Backing_Boy", "NP7_Backing_Girl"):
    o = bpy.data.objects[n]; h = o.hide_get(); o.hide_set(False); bpy.context.view_layer.update(); e = o.evaluated_get(dg); b = bmesh.new(); b.from_mesh(e.to_mesh()); X = [v.co.x for v in b.verts]; l = o.matrix_world; print(n, "hidden", h, "nonmanifold", sum(1 for x in b.edges if not x.is_manifold), "dims", [round(q, 1) for q in o.dimensions]); b.free(); e.to_mesh_clear(); o.hide_set(h)
print("images", [i.name for i in bpy.data.images]); bpy.ops.wm.save_mainfile(); print("dirty", bpy.data.is_dirty)
