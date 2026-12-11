"""Base v2 (2026-12-09): clean from-scratch base, replaces the AI-cut NP_Base (old one kept hidden as NP_Base_old).
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_base_v2.py
Plinth (step, 0.8 top chamfer) -> tapered block with flat top (body sits here, 26.8 local) -> name plate pocket in the leaning front face, 2 pin holes.
Coords below = world coords of the old NP_Base (object at LOC); mesh is stored local like before. No export, no save."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
LOC = Vector((-34.4607, -61.7056, -4.1859))
Z0, ZP, ZT = -4.1859, 2.5, 22.614                 # bottom, plinth top, block top (world)
CH = 0.8                                           # plinth top chamfer
CX, HF, HB, HC = 112.75, 56.0, 61.5, 58.5   # widened 2026-12-09 (user; lip 139.5 -> 150.7, top +2/side; was 54.0, 59.5, 56.5; pocket + slot unchanged)
#        # symmetric about x=CX (body centre); half-widths: front, back, back chamfer start
TOP = [(CX - HF, -88.0), (CX + HF, -88.0), (CX + HB, -51.5), (CX + HC, -48.0), (CX - HC, -48.0), (CX - HB, -51.5)]   # CCW: front (plate side, narrower), right, chamfer, back (wider), chamfer, left
OFF_BLOCK = [3.0, 11.1, 8.5, 4.0, 8.5, 11.1]     # was 3.0, 7.5, 6.0, 4.0, 6.0, 7.5
#         # block bottom = top pushed out per edge (front lean ~8.5 deg)
OFF_PLINTH = [2.5, 2.5, 2.5, 1.5, 2.5, 2.5]        # step width per edge
POCKET = (96.3, 18.9, 4.0, 1.2)                    # name plate 96 x 18.6 (4 chamfer) + 0.15/side, depth
SLOT = dict(x=112.75, L=100.4, y0=-71.2, y1=-64.8, depth=10.2)   # backing tab 100 x 6 x 10 + 0.2/side (13Chime style), centred on top depth
PINS = []; PIN_D, PIN_H = 5.4, 6.0                # no pin holes (user 2026-12-09): backing plugs into a slot instead

def offset(P, d):
    n = len(P); L = []
    for i in range(n):
        a, b = Vector(P[i]), Vector(P[(i + 1) % n]); t = (b - a).normalized(); nrm = Vector((t.y, -t.x))
        L.append((a + nrm * d[i], t))
    out = []
    for i in range(n):
        (p1, t1), (p2, t2) = L[i - 1], L[i]
        den = t1.x * t2.y - t1.y * t2.x; s = ((p2.x - p1.x) * t2.y - (p2.y - p1.y) * t2.x) / den
        out.append(tuple(p1 + t1 * s))
    return out
blk = offset(TOP, OFF_BLOCK); pl = offset(blk, OFF_PLINTH); plc = offset(pl, [-CH] * 6)
rings = [(pl, Z0), (pl, ZP - CH), (plc, ZP), (blk, ZP), (TOP, ZT)]
def loft(name, rings):
    bm = bmesh.new(); R = [[bm.verts.new((x, y, z)) for x, y in P] for P, z in rings]; n = len(R[0])
    bm.faces.new(list(reversed(R[0])))
    for A, B in zip(R, R[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def solid(name, verts2d_lo, verts2d_hi):
    """prism between two rings of 3D points"""
    bm = bmesh.new(); A = [bm.verts.new(p) for p in verts2d_lo]; B = [bm.verts.new(p) for p in verts2d_hi]; n = len(A)
    bm.faces.new(list(reversed(A))); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def boolean(t, c):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)

old = bpy.data.objects.get("NP_Base")
if old and "NP_Base_old" in bpy.data.objects: bpy.data.objects.remove(old)        # AI-cut original already kept as NP_Base_old
elif old: old.name = "NP_Base_old"; old.hide_set(True); old.hide_render = True
for o in [o for o in bpy.data.objects if o.name == "NP_Base" or o.name.startswith("_tb_")]: bpy.data.objects.remove(o)
base = loft("NP_Base", rings)
# pocket: octagon on the front face plane (bottom front edge -> top front edge)
fb_y = blk[0][1]; ft = Vector((0, TOP[0][1] - fb_y, ZT - ZP)); H = ft.length; tv = ft.normalized(); nv = Vector((0, -tv.z, tv.y))   # up-face, outward
cx = (TOP[0][0] + TOP[1][0] + blk[0][0] + blk[1][0]) / 4; C = Vector((cx, fb_y, ZP)) + tv * (H / 2)
W, Hh, c, dep = POCKET; w2, h2 = W / 2, Hh / 2
oct_ = [(-w2 + c, -h2), (w2 - c, -h2), (w2, -h2 + c), (w2, h2 - c), (w2 - c, h2), (-w2 + c, h2), (-w2, h2 - c), (-w2, -h2 + c)]
X = Vector((1, 0, 0)); pt = lambda u, v, w: tuple(C + X * u + tv * v + nv * w)
boolean(base, solid("_tb_pocket", [pt(u, v, -dep) for u, v in oct_], [pt(u, v, 3.0) for u, v in oct_]))
for px, py in PINS:
    k = 48; ring = [(px + PIN_D / 2 * math.cos(2 * math.pi * i / k), py + PIN_D / 2 * math.sin(2 * math.pi * i / k)) for i in range(k)]
    boolean(base, solid("_tb_pin", [(x, y, ZT - PIN_H) for x, y in ring], [(x, y, ZT + 2) for x, y in ring]))
sl = [(SLOT["x"] - SLOT["L"] / 2, SLOT["y0"]), (SLOT["x"] + SLOT["L"] / 2, SLOT["y0"]), (SLOT["x"] + SLOT["L"] / 2, SLOT["y1"]), (SLOT["x"] - SLOT["L"] / 2, SLOT["y1"])]
boolean(base, solid("_tb_slot", [(x, y, ZT - SLOT["depth"]) for x, y in sl], [(x, y, ZT + 2) for x, y in sl]))
base.data.transform(Matrix.Translation(-LOC)); base.location = LOC
NAVY = (0.011, 0.023, 0.112, 1.0); base.color = NAVY                          # navy #1B2A5E (NB reference)
m = bpy.data.materials.get("NP_Base_navy") or bpy.data.materials.new("NP_Base_navy"); m.diffuse_color = NAVY; base.data.materials.append(m)
b = bmesh.new(); b.from_mesh(base.data); nm = sum(1 for e in b.edges if not e.is_manifold); vol = b.calc_volume(); b.free()
print(f"PART NP_Base: faces {len(base.data.polygons)} nonmanifold {nm} vol {vol:.0f} dims {tuple(round(d, 1) for d in base.dimensions)}")
print("pocket centre", tuple(round(v, 2) for v in C), "face len", round(H, 2), "plinth", [tuple(round(v, 1) for v in p) for p in pl])
print("BASE DONE")
