# Medals rebuilt from Medal_R_prepeg: flat back, sunk, one 4 x 4 square pocket 1.0 deep, GlueKey_Medal_R/L 3.7 x 3.7 x 4.2 replaces Dowel_Medal_*.
# Same key position as knight_medal_key.py. Cut in place, sink after.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
def frame(n):
    n = np.array(n, float); n /= np.linalg.norm(n)
    a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); b = b if b[2] > 0 else -b
    return a, b, n
CR, CL = np.array([14.72, -15.80, 85.93]), np.array([-17.77, -6.9, 82.33])
aR, bR, nR = frame((-0.1238, -0.8982, 0.4218)); aL, bL, nL = frame((-0.3821, -0.8183, 0.4293))
CUT_T, SHIFT, DEPTH = -1.0, -3.2, 1.0
FLOOR = CUT_T + SHIFT
KEY_U, KEY_V, POCKET, KEY, KEY_T0, KEY_T1 = 1.0, 2.4, 4.0, 3.7, FLOOR - 3.3, FLOOR + 0.9
def rot(a, b, n, c):
    R = Matrix(np.c_[a, b, n].tolist()).to_4x4(); R.translation = Vector(c.tolist()); return R
def boolean_out(ob, cutter_bm):
    pm = bpy.data.meshes.new('_cut'); cutter_bm.to_mesh(pm); cutter_bm.free()
    po = bpy.data.objects.new('_cut', pm); bpy.context.scene.collection.objects.link(po)
    mod = ob.modifiers.new('b', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = po; mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    res = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = res; bpy.data.meshes.remove(old)
    bpy.data.objects.remove(po, do_unlink=True); bpy.data.meshes.remove(pm)
src = bpy.data.objects['Medal_R_prepeg']; parts = bpy.data.objects['Medal_R'].users_collection[0]; col = bpy.data.objects['Medal_R'].color
for side, ob, Cn, ax, bx, nx, s in (('R', bpy.data.objects['Medal_R'], CR, aR, bR, nR, 1.0), ('L', bpy.data.objects['Medal_L'], CL, aL, bL, nL, -1.0)):
    me = src.data.copy()
    if side == 'L':
        FR = np.c_[np.cross(bR, nR), bR, nR]; FL = np.c_[np.cross(bL, nL), bL, nL]; Rot = FL @ FR.T
        M = np.eye(4); M[:3, :3] = Rot; M[:3, 3] = CL - Rot @ CR
        me.transform(Matrix(M.tolist()))
    old = ob.data; ob.data = me; me.name = ob.name; bpy.data.meshes.remove(old)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=rot(ax, bx, nx, Cn + (CUT_T - 12) * nx) @ Matrix.Diagonal((24, 24, 24, 1)))
    boolean_out(ob, bm)
    base = Cn + s * KEY_U * ax + KEY_V * bx
    bm = bmesh.new()
    h = DEPTH + 0.5
    bmesh.ops.create_cube(bm, size=1.0, matrix=rot(ax, bx, nx, base + (CUT_T + DEPTH - h / 2) * nx) @ Matrix.Diagonal((POCKET, POCKET, h, 1)))
    boolean_out(ob, bm)
    ob.data.name = ob.name
    ob.data.transform(Matrix.Translation(Vector((SHIFT * nx).tolist())))
    ob.hide_set(False); ob.hide_viewport = False; ob.hide_render = False
    for t in '12':
        o_ = bpy.data.objects.get(f'Dowel_Medal_{side}{t}')
        if o_: bpy.data.objects.remove(o_, do_unlink=True)
    nm = f'GlueKey_Medal_{side}'
    o_ = bpy.data.objects.get(nm)
    if o_: bpy.data.objects.remove(o_, do_unlink=True)
    bk = bmesh.new()
    bmesh.ops.create_cube(bk, size=1.0, matrix=rot(ax, bx, nx, base + (KEY_T0 + KEY_T1) / 2 * nx) @ Matrix.Diagonal((KEY, KEY, KEY_T1 - KEY_T0, 1)))
    km = bpy.data.meshes.new(nm); bk.to_mesh(km); bk.free()
    ko = bpy.data.objects.new(nm, km); parts.objects.link(ko); ko.color = col
    chk = bmesh.new(); chk.from_mesh(ob.data)
    print(ob.name, 'faces', len(chk.faces), 'open', sum(e.is_boundary for e in chk.edges), 'nonman', sum(not e.is_manifold for e in chk.edges)); chk.free()
