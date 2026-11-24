# Copy arm from imported reference snoopy(10) (ExampleSTL/snoopy(10).stl; faces -x, arm on its -y side, y_ref centre 159).
# 1 intersect ref with box round arm lobe (x 44..80, y 116..ROOTY, z 20..ZTOP) -> 2 extrude flat inner cut face +y ROOT mm
# 3 voxel remesh VOX + Taubin smooth TAUB it (kills facets) -> 4 map to body: rot z (ref -x front -> -y), scale S,
# tilt TILT deg (paw out, follow body side), top at ZTOP_B, y centre YC, ref torso plane ROOTY -> body side minus SINK. Mirror -> ArmL/ArmR.
import bpy, bmesh, numpy as np, math
from mathutils import Matrix, Vector
ref = bpy.data.objects["snoopy(10)"]
src = bmesh.from_edit_mesh(ref.data) if ref.mode == 'EDIT' else None
me = bpy.data.meshes.new("_armsrc")
if src: src.to_mesh(me)
else: me = ref.data.copy()
a = bpy.data.objects.new("_armsrc", me); bpy.context.scene.collection.objects.link(a); a.matrix_world = ref.matrix_world.copy()
bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
# apply transform (ref has y offset)
me.transform(a.matrix_world); a.matrix_world = Matrix.Identity(4)
# box cutter
bx = bpy.data.meshes.new("_armbox"); bm = bmesh.new()
lo = Vector((44, 116, 20)); hi = Vector((80, ROOTY, ZTOP))
bmesh.ops.create_cube(bm, size=1.0); 
for v in bm.verts: v.co = Vector((lo.x if v.co.x < 0 else hi.x, lo.y if v.co.y < 0 else hi.y, lo.z if v.co.z < 0 else hi.z))
bm.to_mesh(bx); bm.free(); b = bpy.data.objects.new("_armbox", bx); bpy.context.scene.collection.objects.link(b)
mod = a.modifiers.new("i", 'BOOLEAN'); mod.operation = 'INTERSECT'; mod.object = b; mod.solver = 'EXACT'
dg = bpy.context.evaluated_depsgraph_get(); ev = a.evaluated_get(dg); m2 = bpy.data.meshes.new_from_object(ev)
a.modifiers.clear(); old = a.data; a.data = m2; bpy.data.meshes.remove(old); bpy.data.objects.remove(b); bpy.data.meshes.remove(bx)
print("cut verts", len(m2.vertices))
# extrude inner flat face (y == ROOTY) by ROOT mm
bm = bmesh.new(); bm.from_mesh(m2)
fs = [f for f in bm.faces if abs(f.calc_center_median().y - ROOTY) < 0.05 and abs(f.normal.y) > 0.99]
r = bmesh.ops.extrude_face_region(bm, geom=fs); vs = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
for v in vs: v.co.y += ROOT
bmesh.ops.delete(bm, geom=fs, context='FACES')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m2); bm.free()
# voxel remesh + Taubin
a.data.remesh_voxel_size = VOX; bpy.context.view_layer.objects.active = a
with bpy.context.temp_override(object=a, active_object=a): bpy.ops.object.voxel_remesh()
m2 = a.data; n = len(m2.vertices); co = np.empty(n * 3); m2.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ed = np.empty(len(m2.edges) * 2, dtype=np.int64); m2.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2); deg = np.bincount(ed.ravel(), minlength=n).astype(float)
def lap(c):
    s = np.zeros_like(c); np.add.at(s, ed[:, 0], c[ed[:, 1]]); np.add.at(s, ed[:, 1], c[ed[:, 0]]); return s / deg[:, None] - c
c0 = co.copy()
for _ in range(globals().get("LAPS", 0)): co += 0.6 * lap(co)  # plain Laplacian (kills facet ridges, shrinks)
if globals().get("LAPS", 0):  # restore volume: push out along vertex normals by mean shrink
    m2.vertices.foreach_set("co", c0.ravel()); m2.update(); nr = np.empty(n * 3); m2.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
    sh = ((c0 - co) * nr).sum(1).mean(); co += nr * sh; print("lap shrink", round(sh, 3))
for _ in range(TAUB): co += 0.5 * lap(co); co -= 0.53 * lap(co)
m2.vertices.foreach_set("co", co.ravel()); m2.update(); print("arm src verts", n)
# drop small loose islands (voxel leftovers)
bm = bmesh.new(); bm.from_mesh(m2); bm.verts.ensure_lookup_table(); seen = set(); isl = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        u = st.pop(); comp.append(u)
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in seen: seen.add(w.index); st.append(w)
    isl.append(comp)
isl.sort(key=len, reverse=True); print("islands", [len(i) for i in isl[:5]])
bmesh.ops.delete(bm, geom=[v for i in isl[1:] for v in i], context='VERTS'); bm.to_mesh(m2); bm.free()
# body outer height field B(y,z)=max |x| (left half) for conforming placement
bco = np.empty(len(bpy.data.objects["Remix"].data.vertices) * 3); bpy.data.objects["Remix"].data.vertices.foreach_get("co", bco); bco = bco.reshape(-1, 3)
HB = 0.5; GY = np.arange(-40, 40.01, HB); GZ = np.arange(15, 88.01, HB); Bf = np.full((len(GY), len(GZ)), np.nan)
lb = bco[bco[:, 0] < 0]; iy_ = np.round((lb[:, 1] - GY[0]) / HB).astype(int); iz_ = np.round((lb[:, 2] - GZ[0]) / HB).astype(int)
okb = (iy_ >= 0) & (iy_ < len(GY)) & (iz_ >= 0) & (iz_ < len(GZ)); Bm = np.full(Bf.shape, -1.0); np.maximum.at(Bm, (iy_[okb], iz_[okb]), -lb[okb, 0])
Bf = np.where(Bm > 0, Bm, np.nan)
for _ in range(200):
    mk = np.isnan(Bf)
    if not mk.any(): break
    P = np.pad(Bf, 1, constant_values=np.nan); Bf[mk] = np.nanmean(np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]), 0)[mk]
for _ in range(12):  # blur body field (bin-max noise would transfer to arm)
    P = np.pad(Bf, 1, mode="edge"); Bf = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 4 * Bf) / 8
def Bat(yy, zz):
    gy = np.clip((yy - GY[0]) / HB, 0, len(GY) - 1.001); gz = np.clip((zz - GZ[0]) / HB, 0, len(GZ) - 1.001); i0 = gy.astype(int); j0 = gz.astype(int); fy = gy - i0; fz = gz - j0
    return Bf[i0, j0] * (1 - fy) * (1 - fz) + Bf[i0 + 1, j0] * fy * (1 - fz) + Bf[i0, j0 + 1] * (1 - fy) * fz + Bf[i0 + 1, j0 + 1] * fy * fz
# map to body (+x side first): ref (x,y,z) -> local: X = -(y - ROOTY) [outward +], Y = x - XC, Z = z - ZTOPR ; scale, tilt about Y, place
XC = 62.0; ZTOPR = ZTOP
def build(name, side):
    mm = m2.copy(); c = np.empty(len(mm.vertices) * 3); mm.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    L = np.stack([-(c[:, 1] - ROOTY), c[:, 0] - XC, c[:, 2] - ZTOPR], 1) * S
    if globals().get("CONFORM", 0):  # wrap onto body: outward offset from body surface at (y,z)
        Yw = L[:, 1] + YC; Zw = L[:, 2] + ZTOP_B; W = np.stack([side * (Bat(Yw, Zw) - SINK + L[:, 0]), Yw, Zw], 1)
    else:
        t = math.radians(TILT); X = L[:, 0] * math.cos(t) - L[:, 2] * math.sin(t); Z = L[:, 0] * math.sin(t) + L[:, 2] * math.cos(t)
        W = np.stack([side * (X + XB - SINK), L[:, 1] + YC, Z + ZTOP_B], 1)
    mm.vertices.foreach_set("co", W.ravel())
    if side < 0: mm.flip_normals()
    mm.update(); ob = bpy.data.objects.get(name)
    if ob: old = ob.data; ob.data = mm; bpy.data.meshes.remove(old)
    else: ob = bpy.data.objects.new(name, mm); bpy.context.scene.collection.objects.link(ob)
    ob.color = (0.85, 0.85, 0.85, 1); return ob, W
obL, WL = build("ArmL", -1); obR, WR = build("ArmR", 1)
bpy.data.objects.remove(a); 
print("ArmL bb", WL.min(0).round(1), WL.max(0).round(1))
