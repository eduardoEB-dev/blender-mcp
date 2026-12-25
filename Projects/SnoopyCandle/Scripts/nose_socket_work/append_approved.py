# Append approved head + nose from autosave into live session; remap duplicate materials; verify hashes. Never saves.
import bpy, hashlib, numpy as np
AS = r"C:\Users\eduar\AppData\Local\Temp\ChubbyBeagleCandle_26800_autosave.blend"
WANT = {"_TMP_Head_V5SmoothEyes_EyesMirrorClean": ("V5_Body", "84b3c6d6874c"), "_TMP_V5_PlushNose_BackSmooth": ("V5_Face", "cea84878d82c")}
def h(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a)
    return hashlib.md5(a.tobytes()).hexdigest()[:12]
assert not any(n in bpy.data.objects or n in bpy.data.meshes for n in WANT)
mats0 = set(bpy.data.materials.keys())
with bpy.data.libraries.load(AS, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in WANT]
for o in dst.objects:
    coll = bpy.data.collections[WANT[o.name][0]]; coll.objects.link(o)
    for slot in o.material_slots:
        m = slot.material
        if m and m.name not in mats0 and m.name.rsplit(".", 1)[0] in mats0:
            slot.material = bpy.data.materials[m.name.rsplit(".", 1)[0]]
    print(o.name, "mesh", o.data.name, "hash ok", h(o) == WANT[o.name][1], "coll", [c.name for c in o.users_collection])
for m in [m for m in bpy.data.materials if m.name not in mats0 and m.users == 0]:
    bpy.data.materials.remove(m)
print("new materials kept", [m for m in bpy.data.materials.keys() if m not in mats0])
print("libraries", [l.filepath for l in bpy.data.libraries])
bpy.data.objects["V5_PlushNose"].hide_set(True)
bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"].hide_set(True)
