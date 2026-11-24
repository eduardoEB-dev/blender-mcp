"""Export BaseBack, Clock, NamePlate, Moon, Bat, PlayNamePlate (+ its Lines/Text parts) as separate
print-ready STLs (mm, on bed at z=0). Parts share their parent's placement so they load aligned
in Bambu (import together -> "single object with multiple parts").
Clock laid on its back (front face up) for SVG relief. Assembled scene left untouched.
Run: blender -b 13Chime.blend --python Scripts/export_stls.py
"""
import math
import os

import bpy
from mathutils import Matrix

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "STL")
os.makedirs(OUT_DIR, exist_ok=True)

# name -> rotation to print orientation
PLAY = Matrix.Rotation(math.radians(-90), 4, "X")  # back on bed, lines/text up
PIECES = {
    "BaseBack": Matrix.Identity(4),
    "Clock": Matrix.Rotation(math.radians(-90), 4, "X"),  # back (+Y) down, front (−Y) up
    "NamePlate": Matrix.Identity(4),  # already flat, border up
    "Moon": Matrix.Rotation(math.radians(-90), 4, "X"),  # craters + glue pocket up
    "Bat": Matrix.Rotation(math.radians(90), 4, "X"),  # upside down: front on bed, pegs up
    "PlayNamePlate": PLAY,
    "PlayNamePlate_Lines": PLAY,
    "PlayNamePlate_Text": PLAY,
}
# part -> parent whose centering it shares
PARTS = {"PlayNamePlate_Lines": "PlayNamePlate", "PlayNamePlate_Text": "PlayNamePlate"}


def placement(name):
    """Rotation + translation that centers `name` on the bed origin with its bottom at z=0."""
    rot = PIECES[name]
    m = rot @ bpy.data.objects[name].matrix_world
    xs, ys, zs = zip(*(m @ v.co for v in bpy.data.objects[name].data.vertices))
    return Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))) @ rot


for name in PIECES:
    src = bpy.data.objects[name]
    tmp = bpy.data.objects.new(name + "_print", src.data.copy())
    bpy.context.scene.collection.objects.link(tmp)
    tmp.data.transform(placement(PARTS.get(name, name)) @ src.matrix_world)

    bpy.ops.object.select_all(action="DESELECT")
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp
    path = os.path.abspath(os.path.join(OUT_DIR, f"13Chime_{name}.stl"))
    # scene scale 0.001 -> global_scale 1 keeps 1 BU = 1 mm in STL
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0,
                          apply_modifiers=True, use_scene_unit=False)
    print(f"EXPORTED {path} dims={tuple(round(v, 2) for v in tmp.dimensions)}")

    me = tmp.data
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.meshes.remove(me)

# combined files: parts pre-aligned in one STL (Bambu: right-click > Split > To parts)
COMBINED = {"PlayNamePlate_All": ["PlayNamePlate", "PlayNamePlate_Lines", "PlayNamePlate_Text"]}

for out_name, names in COMBINED.items():
    place = placement(names[0])
    tmps = []
    for name in names:
        tmp = bpy.data.objects.new(name + "_print", bpy.data.objects[name].data.copy())
        bpy.context.scene.collection.objects.link(tmp)
        tmp.data.transform(place @ bpy.data.objects[name].matrix_world)
        tmps.append(tmp)
    bpy.ops.object.select_all(action="DESELECT")
    for tmp in tmps:
        tmp.select_set(True)
    path = os.path.abspath(os.path.join(OUT_DIR, f"13Chime_{out_name}.stl"))
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0,
                          apply_modifiers=True, use_scene_unit=False)
    print(f"EXPORTED {path} parts={names}")
    for tmp in tmps:
        me = tmp.data
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.meshes.remove(me)
