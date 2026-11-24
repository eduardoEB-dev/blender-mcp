# Couch (red plush sofa) for Cat In Hat balloon (run inside Blender after base_cloud.py).
# Rounded pieces (seat cushion, padded backrest, rolled arms) -> voxel remesh (soft plush union) -> spiral scrolls on rolled-arm fronts,
# Bottom flat at pocket floor; prints upright.
# Re-runnable: rebuilds Couch_Red.
import bpy, bmesh, math
from mathutils import Vector, Matrix

exec(open(r"D:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
Z0 = COUCH_BOT                     # bottom (z 15)
HW, HD = 25.0, 15.0                # design half-size; geometry scaled by COUCH_SCALE about (0, 0, Z0)
ARM_IN = 19.5                      # arm inner x
ROLL_R, ROLL_X, ROLL_Z = 5.0, 22.5, Z0 + 20.0
SPIRAL_TURNS, SPIRAL_W, SPIRAL_H = 2.25, 0.9, 0.6
NESTLE_CLR = 0.6                   # couch->cloud gap (covers 0.5 proud spirals)
couch_c = coll("Couch")
bm = bmesh.new()

def rbox(x0, x1, y0, y1, z0, z1, bev):
    """Rounded box into bm (bevel all edges)."""
    g = bmesh.ops.create_cube(bm, size=1.0)
    vs = g['verts']
    for v in vs:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0),
                       (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    es = list({e for v in vs for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=vs + es, offset=bev, segments=4, affect='EDGES', profile=0.5)

def roll(x, y0, y1, z, r):
    """Cylinder along Y with rounded ends."""
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=y1 - y0)
    bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, (y0 + y1) / 2, z))

# base / skirt
rbox(-ARM_IN - 0.5, ARM_IN + 0.5, -HD + 1, HD - 1, Z0, Z0 + 12, 1.5)
# seat cushion (one long, tucks under backrest)
rbox(-ARM_IN, ARM_IN, -HD, HD - 8, Z0 + 10, Z0 + 16.5, 2.5)
# padded backrest, no separate cushions (ref Couch.jpg); slightly thicker (9). Two halves overlap 3 at center -> soft dip
for s in (-1, 1):
    x0, x1 = sorted((-s * 1.5, s * (ARM_IN + 1.5)))
    rbox(x0, x1, HD - 9, HD, Z0, Z0 + 30, 3.5)
# arms: body + rolled top
for s in (-1, 1):
    x0, x1 = sorted((s * ARM_IN, s * HW))
    rbox(x0, x1, -HD, HD, Z0, Z0 + 20, 1.5)
    roll(s * ROLL_X, -HD, HD, ROLL_Z, ROLL_R)

def scale_bm(b):
    for v in b.verts:
        v.co = Vector((v.co.x * COUCH_SCALE, v.co.y * COUCH_SCALE, Z0 + (v.co.z - Z0) * COUCH_SCALE))

scale_bm(bm)
me = bpy.data.meshes.new("Couch_Red"); bm.to_mesh(me); bm.free()
wipe("Couch_Red")
couch = bpy.data.objects.new("Couch_Red", me); couch_c.objects.link(couch)
remesh(couch, 0.25)
ref = coll("Ref")

# flat bottom on pocket floor: trim 0.3 above floor (coplanar cut breaks EXACT boolean), then drop 0.3
cut = box("_cutBot", (200, 200, 50), (0, 0, Z0 + 0.3 - 25), ref)
boolean(couch, cut, 'DIFFERENCE'); wipe("_cutBot")
for v in couch.data.vertices: v.co.z -= 0.3
# nestle cutter = couch before spirals (thin spiral tubes break booleans), grown to clear spirals too
for o in [o for o in bpy.data.objects if o.name.startswith("_couchGrow")]: wipe(o.name)
nestle = couch.copy(); nestle.data = couch.data.copy(); nestle.name = "_couchGrow"; ref.objects.link(nestle)
d = nestle.modifiers.new("d", 'DISPLACE'); d.direction = 'NORMAL'; d.strength = NESTLE_CLR; d.mid_level = 0.0
bpy.context.view_layer.objects.active = nestle
bpy.ops.object.modifier_apply(modifier=d.name)
remesh(nestle, 0.3)                # displace self-intersects at creases -> voxel clean for EXACT boolean

# spiral scrolls on rolled-arm fronts (raised tube on the front face)
for s in (-1, 1):
    bm = bmesh.new()
    n = 120; r0, r1 = 0.6, ROLL_R - 1.0
    pts = []
    for k in range(n + 1):
        t = k / n; a = 2 * math.pi * SPIRAL_TURNS * t * -s
        r = r0 + (r1 - r0) * t
        pts.append(Vector((s * ROLL_X + r * math.cos(a), -HD - SPIRAL_H / 2 + 0.3, ROLL_Z + r * math.sin(a))))
    for p in pts:   # chain of small spheres -> remesh to a tube
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=SPIRAL_W / 2)
        bmesh.ops.scale(bm, verts=g['verts'], vec=(1, SPIRAL_H / SPIRAL_W * 1.6, 1))
        bmesh.ops.translate(bm, verts=g['verts'], vec=p)
    scale_bm(bm)
    me = bpy.data.meshes.new("_spiral"); bm.to_mesh(me); bm.free()
    sp = bpy.data.objects.new("_spiral", me); ref.objects.link(sp)
    remesh(sp, 0.12)
    boolean(couch, sp, 'UNION'); wipe("_spiral")


print("pinches split", split_pinches(couch))
check(couch)

# nestle: cut couch shape (+CLR) out of base cloud so rolled arms clear the hugging puffs
# (base_cloud.py only cuts the footprint pocket -> always run couch.py after base_cloud.py)
base = bpy.data.objects["BaseCloud"]
boolean(base, nestle, 'DIFFERENCE'); wipe("_couchGrow")
print("base cloud pinches split", split_pinches(base))
check(base)
bpy.data.objects["CouchProxy"].hide_viewport = True
bpy.data.objects["CouchProxy"].hide_render = True
