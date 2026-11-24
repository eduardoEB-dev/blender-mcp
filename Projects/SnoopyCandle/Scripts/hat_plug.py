# Hat plug joint (2026-11-15, user: flat plug like ears). Run after Seam Cut preview PlushHat (_SC_Piece/_SC_Rest/_SC_Cutter).
# Inside plug outline (Scripts/_hat_outline.npy from hat_outline.py): everything above flat floor ZF = hat.
# Outside outline: harmonic Seam Cut surface decides. Head pocket = outline +CLR, floor ZF-CLR.
# hat = PlushDog ∩ U1, head = PlushDog − U2;  U1 = (cutter − Pinf) ∪ Pup,  U2 = (cutter − Pinf) ∪ Pup+CLR.
# Rerun-safe (restores _SC_bak_* meshes).
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ZF = globals().get("HAT_ZF", 173.0)    # flat floor; <= 173.3 (L ear top), <= 177 (R ear top)
CLR = globals().get("HAT_CLR", 0.1)
OUTLINE = globals().get("HAT_OUTLINE", r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\_hat_outline.npy")
O = bpy.data.objects["PlushDog"]; po = bpy.data.objects["_SC_Piece"]; ro = bpy.data.objects["_SC_Rest"]; cu = bpy.data.objects["_SC_Cutter"]
assert O.mode == 'OBJECT'
out = []
for ob in (po, ro):
    k = "_SC_bak_" + ob.name
    if k in bpy.data.meshes:
        old = ob.data; ob.data = bpy.data.meshes[k].copy(); assert ob.data != old; bpy.data.meshes.remove(old)
    else:
        b = ob.data.copy(); b.name = k; b.use_fake_user = True
def wverts(ob, mat=None):
    me = ob.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    M = np.array(mat or ob.matrix_world); return v @ M[:3, :3].T + M[:3, 3]
def tris(me):
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t); return t.reshape(-1, 3)
XY = np.load(OUTLINE)
def offset(P, g):
    nx = np.roll(P, -1, 0) - np.roll(P, 1, 0); nrm = np.c_[nx[:, 1], -nx[:, 0]]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area < 0: nrm = -nrm
    return P + nrm * g
def vprism(name, xy, z0, z1, grow=0.0):
    P = offset(xy, grow) if grow else xy
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in P]; hi = [bm.verts.new((x, y, z1)) for x, y in P]; N = len(P)
    for i in range(N):
        j = (i + 1) % N; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def boolean(ob, cut, op):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = cut; m.solver = "MANIFOLD"
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = nm; assert ob.data == nm; bpy.data.meshes.remove(old)
def dup(src, name):
    ob = bpy.data.objects.new(name, src.data.copy()); ob.matrix_world = src.matrix_world; bpy.context.scene.collection.objects.link(ob); return ob
Pinf = vprism("_HP_inf", XY, 100, 320)
Pup = vprism("_HP_up", XY, ZF, 320)
Pupg = vprism("_HP_upg", XY, ZF - CLR, 320, CLR)
# R-ear zone: floor at R ear top (177) -> R ear plug (z 173-177) stays under head, hat lifts straight off. Head tongue +CLR.
RZ = globals().get("HAT_RZONE", (270.0, 292.0, -12.5, 12.8, 177.0))
def box(name, x0, x1, y0, y1, z0, z1):
    return vprism(name, np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]), z0, z1)
Rb = box("_HP_rz", RZ[0], RZ[1], RZ[2], RZ[3], 100, RZ[4]); boolean(Pup, Rb, 'DIFFERENCE')
Rg = box("_HP_rzg", RZ[0] + CLR, RZ[1], RZ[2] + CLR, RZ[3] - CLR, 100, RZ[4] - CLR); boolean(Pupg, Rg, 'DIFFERENCE')
# hat = O∩U1 = (piece − Pinf) ∪ (O ∩ Pup)  (O∩cutter boolean left 106 bad edges at crown crease; Seam Cut piece is clean)
H = bpy.data.objects.new("_HP_hat", bpy.data.meshes["_SC_bak__SC_Piece"].copy()); H.matrix_world = O.matrix_world; bpy.context.scene.collection.objects.link(H)
boolean(H, Pinf, 'DIFFERENCE')
H2 = dup(O, "_HP_hat2"); boolean(H2, Pup, 'INTERSECT'); boolean(H, H2, 'UNION'); bpy.data.objects.remove(H2)
U2 = dup(cu, "_HP_U2"); boolean(U2, Pinf, 'DIFFERENCE'); boolean(U2, Pupg, 'UNION')
Hd = dup(O, "_HP_head"); boolean(Hd, U2, 'DIFFERENCE')
for ob in (Pinf, Pup, Pupg, U2, Rb, Rg): bpy.data.objects.remove(ob)
def biggest(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        comps.append(comp)
    comps.sort(key=len); rem = [len(cm) for cm in comps[:-1]]
    for cm in comps[:-1]:
        if len(cm) > 30:
            Q = np.array([tuple(O.matrix_world @ v.co) for v in cm]); out.append(f"   removed island {len(cm)} v: {Q.min(0).round(1).tolist()}..{Q.max(0).round(1).tolist()}")
    for cm in comps[:-1]: bmesh.ops.delete(bm, geom=cm, context='VERTS')
    bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume()
    bm.to_mesh(me); bm.free(); return rem, bad, vol
sc = O.matrix_world.to_scale()[0] ** 3
for src, dst, nm in ((H, po, "hat"), (Hd, ro, "head")):
    rem, bad, vol = biggest(src.data)
    old = dst.data; dst.data = src.data; assert dst.data == src.data; bpy.data.meshes.remove(old)
    out.append(f"{nm}: {len(dst.data.vertices)} v, loose removed {rem}, bad {bad}, vol {vol*sc/1000:.2f} cm3")
for ob in (H, Hd): bpy.data.objects.remove(ob)
# flat bottom area + hat z range
HW = wverts(po, O.matrix_world); HT = tris(po.data); tz = HW[HT][:, :, 2]
fl = (np.abs(tz - ZF) < 0.01).all(1); tt = HW[HT[fl]]
out.append(f"hat flat floor z {ZF}: {0.5*np.linalg.norm(np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0]),axis=1).sum():.0f} mm2, hat z {HW[:,2].min():.2f}..{HW[:,2].max():.2f}")
# lift-off check: head/ear faces touching hat (<0.25) that face DOWN = hat material under them -> can't lift hat straight up
Bh = BVHTree.FromPolygons([tuple(p) for p in HW], [tuple(x) for x in HT])
for nm, ob, mat in (("head", ro, O.matrix_world), ("PlushEarR", bpy.data.objects["PlushEarR"], None), ("PlushEarL", bpy.data.objects["PlushEarL"], None)):
    W = wverts(ob, mat); T = tris(ob.data); t3 = W[T]; cen = t3.mean(1)
    nrm = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); ar = 0.5 * np.linalg.norm(nrm, axis=1); nrm /= np.maximum(2 * ar, 1e-12)[:, None]
    near = cen[:, 2] > ZF - 1
    dd = np.full(len(cen), 9.0); dd[near] = [Bh.find_nearest(Vector(p))[3] for p in cen[near]]
    ct = dd < 0.25; dn = ct & (nrm[:, 2] < -0.1)
    out.append(f"{nm}: contact {ar[ct].sum():.0f} mm2, facing down (undercut) {ar[dn].sum():.1f} mm2" + (f" at z {cen[dn,2].min():.1f}..{cen[dn,2].max():.1f} x {cen[dn,0].min():.1f}..{cen[dn,0].max():.1f}" if dn.any() else ""))
print("\n".join(out))
