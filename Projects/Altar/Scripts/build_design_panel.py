"""Load design panel mesh (made by panel_mesh.py) into Blender.
5x5 in panel, papel picado design through-cut + female twist-lock sockets at top corners.
Units: mm (scene scale 0.001). X = width, Y = thickness (front face y=0, faces -Y), Z = up.

Pipeline (system Python, shapely):
  1. papel_profile.py  SVG -> 2D profile w/ bridges            -> <name>.profile.json
  2. panel_mesh.py     profile + sockets -> mesh (no booleans) -> <name>.mesh.json
  3. this script       mesh.json -> object DesignPanel
Run in Blender text editor or via addon socket.
"""
import json
import os

import bpy
import bmesh

MESH = "Images/PapelPicado/Papel2_rect_v1.mesh.json"   # rel. to blend dir
COLL = "DesignPanel"


def reset_collection(name):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    bpy.context.view_layer.active_layer_collection = \
        bpy.context.view_layer.layer_collection.children[name]
    return coll


def build():
    coll = reset_collection(COLL)
    with open(os.path.join(os.path.dirname(bpy.data.filepath), MESH), encoding="utf-8") as f:
        data = json.load(f)
    me = bpy.data.meshes.new("DesignPanel")
    me.from_pydata(data["verts"], [], data["faces"])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bad = sum(1 for e in bm.edges if not e.is_manifold)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("DesignPanel", me)
    coll.objects.link(o)
    print(f"{o.name} from {data['source']}: {len(me.vertices)} verts, {len(me.polygons)} faces, "
          f"non-manifold {bad}")
    return o


p = build()
bpy.context.view_layer.update()
print(f"{p.name}: dims {tuple(round(v, 3) for v in p.dimensions)}")
