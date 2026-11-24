# SUPERSEDED by knight_medal_key.py + knight_medal_rebuild.py (one square key). Kept for history.
# Medals: back cut truly flat (was a dished lens), sunk into seat recess, blind back holes + separate dowels. Rebuilds from Medal_R_prepeg.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
def frame(n):
    n = np.array(n, float); n /= np.linalg.norm(n)
    a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); b = b if b[2] > 0 else -b
    return a, b, n
CR, CL = np.array([14.72, -15.80, 85.93]), np.array([-17.77, -6.9, 82.33])
aR, bR, nR = frame((-0.1238, -0.8982, 0.4218)); aL, bL, nL = frame((-0.3821, -0.8183, 0.4293))
CUT_T, SHIFT, MEDAL_D = -1.0, -3.2, 1.2     # back plane in original medal frame, sink along axis, hole depth
FLOOR = CUT_T + SHIFT                        # -4.2, same as seat floor
DOWEL_T0, DOWEL_T1 = FLOOR - 3.2, FLOOR + 1.0  # 4.2 long, 0.2 end gap both ends
PAIRS = [(1.8, 2.4, 3.0, 3.3, '1'), (1.8, -2.4, 2.4, 2.7, '2')]  # u v dowel_dia hole_dia tag
def along(n):
    return Vector(n.tolist()).to_track_quat('Z', 'Y').to_matrix().to_4x4()
def boolean_out(ob, cutter_bm):
    pm = bpy.data.meshes.new('_cut'); cutter_bm.to_mesh(pm); cutter_bm.free()
    po = bpy.data.objects.new('_cut', pm); bpy.context.scene.collection.objects.link(po)
    mod = ob.modifiers.new('b', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = po; mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    res = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data; ob.data = res
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(po, do_unlink=True); bpy.data.meshes.remove(pm)
def dowel(name, base, n, dia, cname):
    o_ = bpy.data.objects.get(name)
    if o_: bpy.data.objects.remove(o_, do_unlink=True)
    r, ch, L = dia / 2, 0.3, DOWEL_T1 - DOWEL_T0
    bm = bmesh.new()
    rings = [(0, r - ch), (ch, r), (L - ch, r), (L, r - ch)]
    m = 32; R_ = []
    for z, rr in rings:
        R_.append([bm.verts.new((rr * math.cos(i * 2 * math.pi / m), rr * math.sin(i * 2 * math.pi / m), z)) for i in range(m)])
    for k in range(3):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((R_[k][i], R_[k][j], R_[k + 1][j], R_[k + 1][i]))
    bm.faces.new(R_[3]); bm.faces.new(list(reversed(R_[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    M = Matrix.Translation(Vector((base + DOWEL_T0 * n).tolist())) @ along(n)
    me.transform(M)
    ob = bpy.data.objects.new(name, me)
    cname.objects.link(ob); ob.color = bpy.data.objects['Medal_R'].color
    return ob
src = bpy.data.objects['Medal_R_prepeg']
parts = bpy.data.objects['Medal_R'].users_collection[0]
for side, ob, Cn, ax, bx, nx, s in (('R', bpy.data.objects['Medal_R'], CR, aR, bR, nR, 1.0), ('L', bpy.data.objects['Medal_L'], CL, aL, bL, nL, -1.0)):
    me = src.data.copy()
    if side == 'L':
        FR = np.c_[np.cross(bR, nR), bR, nR]; FL = np.c_[np.cross(bL, nL), bL, nL]; Rot = FL @ FR.T
        M = np.eye(4); M[:3, :3] = Rot; M[:3, 3] = CL - Rot @ CR
        me.transform(Matrix(M.tolist()))
    old = ob.data; ob.data = me; me.name = ob.name; bpy.data.meshes.remove(old)
    bm = bmesh.new()
    # box below the back plane, pockets into the back. Cut in place, sink after.
    Qb = Matrix.Translation(Vector((Cn + (CUT_T - 12) * nx).tolist())) @ along(nx) @ Matrix.Scale(12, 4)  # top face on the back plane
    bmesh.ops.create_cube(bm, size=2.0, matrix=Qb)
    boolean_out(ob, bm)    # separate steps: overlapping cutters in one mesh leave the holes uncut
    bm = bmesh.new()
    for (u, v, dd, hd, tag) in PAIRS:
        base = Cn + s * u * ax + v * bx
        Q = Matrix.Translation(Vector((base + (CUT_T + (MEDAL_D - 0.5) / 2) * nx).tolist())) @ along(nx)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=48, radius1=hd / 2, radius2=hd / 2, depth=MEDAL_D + 0.5, matrix=Q)
        dowel(f'Dowel_Medal_{side}{tag}', base, nx, dd, parts)
    boolean_out(ob, bm)
    ob.data.name = ob.name
    ob.data.transform(Matrix.Translation(Vector((SHIFT * nx).tolist())))
    ob.hide_set(False); ob.hide_viewport = False; ob.hide_render = False
    chk = bmesh.new(); chk.from_mesh(ob.data)
    print(ob.name, 'faces', len(chk.faces), 'nonmanifold', sum(not e.is_manifold for e in chk.edges), 'open', sum(e.is_boundary for e in chk.edges)); chk.free()
print([(x.name, x.hide_get()) for x in bpy.data.objects if x.name.startswith(('Medal', 'Dowel'))])
