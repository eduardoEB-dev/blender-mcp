# Medal_L: rigid (not mirrored) copy of Medal_R_prepeg at left seat + pegs on chest side, matching seat holes.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
def frame(n):
    n = np.array(n, float); n /= np.linalg.norm(n)
    a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); b = b if b[2] > 0 else -b
    return a, b, n
CR, CL = np.array([14.72, -15.80, 85.93]), np.array([-17.77, -6.9, 82.33])
aR, bR, nR = frame((-0.1238, -0.8982, 0.4218)); aL, bL, nL = frame((-0.3821, -0.8183, 0.4293))
FR = np.c_[np.cross(bR, nR), bR, nR]; FL = np.c_[np.cross(bL, nL), bL, nL]
Rot = FL @ FR.T
src = bpy.data.objects['Medal_R_prepeg']
assert bpy.data.objects.get('Medal_L') is None
me = src.data.copy(); me.name = 'Medal_L'
M = np.eye(4); M[:3, :3] = Rot; M[:3, 3] = CL - Rot @ CR
me.transform(Matrix(M.tolist()))
m = bpy.data.objects.new('Medal_L', me)
for c in bpy.data.objects['Medal_R'].users_collection: c.objects.link(m)
m.color = bpy.data.objects['Medal_R'].color
bm = bmesh.new()
for (u, v, dia) in [(3.5, 4.0, 3.0), (3.5, -4.0, 2.4)]:
    mid = CL - u * aL + v * bL + (-4.2) * nL          # chest side is -a on the left
    Q = Matrix.Translation(Vector(mid.tolist())) @ Vector(nL.tolist()).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=dia / 2, radius2=dia / 2, depth=3.6, matrix=Q)
pm = bpy.data.meshes.new('_pegs'); bm.to_mesh(pm); bm.free()
po = bpy.data.objects.new('_pegs', pm); bpy.context.scene.collection.objects.link(po)
was_edit = bpy.context.mode == 'EDIT_MESH'; act = bpy.context.view_layer.objects.active
mod = m.modifiers.new('b', 'BOOLEAN'); mod.operation = 'UNION'; mod.object = po; mod.solver = 'EXACT'
dg = bpy.context.evaluated_depsgraph_get()
res = bpy.data.meshes.new_from_object(m.evaluated_get(dg))
m.modifiers.clear()
m.data = res; res.name = 'Medal_L'
bpy.data.meshes.remove(me)
bpy.data.objects.remove(po, do_unlink=True); bpy.data.meshes.remove(pm)
m.hide_set(True)
bm = bmesh.new(); bm.from_mesh(m.data)
print('Medal_L faces', len(bm.faces), 'nonmanifold', sum(not e.is_manifold for e in bm.edges), 'open', sum(e.is_boundary for e in bm.edges)); bm.free()
