"""Undo girl_ledge.sh: meshes of NP5_Elf + NP7_Backing_Girl back from the backup blend; everything else in the open blend stays. Run via girl_ledge_revert.sh."""
import bpy
BK = "G:/Blender/blender-mcp/Projects/NPMixUp/Blender/Backup_2026-12-10_girl-ledge/MixupTrophy_girl-with-ledge.blend"; N = ("NP5_Elf", "NP7_Backing_Girl"); had = set(bpy.data.materials.keys())
with bpy.data.libraries.load(BK) as (a, b): print("in backup", [n for n in N if n in a.meshes], [m for m in a.meshes if m.startswith(("NP5_Elf", "NP7_Backing_Girl"))]); b.objects = list(N)
for n, q in zip(N, b.objects):
    o = bpy.data.objects[n]; old = o.data; o.data = q.data; o.matrix_world = q.matrix_world.copy() if q.matrix_world.translation.length else o.matrix_world
    o.location, o.rotation_euler, o.scale = q.location, q.rotation_euler, q.scale; bpy.data.objects.remove(q); bpy.data.meshes.remove(old); o.data.name = n
    for i, m in enumerate(o.data.materials):
        base = m.name.rsplit(".", 1)[0]
        if m.name not in had and base in had: o.data.materials[i] = bpy.data.materials[base]
for x in [x for x in bpy.data.objects if x.name.startswith("_ElfClip.")]: bpy.data.objects.remove(x)
for m in [m for m in bpy.data.materials if m.name not in had and m.users - m.use_fake_user <= 0]: bpy.data.materials.remove(m)
bpy.context.view_layer.update()
for n in N: o = bpy.data.objects[n]; print("REVERTED", n, len(o.data.vertices), [round(v, 1) for v in o.dimensions], [round(v, 2) for v in o.location], [m.name for m in o.data.materials], [(m.name, m.object.name) for m in o.modifiers])
