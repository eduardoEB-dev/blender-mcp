# Export printable parts -> STL/ in print orientation (min z 0, centered), mm, manifold check. Run inside Blender.
import bpy, bmesh, math, os
from mathutils import Matrix, Vector
OUT = r"D:\Blender\blender-mcp\Projects\Staff\STL"
sc = bpy.context.scene
print("blender", bpy.app.version_string, "unit", sc.unit_settings.system, sc.unit_settings.scale_length)
RX = lambda d: Matrix.Rotation(math.radians(d), 4, 'X')
parts = {  # object -> (file, rotation to print orientation)
    "TopBall": ("TopBall", None), "Connector": ("Connector", None), "BottomCap": ("BottomCap", None),
    "Snake_Left_Head": ("Snake_Left_Head", None), "Snake_Left_Tail": ("Snake_Left_Tail", RX(180)),     # split, cut face down
    "Snake_Right_Head": ("Snake_Right_Head", None), "Snake_Right_Tail": ("Snake_Right_Tail", RX(180)),
    "Wing_R_Front": ("Wing_R_Front", RX(-90)), "Wing_R_Back": ("Wing_R_Back", RX(90)),
    "Wing_L_Front": ("Wing_L_Front", RX(-90)), "Wing_L_Back": ("Wing_L_Back", RX(90)),
    "WingPeg_R1": ("WingPeg_x8", None)}
ONLY = globals().get("ONLY")                # optional subset of part names
for o in sc.objects: o.select_set(False)
for name, (fn, rot) in parts.items():
    if ONLY and name not in ONLY: continue
    src = bpy.data.objects[name]
    me = src.data.copy(); me.transform(src.matrix_world)
    if rot: me.transform(rot)
    bm = bmesh.new(); bm.from_mesh(me)
    bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume(); bm.free()
    lo = Vector([min(v.co[i] for v in me.vertices) for i in range(3)]); hi = Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
    me.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    t = bpy.data.objects.new("_exp", me); sc.collection.objects.link(t)
    t.select_set(True); bpy.context.view_layer.objects.active = t
    path = os.path.join(OUT, fn + ".stl")
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0, use_scene_unit=False, apply_modifiers=True)
    bpy.data.objects.remove(t); bpy.data.meshes.remove(me)
    print(f"{fn}: nonmanifold={bad} vol={vol/1000:.1f}cm3 size={[round(h - l, 1) for l, h in zip(lo, hi)]} -> {os.path.getsize(path)//1024} KB")
