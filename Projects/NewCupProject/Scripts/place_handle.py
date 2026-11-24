"""Import PrevSTL/handle.stl, lengthen arms by LENGTHEN (fraction of overall length),
mount on the cup pivots (standing up) as separate object "Handle".

STL frame: C-shape in XY, arms along +X (end plates with pivot holes at x~0), arm plates
6.35 thick in Y (y 0..6.35 and 90.17..96.52), hole axis along Y.
Stretch: verts with x > CUT_X move +dx (straight arm section only; end plates/bend untouched).
World: STL x -> +Z (up), STL y -> X (centered), STL z -> Y; hole center -> pivot.

Run: blender -b <file.blend> --python place_handle.py   (saves in place)
"""
import bpy, bmesh, math, mathutils, os

STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "PrevSTL", "handle.stl")
LENGTHEN = 0.05
CUT_X = 30.0
PIVOT_Y, PIVOT_Z = 41.88, 111.76

for ob in list(bpy.data.objects):
    if ob.name.startswith("Handle") and ob.name != "HandlePin": bpy.data.objects.remove(ob)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=os.path.normpath(STL))
h = bpy.context.selected_objects[0]; h.name = "Handle"; h.data.name = "Handle"
me = h.data
L = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
W = max(v.co.y for v in me.vertices)

# pivot hole center: hole-wall verts inside the near plate's thickness, near the end
hx, hz = 9.9, 9.9                       # rough; refine with circle fit on hole-wall verts
for _ in range(3):
    # inner web only (y 4.06..6.35 = side against the cup): the 10.8 pivot hole, not the 13 counterbore
    wall = [v.co for v in me.vertices if v.co.x < 20 and 4.0 < v.co.y < 6.4
            and math.hypot(v.co.x - hx, v.co.z - hz) < 6.0]
    # algebraic circle fit: x^2+z^2 + a x + b z + c = 0
    import numpy as np
    A = np.array([[c.x, c.z, 1.0] for c in wall]); bb = -np.array([c.x ** 2 + c.z ** 2 for c in wall])
    a, b, c0 = np.linalg.lstsq(A, bb, rcond=None)[0]
    hx, hz = -a / 2, -b / 2
hr = math.sqrt(hx * hx + hz * hz - c0)
print(f"HANDLE len {L:.2f} width {W:.2f} hole center x {hx:.2f} z {hz:.2f} r~{hr:.2f}")

# --- reshape end plates (STL frame, print orientation z up): round both corners -> half-circle
# end centered on the pin (radius = half plate width), tip ~0.7 higher than original.
# Trim only below the pin center; hole/counterbore and arm untouched.

END_CX = None                                      # half-circle center x (None = pin center)
Z_HI0, TAPER = 19.82, 0.105                       # top edge: flat to x=10, then arm taper


def z_hi(x):
    return Z_HI0 if x <= 10 else Z_HI0 - TAPER * (x - 10)


def end_outline():
    # half-circle end centered on the pin's x, radius = half plate width (symmetric round end)
    rc = Z_HI0 / 2
    cx = hx if END_CX is None else END_CX
    pts = [(cx + 2, -3.0), (cx, -3.0), (cx, 0.0)]
    for i in range(1, 96):
        a = math.radians(-90 - 180 * i / 96)
        pts.append((cx + rc * math.cos(a), rc + rc * math.sin(a)))
    pts += [(cx, Z_HI0), (cx, Z_HI0 + 3), (cx + 2, Z_HI0 + 3)]
    return pts


def prism(name, outline, y0, y1):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in outline]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.y = y1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    ob = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(ob)
    return ob


def boolean(target, tool, op):
    md = target.modifiers.new("b", 'BOOLEAN'); md.operation = op; md.solver = 'EXACT'; md.object = tool
    nm = bpy.data.meshes.new_from_object(target.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = target.data; target.modifiers.clear(); target.data = nm; nm.name = old.name
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(tool)


O = end_outline()
x_trim = hx if END_CX is None else END_CX
for y0, y1 in ((0.0, 6.35), (W - 6.35, W)):
    # trim only (no fill): half-circle sits inside the original end (<=0.07 proud near the top),
    # so the original arm surface/edges stay intact - no seam. Only x < pin center is touched.
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = ((v.co.x + 0.5) * (x_trim + 15) - 15, y0 - 1 + (v.co.y + 0.5) * (y1 - y0 + 2), -5 + (v.co.z + 0.5) * 30)
    tm = bpy.data.meshes.new("Trim"); bm.to_mesh(tm); bm.free()
    trim = bpy.data.objects.new("Trim", tm); bpy.context.scene.collection.objects.link(trim)
    inside = prism("Inside", O, y0 - 2, y1 + 2)
    boolean(trim, inside, 'DIFFERENCE')
    boolean(h, trim, 'DIFFERENCE')
me = h.data
bm = bmesh.new(); bm.from_mesh(me)                  # close tiny slivers left at the trim seam
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
r = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bm, faces=r["faces"])
bm.to_mesh(me); bm.free(); me.update()
print(f"HANDLE end reshaped: half-circle r {Z_HI0/2:.2f} at x {hx if END_CX is None else END_CX:.2f}, holes filled {len(r['faces'])}")

dx = L * LENGTHEN
for v in me.vertices:
    if v.co.x > CUT_X: v.co.x += dx
me.update()

R = mathutils.Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_4x4()   # cols: x->Z, y->X, z->Y
T = mathutils.Matrix.Translation((0, PIVOT_Y, PIVOT_Z)) @ R @ mathutils.Matrix.Translation((-hx, -W / 2, -hz))
me.transform(T); me.update()
h.matrix_world = mathutils.Matrix.Identity(4)

from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
th = BVHTree.FromObject(h, dg)
for n in ("New_Cup_NoFloats_Half", "HandlePin", "Spigot"):
    if n in bpy.data.objects:
        print(f"HANDLE overlaps with {n}: {len(th.overlap(BVHTree.FromObject(bpy.data.objects[n], dg)))}")
bm = bmesh.new(); bm.from_mesh(me)
print(f"HANDLE new len {L + dx:.2f} top z {max(v.co.z for v in me.vertices):.2f} "
      f"x {min(v.co.x for v in me.vertices):.2f}..{max(v.co.x for v in me.vertices):.2f} "
      f"nonmanifold {sum(not e.is_manifold for e in bm.edges)}")
bm.free()
bpy.ops.wm.save_mainfile()
print("HANDLE saved", bpy.data.filepath)
