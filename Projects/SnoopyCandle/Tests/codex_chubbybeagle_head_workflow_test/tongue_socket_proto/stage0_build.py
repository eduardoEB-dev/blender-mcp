"""Stage 0: build isolated prototype blend from ChubbyBeagleCandle.blend (opened read-only, saved ONLY to a new path).
Keeps: core (reference, hidden) + working copy, tongue moved to documented seat (object transform only),
fitted parts for the pocket assessment."""
import bpy, json, sys
from pathlib import Path
here = Path(__file__).parent
SRC = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle.blend"
assert bpy.data.filepath.lower() == SRC.lower()
KEEP = ["_TMP_Head_V5SmoothEyes_UpperFace", "V5_PlushTongue", "V5_PlushNose", "V5_PlushEarL", "V5_PlushEarR",
        "V5_EyeL_black", "V5_EyeL_dome", "V5_EyeR_black", "V5_EyeR_dome", "V5_PlushArmL", "V5_PlushArmR"]
for o in list(bpy.data.objects):
    if o.name not in KEEP:
        bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
sc = bpy.context.scene
ref = bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
ref.name = "REF_UpperFace_source"
for n in ("S0_Core_original",):
    c = ref.copy(); c.data = ref.data.copy(); c.name = n; c.data.name = n; sc.collection.objects.link(c)
ref.hide_set(True); ref.hide_render = True
t = bpy.data.objects["V5_PlushTongue"]
t.location = (t.location.x + 220.08, t.location.y - 305.14, t.location.z - 1.32)  # documented seat
info = {n: [len(bpy.data.objects[n].data.vertices), len(bpy.data.objects[n].data.polygons)] for n in [o.name for o in sc.objects]}
info["tongue_matrix_translation"] = list(t.matrix_world.translation)
out = here / "ChubbyBeagleTongueSocket_proto.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=True)
print("@@DONE@@", json.dumps(info), flush=True)
