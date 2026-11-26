# Buckle (frame + pin) -> gold part Buckle. Prism masks along frame normal, flat back at w BACK.
# Belt gets a groove 0.1 oversize; belt band inside the window stays as locator. Params knight_buckle.json.
import bpy, bmesh, json
from mathutils import Vector, Matrix
import math
D = json.load(open("G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_buckle.json"))
c0, u, v, n = [Vector(D[k]) for k in ('c0', 'u', 'v', 'n')]
BACK = -2.9; TOP = 7.0; GAP = .1; sc = bpy.context.scene
assert 'DoomSnoopy' in bpy.data.filepath
if bpy.context.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
B = bpy.data.objects['Belt']
k = bpy.data.objects.get('Belt_prebuckle')
if k:
    B.data = k.data.copy()
else:
    k = bpy.data.objects.new('Belt_prebuckle', B.data.copy()); B.users_collection[0].objects.link(k); k.hide_set(True); k.hide_render = True
assert len(B.data.vertices) == 45943


def prism(name, P, off, w0):
    Q = []; N = len(P)
    cx = sum(p[0] for p in P) / N; cy = sum(p[1] for p in P) / N
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % N]; t = Vector((b[0] - a[0], b[1] - a[1])).normalized(); m = Vector((t.y, -t.x))
        if m.dot(Vector((p[0] - cx, p[1] - cy))) < 0:
            m = -m
        Q.append((p[0] + m.x * off, p[1] + m.y * off))
    bm = bmesh.new(); W = lambda a, b, w: c0 + u * a + v * b + n * w
    L = [bm.verts.new(W(a, b, w0)) for a, b in Q]; H = [bm.verts.new(W(a, b, TOP)) for a, b in Q]
    for i in range(N):
        j = (i + 1) % N; bm.faces.new((L[i], L[j], H[j], H[i]))
    bm.faces.new(L); bm.faces.new(H); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def bo(o, op, cu):
    bpy.context.view_layer.update()
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
    o.modifiers.remove(m); o.data = me


def mask(name, g, w0):
    o = prism(name, D['outer'], g, w0); w = prism('_win', D['window'], -g, w0 - 1); p = prism('_pin', D['pin'], g, w0 - 2)
    bo(w, 'DIFFERENCE', p); bo(o, 'DIFFERENCE', w)
    for x in (w, p):
        bpy.data.objects.remove(x, do_unlink=True)
    return o


m0 = mask('_bm0', 0, BACK); m1 = mask('_bm1', GAP, BACK - GAP)
x = bpy.data.objects.get('Buckle')
if x:
    bpy.data.objects.remove(x, do_unlink=True)
bk = bpy.data.objects.new('Buckle', B.data.copy()); bpy.data.collections['Parts'].objects.link(bk); bk.color = (.85, .65, .1, 1)
bo(bk, 'INTERSECT', m0); bo(B, 'DIFFERENCE', m1)
for x in (m0, m1):
    bpy.data.objects.remove(x, do_unlink=True)


def isl(o):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); gr = []
    for w in bm.verts:
        if w in seen:
            continue
        q = [w]; seen.add(w); g = [w]
        while q:
            a = q.pop()
            for e in a.link_edges:
                y = e.other_vert(a)
                if y not in seen:
                    seen.add(y); q.append(y); g.append(y)
        gr.append(g)
    gr.sort(key=len, reverse=True)
    P = [(p.co - c0) for p in gr[0]]
    print(o.name, 'islands', [len(g) for g in gr[:6]], 'nm', sum(not e.is_manifold for e in bm.edges), 'a', round(min(p.dot(u) for p in P), 2), round(max(p.dot(u) for p in P), 2),
          'b', round(min(p.dot(v) for p in P), 2), round(max(p.dot(v) for p in P), 2), 'w', round(min(p.dot(n) for p in P), 2), round(max(p.dot(n) for p in P), 2))
    for g in gr[1:]:
        bmesh.ops.delete(bm, geom=g, context='VERTS')
    me = bpy.data.meshes.new(o.name); bm.to_mesh(me); bm.free(); o.data = me


isl(bk); isl(B)
# smooth dents where window groove ran into the pin (surface only)
bm = bmesh.new(); bm.from_mesh(bk.data); sel = []
for q in bm.verts:
    p = q.co - c0; a_, b_, w_ = p.dot(u), p.dot(v), p.dot(n)
    if -5.5 < a_ < -3.5 and .35 < abs(b_) < 1.28 and w_ > -1.5:
        sel.append(q)
print('pin smooth', len(sel))
for _ in range(30):
    bmesh.ops.smooth_vert(bm, verts=sel, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(bk.data); bm.free()
# small separate dowel: pin back + belt
dw = D['dowel']; cen = c0 + u * dw['a'] + v * dw['b']; seg = 32
R = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); w_lo, w_hi = -5.2, -1.5


def cyl(name, r, z0, z1, ch=0):
    bm = bmesh.new()
    prof = [(r, z0), (r, z1)] if not ch else [(r - ch, z0), (r, z0 + ch), (r, z1 - ch), (r - ch, z1)]
    Rg = [[bm.verts.new((rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)] for rr, z in prof]
    for j in range(len(prof) - 1):
        for i in range(seg):
            k_ = (i + 1) % seg; bm.faces.new((Rg[j][i], Rg[j][k_], Rg[j + 1][k_], Rg[j + 1][i]))
    bm.faces.new(Rg[0][::-1]); bm.faces.new(Rg[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(cen) @ R)
    return me


me = cyl('_h', dw['dia'] / 2 + .15, w_lo, w_hi); h = bpy.data.objects.new('_h', me); sc.collection.objects.link(h)
bo(bk, 'DIFFERENCE', h); bo(B, 'DIFFERENCE', h); bpy.data.objects.remove(h, do_unlink=True)
x = bpy.data.objects.get('Dowel_Buckle')
if x:
    bpy.data.objects.remove(x, do_unlink=True)
d_ = bpy.data.objects.new('Dowel_Buckle', cyl('Dowel_Buckle', dw['dia'] / 2, w_lo + .15, w_hi - .15, .25))
bpy.data.collections['Parts'].objects.link(d_); d_.color = (.8, .8, .8, 1)
for o in (bk, B):
    bm = bmesh.new(); bm.from_mesh(o.data); print(o.name, len(bm.verts), 'nm', sum(not e.is_manifold for e in bm.edges)); bm.free()
for m_ in list(bpy.data.meshes):
    if m_.users == 0:
        bpy.data.meshes.remove(m_)
