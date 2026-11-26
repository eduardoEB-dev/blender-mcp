# Clean collar redo (user: only 2 cuts, neck line on top + flat bottom at wall-bottom picks, nothing between; bowl shape).
# Step 1 (offline, scratch rebuild2.py): Original collar zone (r < 11.3 about neck c, z 85..99.6) replaced with pristine faces from
#   re-decimated original STL (same as knight_original_decimate.py, matches Collar_Copy 100%), neck split + caps kept.
#   Result world verts/polys in ONEW npz.
# Step 2 (this, live): build _ONew, cutter = R(theta, t) wall (knight_collar_recut_R.json: real wall + 0.1 where air behind it,
#   else first-cut wall), flat bottom plane parallel to neck cap at depth knight_collar_cut.json (4.623, through user picks), top 98.4.
#   Collar = _ONew ∩ C (collar island); body = (_ONew - C) ∪ head neck stub. Temp objects _ONew, _CB (body), _CK (collar).
#   Dumps body to BODY npz for neck-wall restore (step 3 offline). Globals: ONEW, BODY.
import bpy, bmesh, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; Mw = O.matrix_world; Mi = Mw.inverted()
SD = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json")); RJ = json.load(open(SD + r"\knight_collar_recut_R.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
cx, cy = J['centre']; D = J['depth_below_neck_cap']; ZT = J['zt']
def zb(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2] - D / ln[2]
ths = np.array(RJ['theta']); ts = np.array(RJ['t']); R3 = np.array(RJ['R'])
for n in ('_ONew', '_Cut', '_P', '_CB', '_CK', '_St'):
    o = bpy.data.objects.get(n)
    if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
def islands(bm):
    seen = set(); comps = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        comps.append(comp)
    comps.sort(key=len, reverse=True); return comps
def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    nmv = sum(1 for v in bm.verts if not v.is_manifold); isl = [len(c) for c in islands(bm)]; bm.free(); return bad, nmv, isl[:6]
def boolean_m(o, cut, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def dup(src, name):
    o = bpy.data.objects.new(name, src.data.copy()); o.matrix_world = src.matrix_world
    bpy.context.scene.collection.objects.link(o); return o
def keep(o, idx):
    bm = bmesh.new(); bm.from_mesh(o.data); comps = islands(bm)
    bmesh.ops.delete(bm, geom=[f for i, c in enumerate(comps) if i not in idx for f in c], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
# _ONew
d = np.load(ONEW); V = d['V']; Lf = d['L']; T = d['T']
W = np.array(Mi); Vl = V @ W[:3, :3].T + W[:3, 3]
st = np.concatenate([[0], np.cumsum(T)[:-1]])
me = bpy.data.meshes.new('_ONew'); me.from_pydata(Vl.tolist(), [], [Lf[s:s + t].tolist() for s, t in zip(st, T)]); me.update()
ON = bpy.data.objects.new('_ONew', me); bpy.context.scene.collection.objects.link(ON); ON.matrix_world = Mw
print('_ONew', len(me.vertices), stats(ON))
# cutter
bm = bmesh.new(); G = []
for i, a in enumerate(ths):
    u = (np.cos(np.radians(a)), np.sin(np.radians(a))); row = []
    for k, t in enumerate(ts):
        x, y = cx + R3[i, k] * u[0], cy + R3[i, k] * u[1]; z = zb(x, y) + t * (ZT - zb(x, y))
        row.append(bm.verts.new(Mi @ Vector((x, y, z))))
    G.append(row)
NA, NZ = len(ths), len(ts)
cb = bm.verts.new(Mi @ Vector((cx, cy, zb(cx, cy)))); ct = bm.verts.new(Mi @ Vector((cx, cy, ZT)))
for i in range(NA):
    j = (i + 1) % NA
    for k in range(NZ - 1): bm.faces.new((G[i][k], G[j][k], G[j][k + 1], G[i][k + 1]))
    bm.faces.new((G[j][0], G[i][0], cb)); bm.faces.new((G[i][-1], G[j][-1], ct))
bmesh.ops.triangulate(bm, faces=bm.faces[:])
mc = bpy.data.meshes.new('_Cut'); bm.to_mesh(mc); bm.free()
C = bpy.data.objects.new('_Cut', mc); bpy.context.scene.collection.objects.link(C); C.matrix_world = Mw
print('cutter', stats(C))
P = dup(ON, '_P'); boolean_m(P, C, 'INTERSECT')
bm = bmesh.new(); bm.from_mesh(P.data); comps = islands(bm)
info = [(len(c), sum((Mw @ f.calc_center_median()).z for f in c) / len(c)) for c in comps]; bm.free()
print('piece islands', [(n, round(z, 2)) for n, z in info[:6]])
ic = [i for i, (n, z) in enumerate(info) if z < lc[2] + 0.2][0]; isb = [i for i, (n, z) in enumerate(info) if z >= lc[2] + 0.2][0]
K = dup(P, '_CK'); keep(K, [ic]); St = dup(P, '_St'); keep(St, [isb])
print('dropped', [info[i] for i in range(len(info)) if i not in (ic, isb)])
B = dup(ON, '_CB'); boolean_m(B, C, 'DIFFERENCE'); boolean_m(B, St, 'UNION')
print('body', len(B.data.vertices), stats(B)); print('collar', len(K.data.vertices), stats(K), [round(x, 2) for x in K.dimensions])
K.name = '_CK'; K.color = (0.75, 0.75, 0.8, 1); B.color = (0.2, 0.5, 0.25, 1)
for o in (P, C): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
ON.hide_set(True); ON.hide_render = True
# dump body polys (world)
Mb = B.matrix_world; mb = B.data
co = np.empty(len(mb.vertices) * 3); mb.vertices.foreach_get('co', co); co = co.reshape(-1, 3); Wb = np.array(Mb); Vb = co @ Wb[:3, :3].T + Wb[:3, 3]
lo = np.empty(len(mb.loops), dtype=np.int64); mb.loops.foreach_get('vertex_index', lo)
s_ = np.empty(len(mb.polygons), dtype=np.int64); mb.polygons.foreach_get('loop_start', s_)
t_ = np.empty(len(mb.polygons), dtype=np.int64); mb.polygons.foreach_get('loop_total', t_)
np.savez(BODY, VO=Vb, LO=lo, SO=s_, TO=t_)
print('dumped body')
