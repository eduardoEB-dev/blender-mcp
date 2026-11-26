# Temp restore for collar recut: _Restored = Original ∪ Clean_Collar, collar cut faces pushed 0.05 mm into body first
# (wall verts radially out, bottom verts down along neck-cap normal) so union overlaps instead of touching.
# Dumps _Restored (world) to OUT npz. Does not touch Original / Clean_Collar. Globals: NV0, NC0, OUT.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Clean_Collar']
assert O.mode == 'OBJECT' and K.mode == 'OBJECT'
assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0, (len(O.data.vertices), len(K.data.vertices))
SD = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
cx, cy = J['centre']; th = np.array(J['theta_deg']); rw = np.array(J['r_wall']) + J['pad']; D = J['depth_below_neck_cap']
def zb(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2] - D / ln[2]
for n in ('_Restored', '_KPush'):
    o = bpy.data.objects.get(n)
    if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
R = bpy.data.objects.new('_Restored', O.data.copy()); R.matrix_world = O.matrix_world; bpy.context.scene.collection.objects.link(R)
Kp = bpy.data.objects.new('_KPush', K.data.copy()); Kp.matrix_world = K.matrix_world; bpy.context.scene.collection.objects.link(Kp)
M = Kp.matrix_world; Mi = M.inverted(); nw = nb = 0
for v in Kp.data.vertices:
    w = M @ v.co; a = np.degrees(np.arctan2(w.y - cy, w.x - cx)); r = np.hypot(w.x - cx, w.y - cy)
    rc = np.interp(a, th, rw, period=360); d = Vector((0, 0, 0))
    if abs(r - rc) < 3e-3: d += Vector(((w.x - cx) / r, (w.y - cy) / r, 0)) * 0.05; nw += 1
    if abs(w.z - zb(w.x, w.y)) < 3e-3: d += Vector(tuple(-ln * 0.05)); nb += 1
    if d.length: v.co = Mi @ (w + d)
Kp.data.update(); print('pushed wall', nw, 'bottom', nb)
m = R.modifiers.new('b', 'BOOLEAN'); m.operation = 'UNION'; m.object = Kp; m.solver = 'MANIFOLD'
bpy.context.view_layer.objects.active = R; bpy.ops.object.modifier_apply(modifier=m.name)
bm = bmesh.new(); bm.from_mesh(R.data)
print('restored verts', len(R.data.vertices), 'bad', sum(1 for e in bm.edges if len(e.link_faces) != 2), 'nmv', sum(1 for v in bm.verts if not v.is_manifold)); bm.free()
Mr = R.matrix_world
V = np.array([tuple(Mr @ v.co) for v in R.data.vertices])
F = np.array([[p.vertices[0], p.vertices[i], p.vertices[i + 1]] for p in R.data.polygons for i in range(1, len(p.vertices) - 1)])
np.savez(OUT, V=V, F=F); R.hide_set(True); Kp.hide_set(True); R.hide_render = Kp.hide_render = True
print('dumped', OUT)
