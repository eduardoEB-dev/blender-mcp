# Cut a limb off the dog knight at a user-picked seam, using a plane through the picks.
# Mesh-level cut (no boolean, mesh has non-manifold edges): bisect the one section loop around the leg,
# flood the leg shell, cap both faces with CDT + square key pockets. Rest of the surface stays as is.
# Globals: TARGETS (object names to cut), LEG_NAME (new part from first target),
#   PICK_KEY, H (plane offset along normal), SEAM_C (u, v of limb centre on plane), KEY_ANG, KEY_OFF,
#   POCKET, KEY (key width), BODY_DIR (normal points this way, default up), UAX (u = n x UAX), RMIN, RMAX (loop radius)
import numpy as np, json
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt

SCRIPTS = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
POCKET, DEPTH = globals().get("POCKET", 6.0), 3.2    # same as earnose.py
KEY, KEY_L = globals().get("KEY", 5.7), 6.2
KEY_OFF = globals().get("KEY_OFF", 4.5)   # key centre from leg centre (pockets 3 apart)
KEY_ANG = globals().get("KEY_ANG", 30)    # key pair axis from u, degrees. Placement searched for best wall


def frame(key):
    P = np.array(json.load(open(SCRIPTS + "knight_cut_picks.json"))[key])
    c = P.mean(0); n = np.linalg.svd(P - c)[2][2]
    n = n if n @ np.array(globals().get("BODY_DIR", (0, 0, 1))) > 0 else -n
    u = np.cross(n, globals().get("UAX", (0, 1, 0))); u /= np.linalg.norm(u)
    u = u if u[0] > 0 else -u
    return c, np.stack([u, np.cross(n, u), n])


def order(edges):
    nb = {}
    for e in edges:
        nb.setdefault(e.verts[0], []).append(e.verts[1]); nb.setdefault(e.verts[1], []).append(e.verts[0])
    bad = [v for v, x in nb.items() if len(x) != 2]
    assert not bad, f"loop not simple: {len(bad)}"
    a = next(iter(nb)); lp = [a]; prev = None
    while True:
        cur = lp[-1]
        nxt = nb[cur][0] if nb[cur][0] is not prev else nb[cur][1]
        prev = cur
        if nxt is a:
            break
        lp.append(nxt)
    assert len(lp) == len(nb), (len(lp), len(nb))
    return lp


def cap(bm, lp, to_uv, from_uvh, h, dirn, squares):
    # dirn -1: leg, cap faces +n, pockets go -n. +1: body, cap faces -n, pockets go +n.
    loop2 = [to_uv(v.co) for v in lp]
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(loop2, loop2[1:] + loop2[:1]))
    if a < 0:
        lp = lp[::-1]; loop2 = loop2[::-1]
    pts = [Vector(p) for p in loop2]; faces = [list(range(len(pts)))]
    eds = [(i, (i + 1) % len(pts)) for i in range(len(pts))]
    for s in squares:
        b = len(pts); pts += [Vector(p) for p in s]; faces.append(list(range(b, b + 4)))
        eds += [(b + i, b + (i + 1) % 4) for i in range(4)]
    vc, _, tris, ov, _, _ = delaunay_2d_cdt(pts, eds, faces, 2, 1e-6, True)
    assert len(vc) == len(pts), ("cdt changed vert count", len(vc), len(pts))
    mp = {}
    for i, o in enumerate(ov):
        assert len(o) == 1
        mp[i] = o[0]
    bv = list(lp)
    for s in squares:
        bv += [bm.verts.new(from_uvh(p[0], p[1], h)) for p in s]
    area = 0
    for t in tris:
        q = [Vector(vc[i]) for i in t]
        ar = (q[1] - q[0]).cross(q[2] - q[0]) / 2
        area += abs(ar)
        tt = [bv[mp[i]] for i in t]
        if (ar < 0) != (dirn > 0):
            tt = tt[::-1]
        bm.faces.new(tt)
    n0 = len(lp)
    for k, s in enumerate(squares):
        rim = bv[n0 + 4 * k:n0 + 4 * k + 4]
        fl = [bm.verts.new(from_uvh(p[0], p[1], h + dirn * DEPTH)) for p in s]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((rim[i], rim[j], fl[j], fl[i]) if dirn < 0 else (rim[j], rim[i], fl[i], fl[j]))
        bm.faces.new(fl if dirn < 0 else fl[::-1])
    return area


def cut(o, c, R, h, cen, squares):
    s = o.scale[0]
    n = Vector(R[2]); p0 = Vector((c + R[2] * h) / s)
    me = o.data
    V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    d = (V - np.array(p0)) @ R[2]
    d[np.abs(d) < 1e-7] = 1e-7     # nothing exactly on plane
    # any face, not only tris: earlier cuts leave quad pocket walls
    cr = [f.index for f in bm.faces if len({d[v.index] > 0 for v in f.verts}) == 2]
    left = set(cr); comps = []
    while left:
        a = left.pop(); st = [a]; cmp = [a]
        while st:
            f = bm.faces[st.pop()]
            for e in f.edges:
                if (d[e.verts[0].index] > 0) != (d[e.verts[1].index] > 0):
                    for g in e.link_faces:
                        if g.index in left:
                            left.remove(g.index); st.append(g.index); cmp.append(g.index)
        comps.append(cmp)
    best = None
    for cmp in comps:
        Q = (np.array([bm.faces[i].calc_center_median() for i in cmp]) * s - c) @ R.T
        r = np.hypot(Q[:, 0] - cen[0], Q[:, 1] - cen[1])
        if r.max() < globals().get("RMAX", 13.5) and r.min() > globals().get("RMIN", 7) and (best is None or len(cmp) > len(best)):
            best = cmp
    assert best, "no loop"
    print(o.name, "section loops", len(comps), "picked", len(best))
    fs = [bm.faces[i] for i in best]
    es = list({e for f in fs for e in f.edges}); vs = list({v for f in fs for v in f.verts})
    ret = bmesh.ops.bisect_plane(bm, geom=fs + es + vs, plane_co=p0, plane_no=n, dist=1e-9)
    L = [e for e in ret['geom_cut'] if isinstance(e, bmesh.types.BMEdge)
         and all(abs((v.co - p0).dot(n)) < 1e-7 for v in e.verts)]
    Lset = set(L)
    lp = order(L)
    print(" loop verts", len(lp))
    # flood leg side
    seed = [f for e in L for f in e.link_faces if (f.calc_center_median() - p0).dot(n) < 0]
    seen = set(seed); st = list(seed)
    while st:
        f = st.pop()
        for e in f.edges:
            if e in Lset:
                continue
            for g in e.link_faces:
                if g not in seen:
                    seen.add(g); st.append(g)
    Pz = np.array([list(v.co) for f in seen for v in f.verts]) * s
    print(" leg faces", len(seen), "of", len(bm.faces), "bb", Pz.min(0).round(1), Pz.max(0).round(1))
    assert len(seen) < 0.25 * len(bm.faces)
    above = ((Pz - c) @ R[2]).max()
    assert above < h + 1e-3, ("leg side leaks above plane", above)

    def to_uv(co):
        q = R @ (np.array(co) * s - c); return (q[0], q[1])

    def uvh_body(a, b, hh):
        return (c + R.T @ np.array([a, b, hh])) / s
    # leg copy in mm
    lb = bmesh.new(); mp = {}
    for f in seen:
        for v in f.verts:
            if v not in mp:
                mp[v] = lb.verts.new(v.co * s)
    for f in seen:
        lb.faces.new([mp[v] for v in f.verts])
    area = cap(lb, [mp[v] for v in lp], lambda co: to_uv(np.array(co) / s), lambda a, b, hh: c + R.T @ np.array([a, b, hh]), h, -1, squares)
    print(" leg cap area", round(area, 1))
    keep = set(lp)
    bmesh.ops.delete(bm, geom=list(seen), context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces and e not in Lset], context='EDGES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges and v not in keep], context='VERTS')
    area = cap(bm, lp, to_uv, uvh_body, h, 1, squares)
    print(" body cap area", round(area, 1))
    bm.to_mesh(me); me.update(); bm.free()
    return lb


TARGETS = globals().get("TARGETS", ["Ref_DogKnight", "Knight_Work"])
LEG_NAME = globals().get("LEG_NAME", "Leg_R")
PICK_KEY = globals().get("PICK_KEY", "leg_r_seam")
H = globals().get("H", -0.6)
SEAM_C = globals().get("SEAM_C", (-2.5, 4.25))
c, R = frame(PICK_KEY)
a = POCKET / 2
ca, sa = math.cos(math.radians(KEY_ANG)), math.sin(math.radians(KEY_ANG))
key_c = [(SEAM_C[0] + sx * KEY_OFF * ca, SEAM_C[1] + sx * KEY_OFF * sa) for sx in (-1, 1)]
squares = [[(x + p * ca - q * sa, y + p * sa + q * ca) for p, q in ((-a, -a), (a, -a), (a, a), (-a, a))] for x, y in key_c]
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':   # keeps user's Edit Mode changes
    bpy.ops.object.mode_set(mode='OBJECT')
for i, t in enumerate(TARGETS):
    lb = cut(bpy.data.objects[t], c, R, H, SEAM_C, squares)
    if i == 0 and LEG_NAME:
        leg = mesh_obj(LEG_NAME, lb, "Parts", "silver")
        print(LEG_NAME, "dims", [round(x, 1) for x in leg.dimensions], "health", health(leg))
        Rm = Matrix(R.T.tolist()).to_4x4() @ Matrix.Rotation(math.radians(KEY_ANG), 4, 'Z')
        for k, (kx, ky) in enumerate(key_c):
            kb = bmesh.new()
            bmesh.ops.create_cube(kb, size=1)
            for v in kb.verts:
                v.co = Vector((v.co.x * KEY, v.co.y * KEY, v.co.z * KEY_L))
            g = mesh_obj(f"GlueKey_{LEG_NAME}{k + 1}", kb, "Parts", "silver")
            g.matrix_world = Matrix.Translation(c + R.T @ np.array([kx, ky, H])) @ Rm
    else:
        lb.free()
    print(t, "health", health(bpy.data.objects[t]))
