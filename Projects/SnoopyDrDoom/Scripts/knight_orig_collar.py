# Silver collar (inner ring round neck) off Original_DogKnight. Params knight_collar_cut.json.
# Cutter C = prism: wall at ring outer wall r_wall(theta) + pad (about neck centre), flat bottom = plane parallel to neck cap
# plane (knight_neck_seam.json loop fit), depth below it; top flat z = zt (above ring top 97.86, below head, no verts in between).
# Piece = Original ∩ C -> islands: collar (holds lower neck cap) + neck stub of head (holds upper neck cap).
# Body = (Original - C) ∪ stub, so head stays whole. Globals: APPLY (False = temp objects), NV0.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']; assert O.mode == 'OBJECT', O.mode
assert len(O.data.vertices) == NV0, len(O.data.vertices)
SD = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
Mw = O.matrix_world; Mi = Mw.inverted()
cx, cy = J['centre']; D = J['depth_below_neck_cap']; zt = J['zt']
def zbot(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2] - D / ln[2]

def cutter(name):
    bm = bmesh.new(); B, T = [], []
    for th, r in zip(J['theta_deg'], J['r_wall']):
        t = np.radians(th); x, y = cx + (r + J['pad']) * np.cos(t), cy + (r + J['pad']) * np.sin(t)
        B.append(bm.verts.new((x, y, zbot(x, y)))); T.append(bm.verts.new((x, y, zt)))
    n = len(B)
    cb = bm.verts.new((cx, cy, zbot(cx, cy))); ct = bm.verts.new((cx, cy, zt))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((B[i], B[j], T[j], T[i])); bm.faces.new((T[i], T[j], ct)); bm.faces.new((B[j], B[i], cb))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def dup(src, name):
    o = bpy.data.objects.new(name, src.data.copy()); o.matrix_world = src.matrix_world
    bpy.context.scene.collection.objects.link(o); return o

def boolean_m(o, cut, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)

def islands(me):
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); comps = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        comps.append(comp)
    return bm, comps

def bad(me):
    bm = bmesh.new(); bm.from_mesh(me); k = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    k2 = sum(1 for v in bm.verts if not v.is_manifold); bm.free(); return k, k2

def keep_faces(o, faces_keep_idx, name):
    me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    keep = set(faces_keep_idx)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    bm.to_mesh(me); bm.free(); n = bpy.data.objects.new(name, me); n.matrix_world = o.matrix_world
    bpy.context.scene.collection.objects.link(n); return n

C = cutter('_CollarCutter')
C.matrix_world = Mw; C.data.transform(Mi); C.data.update()   # cutter verts were world coords -> local
# piece
P = dup(O, '_CollarRaw'); boolean_m(P, C, 'INTERSECT')
bm, comps = islands(P.data)
lowc = Vector(tuple(Mi @ Vector(tuple(lc))))
info = []
for comp in comps:
    cz = np.mean([(Mw @ f.calc_center_median()).z for f in comp]); info.append((len(comp), round(cz, 2), [f.index for f in comp]))
info.sort(key=lambda t: -t[0]); print('islands', [(a, b) for a, b, _ in info])
bm.free()
# collar = biggest island whose mean z is below the neck seam centre + 0.5? decide by vert z range: stub lies above caps
coll_i = [i for i in info if i[1] < lc[2] + 0.2]; stub_i = [i for i in info if i[1] >= lc[2] + 0.2]
assert len(coll_i) >= 1 and len(stub_i) >= 1, info
collar = keep_faces(P, coll_i[0][2], '_Collar'); stub = keep_faces(P, stub_i[0][2], '_Stub')
print('dropped islands', [(a, b) for a, b, _ in coll_i[1:] + stub_i[1:]])
# body
B = dup(O, '_BodyTest'); boolean_m(B, C, 'DIFFERENCE'); nb1 = len(B.data.vertices)
boolean_m(B, stub, 'UNION')
bmB, compsB = islands(B.data); print('body islands', sorted([len(c) for c in compsB], reverse=True)[:5]); bmB.free()
for o in (collar, stub, B): print(o.name, len(o.data.vertices), 'bad/nonmanifold', bad(o.data))
# flat faces left at zt inside body (should be none if union fused)
zl = [(Mw @ v.co).z for v in B.data.vertices]; print('body verts at zt', sum(1 for z in zl if abs(z - zt) < 1e-3))
dims = [round(x, 2) for x in collar.dimensions]; print('collar dims', dims)
if APPLY:
    assert bad(collar.data) == (0, 0) and bad(B.data) == (0, 0)
    assert len(bpy.data.objects['Original_DogKnight'].data.vertices) == NV0
    old = O.data; O.data = B.data; assert O.data == B.data
    bpy.data.objects.remove(B); bpy.data.meshes.remove(old)
    collar.name = 'Clean_Collar'; collar.data.name = 'Clean_Collar'
    for cl in collar.users_collection: cl.objects.unlink(collar)
    bpy.data.collections['RefOriginal'].objects.link(collar)
    for o in (P, stub, C):
        me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bpy.ops.wm.save_mainfile()
    print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices), len(bpy.data.objects['Clean_Collar'].data.vertices))
