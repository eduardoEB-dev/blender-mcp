# Remix step 8c: collar redone as TRUE round (user: round all the way round, sides looked flat; ignore neck/body under it,
# body + head adjusted to it later). Circle in plan, bead profile (sqrt(sin) bulge -> tangent into flat top/bottom faces),
# size from old collar: circumference 131.4 -> dia 41.8, height 10.8. Pockets as collar.py. STL re-exported.
import bmesh, math, os
import numpy as np
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\collar.py", encoding="utf-8").read().split("o = bpy.data")[0])  # params
src = open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\collar.py", encoding="utf-8").read()
exec(src[src.index("def pocket_cutters"):src.index("for ob, zf, up in")] + src[src.index("def export"):src.index('export([collar], "Collar.stl")')])
DIA = 131.4 / math.pi                # old collar circumference
BEAD = 2.0                           # mid-height radius - face-edge radius
NTH, NZ = 192, 40
R_MID = DIA / 2; R_EDGE = R_MID - BEAD
os.makedirs(STL, exist_ok=True)
clear_obj("Collar")
bm = bmesh.new(); rings = []
for k in range(NZ + 1):
    t = (1 - math.cos(math.pi * k / NZ)) / 2; z = Z_BOT + (Z_TOP - Z_BOT) * t
    r = R_EDGE + BEAD * math.sqrt(max(0.0, math.sin(math.pi * t)))
    rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / NTH), r * math.sin(2 * math.pi * j / NTH), z)) for j in range(NTH)])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(NTH): bm.faces.new((r0[j], r0[(j + 1) % NTH], r1[(j + 1) % NTH], r1[j]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Collar"); bm.to_mesh(me); bm.free()
collar = bpy.data.objects.new("Collar", me); link(collar, "Parts", "black")
for c in pocket_cutters(Z_BOT, True): diff(collar, c)
for c in pocket_cutters(Z_TOP, False): diff(collar, c)
P = np.array([v.co[:] for v in me.vertices])
print("Collar dia", round(2 * R_MID, 1), "circ", round(math.pi * 2 * R_MID, 1), "face dia", round(2 * R_EDGE, 1),
      "height", round(P[:, 2].max() - P[:, 2].min(), 1), "bbox", P.min(0).round(1), P.max(0).round(1), "vol/nm", vol(collar))
export([collar], "Collar.stl")
bpy.ops.object.select_all(action='DESELECT')
