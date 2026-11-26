# Neck cut on Original_DogKnight along the neck/collar crease (knight_neck_seam.json 'loop', world coords, ordered).
# Splits the mesh along the loop and seals both sides with a cap fitted to the loop (rings toward centroid).
# Upper cap (neck side) bows +BULGE into neck, lower cap -BULGE into collar, so caps only touch on the rim.
# Head stays joined to body through the hood until the hood cut. Globals: APPLY (False = temp copy _NeckTest), NV0.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']
assert O.mode == 'OBJECT', O.mode
assert len(O.data.vertices) == NV0, len(O.data.vertices)
J = json.load(open(r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_neck_seam.json"))
BULGE, K = 0.03, 4
Mi = O.matrix_world.inverted()
L = np.array([tuple(Mi @ Vector(p)) for p in J['loop']])
me = O.data.copy()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
co = np.array([tuple(v.co) for v in bm.verts])
idx = []
for p in L:
    i = int(np.argmin(((co - p) ** 2).sum(1))); assert ((co[i] - p) ** 2).sum() ** .5 < 1e-5, 'loop vert moved'; idx.append(i)
vs = [bm.verts[i] for i in idx]
es = []
for a, b in zip(vs, vs[1:] + vs[:1]):
    e = bm.edges.get((a, b)); assert e is not None and len(e.link_faces) == 2; es.append(e)
nb0 = sum(1 for e in bm.edges if len(e.link_faces) != 2); assert nb0 == 0, nb0
bmesh.ops.split_edges(bm, edges=es)
bnd = [e for e in bm.edges if len(e.link_faces) == 1]; assert len(bnd) == 2 * len(es), len(bnd)
# loop plane (local)
cen = L.mean(0); n = np.linalg.svd(L - cen)[2][2]
up_w = np.array(O.matrix_world.to_3x3() @ Vector(n)); n = n if up_w[2] > 0 else -n
nxt = {}; side = {}
for e in bnd:
    f = e.link_faces[0]; lp = next(l for l in f.loops if l.edge == e)
    a, b = lp.vert, lp.link_loop_next.vert
    nxt[b] = a                                   # cap runs b -> a
    side[b] = np.dot(np.array(tuple(f.calc_center_median())) - cen, n)
caps = []
left = set(nxt)
while left:
    s0 = left.pop(); seq = [s0]; x = nxt[s0]
    while x != s0: seq.append(x); left.discard(x); x = nxt[x]
    caps.append(seq)
assert len(caps) == 2 and all(len(c) == len(es) for c in caps), [len(c) for c in caps]
ccen = Vector(tuple(cen)); nv = Vector(tuple(n)); newf = []
for seq in caps:
    sgn = 1 if np.mean([side[v] for v in seq]) > 0 else -1     # upper (neck) cap bows up
    rings = [seq]
    for k in range(1, K):
        t = k / K; h = BULGE * (1 - (1 - t) ** 2) * sgn
        rings.append([bm.verts.new(v.co.lerp(ccen, t) + nv * h) for v in seq])
    cv = bm.verts.new(ccen + nv * BULGE * sgn)
    m = len(seq)
    for k in range(K - 1):
        for i in range(m):
            newf.append(bm.faces.new((rings[k][i], rings[k][(i+1) % m], rings[k+1][(i+1) % m], rings[k+1][i])))
    for i in range(m): newf.append(bm.faces.new((rings[-1][i], rings[-1][(i+1) % m], cv)))
    bm.normal_update()
    nm = Vector((0, 0, 0))
    for f in newf[-(m * K):]: nm += f.normal * f.calc_area()
    assert nm.dot(nv) * sgn < 0, ('cap faces wrong way', sgn)   # upper cap faces down, lower faces up
bmesh.ops.triangulate(bm, faces=newf)
nb = sum(1 for e in bm.edges if len(e.link_faces) != 2)
bm.to_mesh(me); bm.free()
print('verts', NV0, '->', len(me.vertices), 'bad edges', nb, 'loop', len(es))
assert nb == 0
if APPLY:
    old = O.data; O.data = me; assert O.data == me
    bpy.data.meshes.remove(old)
    bpy.ops.wm.save_mainfile()
    O2 = bpy.data.objects['Original_DogKnight']
    print('saved', bpy.data.filepath, len(O2.data.vertices))
else:
    t = bpy.data.objects.new('_NeckTest', me); bpy.context.scene.collection.objects.link(t); t.matrix_world = O.matrix_world
