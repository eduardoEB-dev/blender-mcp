import bpy, bmesh, math, json
from mathutils import Vector

print("=== FILE STATE ===")
print("filepath:", bpy.data.filepath)
print("file_saved:", bpy.data.file_saved if hasattr(bpy.data, 'file_saved') else 'n/a')
print("filename:", bpy.data.filename if hasattr(bpy.data, 'filename') else 'n/a')

# Reference points (world space)
with open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\under_eye_reference_points.json", "r") as f:
    data = json.load(f)
if isinstance(data, dict):
    data = data.get("points", data)
pts = data
print("\n=== REFERENCE POINTS ===")
print("count:", len(pts))
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
print("x: %.2f .. %.2f" % (min(xs), max(xs)))
print("y: %.2f .. %.2f" % (min(ys), max(ys)))
print("z: %.2f .. %.2f" % (min(zs), max(zs)))

# Bridge zone: between the eyes, upper face. Eyes are around z 230-260, y -40..-60.
# Two long pink streaks between eyes + lower-right extension.
# Target zone: x 430..500, y -70..-40, z 225..265
print("\n=== BRIDGE ZONE CANDIDATES ===")
# world bounds helper
def world_bounds(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    mw = obj.matrix_world
    xs2, ys2, zs2 = [], [], []
    for v in bm.verts:
        w = mw @ v.co
        xs2.append(w.x); ys2.append(w.y); zs2.append(w.z)
    bm.free()
    return (min(xs2), max(xs2), min(ys2), max(ys2), min(zs2), max(zs2))

# zone of interest (world)
ZX0,ZX1,ZY0,ZY1,ZZ0,ZZ1 = 420,510, -75, -35, 220, 270

cands = []
for obj in bpy.data.objects:
    if obj.type != 'MESH':
        continue
    try:
        b = world_bounds(obj)
    except Exception as e:
        continue
    ox0,ox1,oy0,oy1,oz0,oz1 = b
    # does object intersect the bridge zone?
    inter = not (ox1 < ZX0 or ox0 > ZX1 or oy1 < ZY0 or oy0 > ZY1 or oz1 < ZZ0 or oz0 > ZZ1)
    if inter:
        cands.append((obj.name, len(obj.data.vertices), (ox0,ox1,oy0,oy1,oz0,oz1), obj.hide_viewport, obj.location))

print("objects intersecting bridge zone:")
for c in cands:
    print("  %s | verts=%d | bounds=(%.1f..%.1f, %.1f..%.1f, %.1f..%.1f) | hide_vp=%s | loc=(%.1f,%.1f,%.1f)" % (
        c[0], c[1], c[2][0],c[2][1],c[2][2],c[2][3],c[2][4],c[2][5], c[3], c[4].x,c[4].y,c[4].z))
