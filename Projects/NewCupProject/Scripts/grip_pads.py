"""Inner can-grip pads (replaces inner_ring.py): N rounded oval pads on the inner wall.
Same vertical band/profile and peak depth as the original 4 flats (z 20.26-29.0, peak r 32.94)
so a can grips the same way; different count, positions and shape (smooth oval falloff).

Run: blender -b <file.blend> --python grip_pads.py   (saves in place)
"""
import bpy, bmesh, math

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91
R_WALL, R_BACK = 33.78, 34.6
ANGLES = (30, 90, 150, 210, 270, 330)      # deg from front (spigot) - avoids the 0deg spigot bore
HALF_W, FLAT_W = 12.0, 4.0                  # pad half-width, flat-center half-width (deg)
A_STEP = 0.25

# (r, z) measured profile of the original flats at their center, bottom -> top
PROFILE = [
    (33.78, 20.26), (33.77, 20.34), (33.75, 20.45), (33.73, 20.57), (33.70, 20.71), (33.67, 20.92),
    (33.63, 21.13), (33.59, 21.38), (33.54, 21.63), (33.48, 21.98), (33.42, 22.31), (33.36, 22.63),
    (33.29, 23.05), (33.20, 23.53), (33.13, 23.97), (33.04, 24.45), (32.95, 24.97), (32.94, 25.01),
    (32.94, 26.29), (32.94, 27.55), (32.98, 27.61), (33.07, 27.77), (33.18, 27.97), (33.29, 28.15),
    (33.38, 28.31), (33.50, 28.52), (33.60, 28.70), (33.70, 28.86), (33.75, 28.96), (33.78, 29.00),
]


def h(a):   # 1 in the flat center, smooth (cosine) fall to 0 at HALF_W -> oval outline
    t = min(max((abs(a) - FLAT_W) / (HALF_W - FLAT_W), 0.0), 1.0)
    return 0.5 + 0.5 * math.cos(math.pi * t)


def xyz(ang_deg, r, z):
    t = math.radians(ang_deg)
    return (r * math.sin(t), CY - r * math.cos(t), z)


o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')

# --- remove the original 4 flats (45/135/225/315, z 20.26-29.0): revolved cutter, 0.04 into
# the wall over the band, tapering smoothly to inside the wall at both ends (no step/crease line)
R_CUT, DEPTH, TAPER, Z0, Z1, SEGC = R_WALL, 0.04, 3.0, 20.26, 29.0, 488
prof = [(31.0, Z0 - TAPER - 0.2), (R_CUT - 0.03, Z0 - TAPER - 0.2)]
prof += [(R_CUT - 0.03 + (DEPTH + 0.03) * (0.5 - 0.5 * math.cos(math.pi * i / 12)), Z0 - TAPER + TAPER * i / 12) for i in range(13)]
prof += [(R_CUT + DEPTH - (DEPTH + 0.03) * (0.5 - 0.5 * math.cos(math.pi * i / 12)), Z1 + TAPER * i / 12) for i in range(13)]
prof += [(R_CUT - 0.03, Z1 + TAPER + 0.2), (31.0, Z1 + TAPER + 0.2)]
bm = bmesh.new()
rings = [[bm.verts.new(xyz(360.0 * k / SEGC, r, z)) for k in range(SEGC)] for r, z in prof]
for j in range(len(rings)):
    A, B = rings[j], rings[(j + 1) % len(rings)]
    for k in range(SEGC):
        bm.faces.new((A[k], A[(k + 1) % SEGC], B[(k + 1) % SEGC], B[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
cme = bpy.data.meshes.new("OldFlatCut"); bm.to_mesh(cme); bm.free()
cut = bpy.data.objects.new("OldFlatCut", cme); bpy.context.scene.collection.objects.link(cut)
nv = len(o.data.vertices)
md = o.modifiers.new("b", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = cut
new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
assert len(new.vertices) > 0.9 * nv, f"flat cut lost geometry ({nv} -> {len(new.vertices)})"
old = o.data; o.modifiers.clear(); o.data = new; new.name = old.name; bpy.data.meshes.remove(old)
bpy.data.objects.remove(cut); bpy.data.meshes.remove(cme)

bm = bmesh.new()
n_a = int(round(2 * HALF_W / A_STEP)) + 1
for c in ANGLES:
    angs = [-HALF_W + i * A_STEP for i in range(n_a)]
    inner = [[bm.verts.new(xyz(c + a, R_WALL + 0.01 - (R_WALL - r) * h(a), z)) for a in angs] for r, z in PROFILE]
    back = [[bm.verts.new(xyz(c + a, R_BACK, z)) for a in angs] for r, z in PROFILE]
    nz = len(PROFILE)
    for j in range(nz - 1):
        for i in range(n_a - 1):
            bm.faces.new((inner[j][i], inner[j][i + 1], inner[j + 1][i + 1], inner[j + 1][i]))
            bm.faces.new((back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1]))
    border = [(0, i) for i in range(n_a)] + [(j, n_a - 1) for j in range(1, nz)] + \
             [(nz - 1, i) for i in range(n_a - 2, -1, -1)] + [(j, 0) for j in range(nz - 2, 0, -1)]
    for k in range(len(border)):
        (ja, ia), (jb, ib) = border[k], border[(k + 1) % len(border)]
        bm.faces.new((inner[ja][ia], inner[jb][ib], back[jb][ib], back[ja][ia]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("GripPads"); bm.to_mesh(me); bm.free()
pads = bpy.data.objects.new("GripPads", me); bpy.context.scene.collection.objects.link(pads)

o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')
nv = len(o.data.vertices)
md = o.modifiers.new("b", 'BOOLEAN'); md.operation = 'UNION'; md.solver = 'EXACT'; md.object = pads
new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
assert len(new.vertices) > 0.9 * nv, f"union lost geometry ({nv} -> {len(new.vertices)})"
old = o.data; o.modifiers.clear(); o.data = new; new.name = old.name; bpy.data.meshes.remove(old)
bpy.data.objects.remove(pads); bpy.data.meshes.remove(me)

bm = bmesh.new(); bm.from_mesh(o.data)
print(f"PADS {len(ANGLES)} at {ANGLES}; cup verts {len(o.data.vertices)} nonmanifold {sum(not e.is_manifold for e in bm.edges)}")
bm.free()
bpy.ops.wm.save_mainfile()
print("PADS saved", bpy.data.filepath)
