# Clean wall around medal top: solid ring sectors r 8 up to band ledge, unioned on the last manifold Knight_Work.
# Covers ragged strips + the holes the user cut in them. Left top curve = fit to user's ledge picks, right = Ref band underside.
# Run in background on saved blend: globals OUT (npz path). Result goes to live Knight_Work by knight_band_ring_apply.py.
import bpy, bmesh, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P_ = json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_band_restore.json"))['L']
RG = P_['ring']; PK = json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_cut_picks.json"))
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u)
R = 8.0; sc = bpy.context.scene
K = bpy.data.objects['Knight_Work']; Rf = bpy.data.objects['Ref_DogKnight']; ML = bpy.data.objects['Medal_L']
assert len(K.data.vertices) == RG['expect_verts'], ('saved Knight_Work differs', len(K.data.vertices))

def arc_of(P):
    q = np.array(P) - c; return 8.0 * np.arctan2(q @ v, q @ u), np.hypot(q @ u, q @ v), q @ n

def sector(name, a0, a1, r_out, tfun, tlow=-4.45, step=0.1):
    As = np.arange(a0, a1 + step, step); bm = bmesh.new(); G = {}
    for i, a in enumerate(As):
        th = a / 8.0; dr = np.array([math.cos(th), math.sin(th)]); tt = float(tfun(a))
        for j, (r, t) in enumerate(((R, tlow), (R, tt), (r_out, tt), (r_out, tlow))):
            G[i, j] = bm.verts.new(c + r * dr[0] * u + r * dr[1] * v + t * n)
    for i in range(len(As) - 1):
        for j in range(4):
            k = (j + 1) % 4; bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, k], G[i, k]))
    bm.faces.new([G[0, j] for j in range(4)][::-1]); bm.faces.new([G[len(As) - 1, j] for j in range(4)])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

def boolean(a, b, op):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'
    me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    a.modifiers.clear(); old = a.data; a.data = me; bpy.data.meshes.remove(old); return len(me.polygons)

# left: fit to ledge picks
pk = np.array(PK['hood_ledge_L']); ar, rr, tt = arc_of(pk)
keep = rr > 8.15
cf = np.polyfit(ar[keep], tt[keep], 3); res = tt[keep] - np.polyval(cf, ar[keep])
print('left fit rms', float(res.std()), 'arc', float(ar.min()), float(ar.max()), 't', float(tt.min()), float(tt.max()))
sm = lambda x: x * x * (3 - 2 * x)
def tl(a):
    t0 = np.polyval(cf, np.clip(a, ar.min(), ar.max())) + RG['lift']; e = RG['left'][1]
    return t0 + (-4.3 - t0) * sm(min(1.0, max(0.0, (a - (e - 1.0)) / 1.0)))

# right: smooth height, ramps to floor at low-arc end
def tr(a):
    r0, r1 = RG['right']; t0 = RG['rt'][0] + (RG['rt'][1] - RG['rt'][0]) * (a - r0) / (r1 - r0)
    return t0 + (-4.3 - t0) * sm(min(1.0, max(0.0, ((r0 + 1.2) - a) / 1.2)))

kw = K.data.copy(); kw.transform(K.matrix_world); kob = bpy.data.objects.new('_kw', kw); sc.collection.objects.link(kob)
s1 = sector('_s1', RG['left'][0], RG['left'][1], RG['r_out'], tl); print('union L', boolean(kob, s1, 'UNION')); bpy.data.objects.remove(s1)
s2 = sector('_s2', RG['right'][0], RG['right'][1], RG['r_out_r'], tr); print('union R', boolean(kob, s2, 'UNION')); bpy.data.objects.remove(s2)
bm = bmesh.new(); bm.from_mesh(kob.data)
bad = sum(1 for e in bm.edges if len(e.link_faces) != 2); print('non manifold', bad, 'verts', len(bm.verts)); bm.free()
assert bad == 0
kob.name = '_band_test'
if globals().get('OUT'):
    me = kob.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V)
    me.calc_loop_triangles(); F = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', F)
    np.savez(OUT, V=V.reshape(-1, 3), F=F.reshape(-1, 3))
