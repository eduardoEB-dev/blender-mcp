# Export every printable part to STL/Print/ in print orientation (run inside Blender, LAST: after controls.py).
# Each part: copy -> orient for bed -> centered on XY, lowest point z0 -> STL (mm). Originals untouched.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

OUT = r"D:\Blender\blender-mcp\Projects\Cat In Hat\STL\Print"
os.makedirs(OUT, exist_ok=True)
FLIP = Matrix.Rotation(math.pi, 4, 'X')
# (object, file name, orientation): 'up' as modeled, 'flip' upside down, 'lay' stick axis -> X (lying on bed)
PARTS = [("BaseCloud", "01_BaseCloud_White", 'up'),
         ("Couch_Red", "02_Couch_Red", 'up'),
         ("MidCloud", "03_MidCloud_White", 'up'),
         ("TopCloud", "04_TopCloud_White", 'up'),
         ("Brim_White", "05_Brim_White_upsidedown", 'flip'),  # flat brim (BRIM_FLAT): top on bed
         ("Ring5_Red", "06_Ring5_Red_bottom", 'up'),
         ("Ring4_White", "07_Ring4_White", 'up'),
         ("Ring3_Red", "08_Ring3_Red", 'up'),
         ("Ring2_White", "09_Ring2_White", 'up'),
         ("Ring1_TopCap_Red", "10_TopCap_Red_upsidedown", 'flip'),
         ("Bracket_Brass", "11_Bracket_Brass", 'up')]           # flat; strings = Ø1.75 filament (not printed)
PARTS += [("Wheel_Brass", "15_Wheel_Brass", 'print_up'),                 # flat side down; 14x rods = filament now
          ("Lever_R_Brass", "16_LeverR_Brass", 'up'),                    # flat bottom (tongue) down
          ("Lever_L_Brass", "17_LeverL_Brass", 'up'),
          ("Knob_Shifter_Silver", "18_KnobShifter_Silver", 'up'),        # knobs: flat bottom down, hole up
          ("Knob_R1_Silver", "19_KnobR1_Silver", 'up'),
          ("Knob_R3_Silver", "20_KnobR3Cap_Silver", 'up'),
          ("Knob_R2_Dark", "21_KnobR2_Dark", 'up'),
          ("Knob_L_Dark", "22_KnobL_Dark", 'up'),
          ("Pedal_Square_Brass", "23_PedalSquare_Brass", 'print_up'),   # top face down, pocket up
          ("Pedal_Round_Brass", "24_PedalRound_Brass", 'print_up')]

def axis_to_x(me):
    """Rotation taking the stick's long axis (principal axis of its vertices) onto +X."""
    import numpy as np
    p = np.array([v.co[:] for v in me.vertices]); p -= p.mean(axis=0)
    w, vec = np.linalg.eigh(p.T @ p)
    return Vector(vec[:, -1]).normalized().rotation_difference(Vector((1, 0, 0))).to_matrix().to_4x4()

coll = bpy.data.collections.get("_export") or bpy.data.collections.new("_export")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
ONLY = globals().get("EXPORT_ONLY")                # optional set of file-name prefixes, e.g. {"15", "16"}
for name, fname, mode in PARTS:
    if ONLY and fname.split("_")[0] not in ONLY: continue
    src = bpy.data.objects[name]
    me = src.data.copy(); me.transform(src.matrix_world)
    if mode == 'flip': me.transform(FLIP)
    elif mode == 'lay': me.transform(axis_to_x(me))
    elif mode == 'print_up':                       # stored axis -> +Z
        me.transform(Vector(src["print_up"]).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4())
    # slicer-safe: weld, drop zero-area boolean slivers (slicers flag them as non-manifold/reversed), fix normals
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(3):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)   # slicers may weld up to ~0.01
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-3)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context='FACES')
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
        pinch = {f for e in bm.edges if len(e.link_faces) > 2 for f in e.link_faces}   # weld pinches: cut out + refill
        if pinch: bmesh.ops.delete(bm, geom=list(pinch), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=16)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        if all(e.is_manifold for e in bm.edges) and all(f.calc_area() >= 1e-7 for f in bm.faces): break
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    xs, ys, zs = ([v.co[i] for v in me.vertices] for i in range(3))
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    o = bpy.data.objects.new("_exp", me); coll.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    path = os.path.join(OUT, fname + ".stl")
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True, ascii_format=False)
    bm = bmesh.new(); bm.from_mesh(me)
    nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print(f"{fname:28s} {tuple(round(d, 1) for d in o.dimensions)} mm  non-manifold {nm}")
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
bpy.data.collections.remove(coll)
print("exported", len(PARTS), "->", OUT)
