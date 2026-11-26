# Cut an eye off the head on its real crease + make a plain socket, no dowel. Same scheme as SnoopyCandle V4
# (v4_parts.py eye()): straight prism along crease ring normal, socket wall ON the crease so head keeps all its
# skin, flat floor 1.2 below deepest crease, eye = same prism INSET 0.12, same floor, letter pressed into back.
# Outline in knight_eye_<side>.json, traced on a raw height map in ring frame. Booleans run on a small closed patch of each mesh, so
# open edges elsewhere on Knight_Work do not matter. Globals: DRY, SIDE ('r'), NAME ('Eye_R').
import numpy as np, json
from mathutils import Vector
from mathutils.kdtree import KDTree
SCRIPTS = "G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
DRY = globals().get("DRY", True); SIDE = globals().get("SIDE", "r"); NAME = globals().get("NAME", "Eye_R")
INSET, FLOOR_BELOW, LET_D, TOP = 0.12, 1.2, 0.4, 3.0   # eye inset per side, floor below deepest crease, letter depth, prism top (must clear dome)

J = json.load(open(SCRIPTS + globals().get("JSON", f"knight_eye_{SIDE}.json")))
c0, ax, a, b = (np.array(J[k]) for k in ("c0", "ax", "a", "b"))
OL = np.array(J["outline"]); cu, cv = J["cu"], J["cv"]; FLOOR = min(J["crease_h"]) - FLOOR_BELOW
RBALL, APEX, RING = J.get("rball", 5.5), J.get("apex", -14.0), J.get("ring", 16.0)
BRIDGE = J.get("bridge"); BFLOOR = J.get("bridge_floor"); LETTER = J.get("letter", {})


def P3(u, v, h):
    return Vector(c0 + a * u + b * v + ax * h)


def offset(P, d):
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0); n = np.c_[t[:, 1], -t[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]
    area = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])   # works on curved outlines too
    return P + n * d * np.sign(area)


def prism(name, poly, h0, h1):
    bm = bmesh.new()
    lo = [bm.verts.new(P3(u, v, h0)) for u, v in poly]; hi = [bm.verts.new(P3(u, v, h1)) for u, v in poly]
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def to_obj(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def drop(o):
    me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)


def patch(o):
    # closed patch: faces flooded from bulb top inside a ball, rim fanned to a point deep in head
    s = o.scale[0]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    cen = np.array(P3(cu, cv, -1.0)); top = np.array(P3(cu, cv, 0.0))
    fc = np.array([tuple(f.calc_center_median()) for f in bm.faces]) * s
    seed = bm.faces[int(np.argmin(((fc - top) ** 2).sum(1)))]
    inball = np.linalg.norm(fc - cen, axis=1) < RBALL
    assert inball[seed.index]
    reg = {seed}; st = [seed]
    while st:
        f = st.pop()
        for e in f.edges:
            assert len(e.link_faces) == 2, ("bad edge in patch", o.name, tuple(e.verts[0].co * s))
            for g in e.link_faces:
                if g not in reg and inball[g.index]:
                    reg.add(g); st.append(g)
    rim = {e for f in reg for e in f.edges if sum(g in reg for g in e.link_faces) == 1}
    nb = {}
    for e in rim:
        v, w = e.verts
        nb.setdefault(v, []).append(w); nb.setdefault(w, []).append(v)
    assert all(len(x) == 2 for x in nb.values()), "rim not simple"
    v0 = next(iter(nb)); seen = {v0}; st = [v0]
    while st:
        for w in nb[st.pop()]:
            if w not in seen:
                seen.add(w); st.append(w)
    assert len(seen) == len(nb), ("several rim loops", len(seen), len(nb))
    idx = {}; V = []; Fc = []
    for f in reg:
        q = []
        for v in f.verts:
            if v not in idx:
                idx[v] = len(V); V.append(tuple(v.co * s))
            q.append(idx[v])
        Fc.append(q)
    # wide flared skirt from rim to a ring + centre point, so socket never pokes through the closure
    ap = len(V); V.append(tuple(P3(cu, cv, APEX)))
    ring = {}
    for v in nb:
        q = (np.array(v.co) * s - c0); du, dv = q @ a - cu, q @ b - cv; k = RING / math.hypot(du, dv)
        ring[v] = len(V); V.append(tuple(P3(cu + du * k, cv + dv * k, APEX + 2)))
    for f in reg:
        for l in f.loops:
            if l.edge in rim:
                p, q = l.vert, l.link_loop_next.vert
                Fc.append((idx[q], idx[p], ring[p], ring[q])); Fc.append((ring[q], ring[p], ap))
    print(o.name, "patch faces", len(reg), "rim", len(nb))
    return bm, s, reg, set(nb), to_obj("_eye_patch", V, Fc)


def put_back(o, bm, s, reg, rimv, res):
    # result minus fan goes back in place, rim verts welded to the originals
    me = res.data
    W = [Vector(v.co) for v in me.vertices]
    kill = {i for i, v in enumerate(W) if (np.array(v) - c0) @ ax < APEX + 5}
    assert len(kill) == len(rimv) + 1, ("skirt verts", len(kill), len(rimv))
    faces = [list(p.vertices) for p in me.polygons if not kill & set(p.vertices)]
    bmesh.ops.delete(bm, geom=list(reg), context='FACES')
    rv = list(rimv)
    kd = KDTree(len(rv))
    for i, v in enumerate(rv):
        kd.insert(v.co * s, i)
    kd.balance()
    mp = {}; hit = 0
    for i in {i for q in faces for i in q}:
        co, k, d = kd.find(W[i])
        if d < 1e-3:
            mp[i] = rv[k]; hit += 1
        else:
            mp[i] = bm.verts.new(W[i] / s)
    assert hit == len(rv), ("rim match", hit, len(rv))
    for q in faces:
        bm.faces.new([mp[i] for i in q])
    bm.to_mesh(o.data); o.data.update(); bm.free()


def letter(name):
    # small r, reads upright from behind (right = a, up = -b). Strokes 0.8 wide for a 0.4 nozzle
    # r, or l with a foot so it can't read as a bar and shows which way is up
    L = {"r": [(0, 0), (.8, 0), (.8, 1.9), (1.2, 2.2), (1.9, 2.2), (1.9, 3), (1.1, 3), (.8, 2.75), (.8, 3), (0, 3)],
         "l": [(.2, 0), (1.9, 0), (1.9, .8), (1.0, .8), (1.0, 3), (.2, 3)]}[SIDE]
    S, ang = LETTER.get("size", 1.0), math.radians(LETTER.get("rot", 0)); at = LETTER.get("at", (cu, cv))
    ca, sa = math.cos(ang), math.sin(ang); pts = []
    for x, y in L:
        x, y = (x - .95) * S, (y - 1.5) * S
        pts.append((at[0] + x * ca - y * sa, at[1] - (x * sa + y * ca)))
    return prism(name, pts, FLOOR - .5, FLOOR + LET_D)


kw = bpy.data.objects["Knight_Work"]; was_edit = kw.mode == 'EDIT'
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
PIN = J.get("inset_outline") or [tuple(p) for p in offset(OL, -INSET)]    # clean inset for tight tips, plain offset folds there
P0 = prism("_eye_p0", [tuple(p) for p in PIN], FLOOR, TOP)
P1 = prism("_eye_p1", [tuple(p) for p in OL], FLOOR, TOP)
LT = letter("_eye_let")
PB = prism("_eye_bridge", [tuple(p) for p in BRIDGE], BFLOOR, TOP) if BRIDGE else None   # clears fin to a neighbour socket
tg = []
try:
    for nm in ("Ref_DogKnight", "Knight_Work"):
        o = bpy.data.objects[nm]; print(nm, "verts", len(o.data.vertices), "health", health(o))
        if DRY:
            t = bpy.data.objects.new("_ec_" + nm, o.data.copy()); t.matrix_world = o.matrix_world.copy()
            bpy.context.scene.collection.objects.link(t); tg.append(t)
        else:
            tg.append(o)
    if not DRY:
        copy_obj(kw, f"Knight_Work_pre{NAME}", "RefKnight").hide_set(True)
    for i, t in enumerate(tg):
        bm, s, reg, rimv, pt = patch(t)
        if i == 0:
            ey = bpy.data.objects.new("_eye", pt.data.copy()); bpy.context.scene.collection.objects.link(ey)
            boolean(ey, P0, 'INTERSECT', 'MANIFOLD')
            print(" eye before letter", len(ey.data.vertices), health(ey))
            boolean(ey, LT, 'DIFFERENCE', 'MANIFOLD')
            print(" eye", len(ey.data.polygons), [round(x, 2) for x in ey.dimensions], health(ey))
            if not DRY:
                old = bpy.data.objects.get(NAME)
                if old:
                    me = old.data; bpy.data.objects.remove(old, do_unlink=True); bpy.data.meshes.remove(me)
                ey.name = NAME; ey.data.name = NAME; link(ey, "Parts", "black")
        boolean(pt, P1, 'DIFFERENCE', 'MANIFOLD')
        if PB:
            boolean(pt, PB, 'DIFFERENCE', 'MANIFOLD')
        print(" head patch", len(pt.data.polygons), health(pt))
        put_back(t, bm, s, reg, rimv, pt); drop(pt)
        print(t.name, "health after", health(t), "verts", len(t.data.vertices))
finally:
    for o in (P0, P1, LT, PB):
        if o:
            drop(o)
    for n in [x.name for x in bpy.data.objects if x.name.startswith(("_eye", "_ec_"))]:
        drop(bpy.data.objects[n])
    if was_edit:
        bpy.context.view_layer.objects.active = kw; kw.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
print("floor h", round(FLOOR, 2), "done", "DRY" if DRY else "APPLIED")
