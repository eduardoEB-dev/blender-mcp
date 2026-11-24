# Undo an eye cut: puts the uncut patch back on both meshes. Globals: OLD_JSON, REF_NPZ, NAME, DRY.
# Source: Ref = mesh dump REF_NPZ taken right before the cut, Knight_Work = hidden Knight_Work_pre<NAME>.
# Patch found same way as knight_eye_cut.py, using the OLD frame in OLD_JSON. Rim verts must match within 1e-3 mm.
import numpy as np, json
from mathutils import Vector
from mathutils.kdtree import KDTree
SCRIPTS = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
DRY = globals().get("DRY", True); NAME = globals().get("NAME", "Eye_R")
J = json.load(open(OLD_JSON))
c0, ax, a, b = (np.array(J[k]) for k in ("c0", "ax", "a", "b")); cu, cv = J["cu"], J["cv"]
RBALL = J.get("rball", 5.5)
cen = c0 + a * cu + b * cv - ax; top = c0 + a * cu + b * cv
floor = c0 + a * cu + b * cv + ax * (min(J["crease_h"]) - 1.2)


def region(bm, s):
    bm.faces.ensure_lookup_table()
    fc = np.array([tuple(f.calc_center_median()) for f in bm.faces]) * s
    inb = np.linalg.norm(fc - cen, axis=1) < RBALL
    i0 = int(np.argmin(((fc - floor) ** 2).sum(1))); assert inb[i0]      # seed on socket floor
    seed = bm.faces[i0]; reg = {seed}; st = [seed]
    while st:
        f = st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g not in reg and inb[g.index]:
                    reg.add(g); st.append(g)
    rim = {e for f in reg for e in f.edges if sum(g in reg for g in e.link_faces) == 1}
    # loose bits left in the socket by a bad cut (not connected to the floor) go too
    q = fc - (c0 + a * cu + b * cv); hh = q @ ax; rho = np.hypot(q @ a, q @ b)
    loose = [f for f in bm.faces if inb[f.index] and f not in reg and rho[f.index] < 2.2 and hh[f.index] > 0.5]
    print(" loose faces", len(loose))
    reg |= set(loose)
    return reg, {v for e in rim for v in e.verts}


def src_ref(s):
    d = np.load(REF_NPZ); V = d["v"]; F = d["f"]
    near = np.linalg.norm(V - cen, axis=1) < 9
    Fl = F[near[F].all(1)]
    bm = bmesh.new(); mp = {}
    for i in np.unique(Fl):
        mp[int(i)] = bm.verts.new(tuple(V[i] / s))
    for q in Fl:
        bm.faces.new([mp[int(i)] for i in q])
    return bm


def src_obj(name):
    bm = bmesh.new(); bm.from_mesh(bpy.data.objects[name].data); return bm


kw = bpy.data.objects["Knight_Work"]; was_edit = kw.mode == 'EDIT'
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')          # flush live edits, o.data is stale otherwise
for nm in ("Ref_DogKnight", "Knight_Work"):
    o = bpy.data.objects[nm]; s = o.scale[0]
    bm = bmesh.new(); bm.from_mesh(o.data)
    sb = src_ref(s) if nm == "Ref_DogKnight" else src_obj("Knight_Work_pre" + NAME)
    # target patch from ball; source patch = flood from bulb top, stopped by the same rim edges (matched by position)
    reg, rim = region(bm, s)
    rv = list(rim); kd = KDTree(len(rv))
    for i, v in enumerate(rv):
        kd.insert(v.co * s, i)
    kd.balance()
    ridx = {v: i for i, v in enumerate(rv)}
    rimk = {tuple(sorted((ridx[e.verts[0]], ridx[e.verts[1]]))) for f in reg for e in f.edges
            if sum(g in reg for g in e.link_faces) == 1}
    sv = {}
    for v in sb.verts:
        co, k, d = kd.find(v.co * s)
        if d < 1e-3:
            sv[v] = k
    print(nm, "verts", len(o.data.vertices), "cut patch", len(reg), "rim verts", len(rv), "rim edges", len(rimk), "found in source", len(sv))
    assert len(sv) == len(rv), "rim verts missing in source"
    sb.faces.ensure_lookup_table()
    fc = np.array([tuple(f.calc_center_median()) for f in sb.faces]) * s
    seed = sb.faces[int(np.argmin(((fc - top) ** 2).sum(1)))]
    sreg = {seed}; st = [seed]; hitk = set()
    while st:
        f = st.pop()
        for e in f.edges:
            x, y = e.verts
            if x in sv and y in sv and tuple(sorted((sv[x], sv[y]))) in rimk:
                hitk.add(tuple(sorted((sv[x], sv[y])))); continue
            for g in e.link_faces:
                if g not in sreg:
                    sreg.add(g); st.append(g)
    print(" source patch", len(sreg), "rim edges hit", len(hitk))
    assert hitk == rimk and len(sreg) < 20000, "flood leaked"
    bmesh.ops.delete(bm, geom=list(reg), context='FACES')
    mp = {}
    for f in sreg:
        for v in f.verts:
            if v not in mp:
                mp[v] = rv[sv[v]] if v in sv else bm.verts.new(v.co)
    for f in sreg:
        bm.faces.new([mp[v] for v in f.verts])
    bad = sum(not e.is_manifold for e in bm.edges); nv = len(bm.verts)
    print(" after", nv, "bad edges", bad)
    if not DRY:
        bm.to_mesh(o.data); o.data.update()
    bm.free(); sb.free()
if not DRY:
    e = bpy.data.objects.get(NAME)
    if e:
        me = e.data; bpy.data.objects.remove(e, do_unlink=True); bpy.data.meshes.remove(me)
if was_edit:
    bpy.context.view_layer.objects.active = kw; kw.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
print("done", "DRY" if DRY else "APPLIED")
