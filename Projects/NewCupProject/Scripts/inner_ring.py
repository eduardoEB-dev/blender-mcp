"""Replace the 4 inner-wall flats (45/135/225/315 deg, z 20.26-29.0) with one continuous
inward ring of the same profile (revolved 360deg), unioned onto the body.

Profile measured at center of the 135deg flat: slopes in from wall (r 33.78, z 20.26)
to r 32.94 at z 25.0, straight to z 27.55, rounds back to wall at z 29.0.

Run: blender -b <file.blend> --python inner_ring.py   (saves in place)
"""
import bpy, bmesh, math

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91
R_WALL = 33.78
PROUD = 0.02          # ring sits this much inside the old flats so it fully contains them
R_BACK = 34.6         # profile closes inside wall material
SEGMENTS = 488        # match top rim ring

# (r, z) measured profile, bottom -> top
PROFILE = [
    (33.78, 20.26), (33.77, 20.34), (33.75, 20.45), (33.73, 20.57), (33.70, 20.71), (33.67, 20.92),
    (33.63, 21.13), (33.59, 21.38), (33.54, 21.63), (33.48, 21.98), (33.42, 22.31), (33.36, 22.63),
    (33.29, 23.05), (33.20, 23.53), (33.13, 23.97), (33.04, 24.45), (32.95, 24.97), (32.94, 25.01),
    (32.94, 26.29), (32.94, 27.55), (32.98, 27.61), (33.07, 27.77), (33.18, 27.97), (33.29, 28.15),
    (33.38, 28.31), (33.50, 28.52), (33.60, 28.70), (33.70, 28.86), (33.75, 28.96), (33.78, 29.00),
]


def prof():
    # push protruding part PROUD inward; ends start just inside the wall
    pts = [(r - PROUD if r < R_WALL - 1e-3 else R_WALL + 0.01, z) for r, z in PROFILE]
    return pts + [(R_BACK, PROFILE[-1][1] + 0.3), (R_BACK, PROFILE[0][1] - 0.3)]


o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')

P = prof()
bm = bmesh.new()
rings = []
for k in range(SEGMENTS):
    a = 2 * math.pi * k / SEGMENTS
    rings.append([bm.verts.new((r * math.sin(a), CY - r * math.cos(a), z)) for r, z in P])
n = len(P)
for k in range(SEGMENTS):
    A, B = rings[k], rings[(k + 1) % SEGMENTS]
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
rme = bpy.data.meshes.new("InnerRing"); bm.to_mesh(rme); bm.free()
ring = bpy.data.objects.new("InnerRing", rme)
bpy.context.scene.collection.objects.link(ring)

mod = o.modifiers.new("Ring", 'BOOLEAN')
mod.operation = 'UNION'; mod.solver = 'EXACT'; mod.object = ring
me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name
bpy.data.meshes.remove(old)
bpy.data.objects.remove(ring); bpy.data.meshes.remove(rme)

bm = bmesh.new(); bm.from_mesh(o.data)
print(f"RING result verts {len(o.data.vertices)} nonmanifold {sum(1 for e in bm.edges if not e.is_manifold)}")
bm.free()
bpy.ops.wm.save_mainfile()
print("RING saved", bpy.data.filepath)
