# Brim flat back (2026-11-15, user idea): brim = crescent closed by ONE vertical plane through the 2 crescent tips
# (user picks: L (214.2,-35.2), R (300.1,-1.4), PlushHat frame +80 Z). Brim = PlushHat in front of plane AND below top crease
# (crease z carried straight back = brim root thickness) -> brim plugs into a D-shaped slot in the hat front.
# Hat = PlushHat − same region grown CLR (slot clearance). Writes _SC_Piece (brim) / _SC_Rest (hat). Rulings from brim_loft.py npz.
import bpy, bmesh, numpy as np
from mathutils import Vector
RUL = globals().get("BF_RUL", r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\378d78bb-8448-4f4c-9061-831fb05b10c1\scratchpad\brim_loft.npz")
PL = np.array(globals().get("BF_PL", (214.2, -35.2))); PR = np.array(globals().get("BF_PR", (300.1, -1.4)))
CLR = globals().get("BF_CLR", 0.1); ZDROP = globals().get("BF_ZDROP", 0.05)
H = bpy.data.objects["PlushHat"]; po = bpy.data.objects["_SC_Piece"]; ro = bpy.data.objects["_SC_Rest"]
if bpy.context.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
T = np.load(RUL)["rul_T"]
# plane: through PL, PR vertical; "front" = side containing brim centre
u = (PR - PL) / np.linalg.norm(PR - PL); nf = np.array([u[1], -u[0]])
if (np.array([255.0, -50.0]) - PL) @ nf < 0: nf = -nf
def heightfield(name, back, zoff):
    """closed solid: in front of plane (shifted `back` mm toward hat), top = crease z (nearest top-crease pt in xy) + zoff, bottom z 230."""
    xs = np.arange(195, 316, 1.0); ys = np.arange(-75, 30, 1.0); GX, GY = np.meshgrid(xs, ys, indexing='ij')
    G = np.c_[GX.ravel(), GY.ravel()]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(T)); [kd.insert(Vector((p[0], p[1], 0)), i) for i, p in enumerate(T)]; kd.balance()
    tg = np.gradient(T[:, :2], axis=0); no = np.c_[tg[:, 1], -tg[:, 0]]; no /= np.linalg.norm(no, axis=1)[:, None] + 1e-12
    if np.mean(((T[:, :2] - np.array([245.0, 0.0])) * no).sum(1)) < 0: no = -no          # outward (toward brim)
    idx = np.array([kd.find(Vector((g[0], g[1], 0)))[1] for g in G])
    front = ((G - T[idx, :2]) * no[idx]).sum(1) > 0                                         # in front of top crease (brim proper): no height limit
    Z = (T[idx, 2] + zoff).reshape(GX.shape)   # crease z everywhere (front jump -> spikes); brim proper comes from loft piece B0
    bm = bmesh.new(); nx, ny = GX.shape
    top = [[bm.verts.new((GX[i, j], GY[i, j], Z[i, j])) for j in range(ny)] for i in range(nx)]
    bot = [[bm.verts.new((GX[i, j], GY[i, j], 230.0)) for j in range(ny)] for i in range(nx)]
    for i in range(nx - 1):
        for j in range(ny - 1):
            bm.faces.new((top[i][j], top[i+1][j], top[i+1][j+1], top[i][j+1])); bm.faces.new((bot[i][j], bot[i][j+1], bot[i+1][j+1], bot[i+1][j]))
    for i in range(nx - 1):
        for j in (0, ny - 1): bm.faces.new((top[i][j], top[i+1][j], bot[i+1][j], bot[i][j]))
    for j in range(ny - 1):
        for i in (0, nx - 1): bm.faces.new((top[i][j], top[i][j+1], bot[i][j+1], bot[i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    # front half-space box (plane shifted `back` toward hat)
    c0 = PL - nf * back; L_ = 400.0
    P4 = np.array([c0 - u * L_, c0 + u * L_, c0 + u * L_ + nf * L_, c0 - u * L_ + nf * L_])
    bm = bmesh.new(); lo = [bm.verts.new((p[0], p[1], 200.0)) for p in P4]; hi = [bm.verts.new((p[0], p[1], 320.0)) for p in P4]
    for k in range(4): bm.faces.new((lo[k], lo[(k+1) % 4], hi[(k+1) % 4], hi[k]))
    bm.faces.new(lo[::-1]); bm.faces.new(hi); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me2 = bpy.data.meshes.new(name + "_f"); bm.to_mesh(me2); bm.free()
    fb = bpy.data.objects.new(name + "_f", me2); bpy.context.scene.collection.objects.link(fb)
    boolean(ob, fb, 'INTERSECT'); bpy.data.objects.remove(fb); return ob
def boolean(ob, cut, op):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = cut; m.solver = "MANIFOLD"
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = nm; assert ob.data == nm; bpy.data.meshes.remove(old)
def dup(name):
    ob = bpy.data.objects.new(name, H.data.copy()); ob.matrix_world = H.matrix_world; bpy.context.scene.collection.objects.link(ob); return ob
R1 = heightfield("_BF_r1", 0.0, -ZDROP); R2 = heightfield("_BF_r2", CLR, -ZDROP + CLR)
# inputs = clean loft split (brim_loft.py + load): _SC_Piece = B0 brim, _SC_Rest = H0 hat (both PlushHat-local meshes)
def dupd(src, name):
    ob = bpy.data.objects.new(name, src.data.copy()); ob.matrix_world = H.matrix_world; bpy.context.scene.collection.objects.link(ob); return ob
F1 = R1.copy(); F1.data = R1.data.copy(); bpy.context.scene.collection.objects.link(F1)
B = dupd(po, "_BF_brim"); fill = dupd(ro, "_BF_fill"); boolean(fill, R1, 'INTERSECT')          # hat material between seam and plane, below crease
fr = heightfield("_BF_front", 0.0, 400.0)                                                        # plain front half-space (top z way up)
fr2 = heightfield("_BF_front2", CLR, 400.0)
boolean(B, fr, 'INTERSECT'); boolean(B, fill, 'UNION')
Hh = dupd(ro, "_BF_hat"); boolean(Hh, R2, 'DIFFERENCE')
back = dupd(po, "_BF_back"); boolean(back, fr2, 'DIFFERENCE'); boolean(Hh, back, 'UNION')      # B0 behind plane (R flap, L corner) -> hat
for ob in (fill, fr, fr2, back, F1): bpy.data.objects.remove(ob)
out = []; sc = H.matrix_world.to_scale()[0] ** 3
for src, dst, nm in ((B, po, "brim"), (Hh, ro, "hat")):
    bm = bmesh.new(); bm.from_mesh(src.data); bm.verts.ensure_lookup_table()
    seen = set(); comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; c = []; seen.add(v.index)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        comps.append(c)
    comps.sort(key=len)
    small = [(len(c), np.round(np.mean([tuple(H.matrix_world @ v.co) for v in c], 0), 1).tolist()) for c in comps[:-1]]
    for c in comps[:-1]: bmesh.ops.delete(bm, geom=c, context='VERTS')
    out.append(f"{nm}: {len(bm.verts)} v, removed shells {small[:8]}{'...' if len(small) > 8 else ''} ({len(small)}), bad {sum(not e.is_manifold for e in bm.edges)}, vol {bm.calc_volume()*sc/1000:.2f} cm3")
    bm.to_mesh(src.data); bm.free()
    old = dst.data; dst.data = src.data; assert dst.data == src.data; bpy.data.meshes.remove(old)
for ob in (B, Hh, R1, R2): bpy.data.objects.remove(ob)
print("\n".join(out))
