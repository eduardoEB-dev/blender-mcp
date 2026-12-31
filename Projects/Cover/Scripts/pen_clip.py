"""Pen clip on coverBase front wall (opposite hinges). Run: blender -b --factory-startup --python pen_clip.py
Clip axis = X, outside face y=0, opening -Y (pen pushed front->back), prints flat (A1 mini)."""
import bpy, bmesh, math, os
from mathutils import Vector
P = r"G:\Blender\blender-mcp\Projects\Cover"
PEN_D = 8.0          # pen 8 mm (0.31")
BORE_R = PEN_D / 2   # 8.0 bore -> snug
OPEN_W = 6.8         # snap opening (0.85 D)
WALL = 1.45          # ring thickness
LEN = 40.0
X0 = 129.6 / 2       # centered
PLATE_T, PLATE_H, GAP = 1.2, 11.0, 0.8
RO = BORE_R + WALL
YC = -(PLATE_T + GAP + RO)
ZC = RO

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=os.path.join(P, "STL", "coverBase.stl"))
base = bpy.context.selected_objects[0]; base.name = "CoverBase"

def prism(name, pts):  # pts in (y,z), extruded along X over clip length
    bm = bmesh.new()
    a = [bm.verts.new((X0 - LEN/2, y, z)) for y, z in pts]
    b = [bm.verts.new((X0 + LEN/2, y, z)) for y, z in pts]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    n = len(pts)
    for i in range(n):
        bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def circ(cy, cz, r, a0, a1, n=64):
    return [(cy + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cz + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]

# ring hull: 45deg flanks to bed + top arc (no overhang > 45)
hull = [(YC - RO, 0.0), *circ(YC, ZC, RO, 225, -45, 96), (YC + RO, 0.0)]  # 45deg tangents meet bed at YC+-RO since ZC=RO
ring = prism("ClipRing", hull)
plate = prism("ClipPlate", [(-PLATE_T, 0), (0.05, 0), (0.05, PLATE_H), (-PLATE_T, PLATE_H)])
foot = prism("ClipFoot", [(YC, 0), (-0.5, 0), (-0.5, 1.0), (YC, 1.0)])
# cutters (longer than clip)
LEN_c = LEN + 2
def cutprism(name, pts):
    global LEN; L = LEN; LEN = LEN_c; o = prism(name, pts); LEN = L; return o
# bore: truncated teardrop (45deg roof + short flat bridge) so ceiling prints w/o sag
CEIL = BORE_R + 0.4
k = BORE_R*math.sqrt(0.5); rise = ZC + CEIL - (ZC + k)
bore_pts = circ(YC, ZC, BORE_R, 135, 405, 96)[:-1]  # 135 -> 45 via bottom
bore_pts += [(YC + k - rise, ZC + CEIL), (YC - k + rise, ZC + CEIL)]
bore = cutprism("Bore", bore_pts)
# opening faces -Y (pen pushed in front->back). Lips at ZC+-hw, 45deg lead-in chamfers both sides
hw = OPEN_W / 2
yi = math.sqrt(BORE_R**2 - hw**2)
L = 8.0
slot = cutprism("Slot", [(YC - yi + 0.6, ZC + hw), (YC - yi, ZC + hw), (YC - yi - L, ZC + hw + L),
                         (YC - yi - L, ZC - hw - L), (YC - yi, ZC - hw), (YC - yi + 0.6, ZC - hw)])
zo = yi
def boolean(t, c, op):
    m = t.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = c; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(c)

clip = ring
for o in (plate, foot): boolean(clip, o, 'UNION')
for o in (bore, slot): boolean(clip, o, 'DIFFERENCE')
clip.name = "PenClip"
# export clip alone check + merged
boolean_keep = base.copy(); boolean_keep.data = base.data.copy(); bpy.context.scene.collection.objects.link(boolean_keep)
boolean_keep.name = "CoverBase_PenClip"
m = boolean_keep.modifiers.new("u", 'BOOLEAN'); m.operation = 'UNION'; m.object = clip; m.solver = 'EXACT'
bpy.context.view_layer.objects.active = boolean_keep; bpy.ops.object.modifier_apply(modifier="u")
base.hide_set(True); clip.hide_set(True); base.hide_render = clip.hide_render = True
bm = bmesh.new(); bm.from_mesh(boolean_keep.data)
nm = [e for e in bm.edges if not e.is_manifold]
print("RESULT nonmanifold", len(nm), "dims", tuple(round(d, 2) for d in boolean_keep.dimensions), "YC", round(YC, 2), "ZC", round(ZC, 2), "open_z", round(zo, 2))
bpy.ops.object.select_all(action='DESELECT'); boolean_keep.select_set(True)
bpy.ops.wm.stl_export(filepath=os.path.join(P, "STL", "coverBase_penclip.stl"), export_selected_objects=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, "Cover.blend"))
