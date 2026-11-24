# Arm_L re-cut: flat round back on a circle fit to user picks, prism through the cape.
# Source mesh = body with arm attached, in mm (BODY_SRC object). Builds:
#   _B = body with flat round seat, _A = arm with flat round back. Both get key pockets.
# Globals: BODY_SRC, D (prism length), KEYS (run pockets)
import numpy as np, json
from mathutils import Vector, Matrix

SCRIPTS = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
PICK_KEY = globals().get("PICK_KEY", "arm_l_circle")
D = globals().get("D", 30.0)
POCKET, DEPTH, KEY_W, KEY_L = 6.0, 3.2, 5.7, 6.2
KEY_OFF = 4.5


def circle_frame():
    P = np.array(json.load(open(SCRIPTS + "knight_cut_picks.json"))[PICK_KEY])
    c0 = P.mean(0); n = np.linalg.svd(P - c0)[2][2]
    n = n if n @ (-c0 * [1, 1, 0]) > 0 else -n     # points into body
    u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u)
    R = np.stack([u, np.cross(n, u), n])
    q = (P - c0) @ R.T
    s = np.linalg.lstsq(np.c_[2 * q[:, 0], 2 * q[:, 1], np.ones(len(q))], (q[:, :2] ** 2).sum(1), rcond=None)[0]
    r = (s[2] + s[0] ** 2 + s[1] ** 2) ** .5
    return c0 + R.T @ np.array([s[0], s[1], 0]), R, r


def to_world_mat(cw, R):
    M = Matrix(R.T.tolist()).to_4x4(); M.translation = Vector(cw); return M


def prism(name, M, r, h0, h1, seg=256):
    bm = bmesh.new()
    a = [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h0)) for i in range(seg)]
    b = [bm.verts.new((v.co.x, v.co.y, h1)) for v in a]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((a[i], a[j], b[j], b[i]))
    o = mesh_obj(name, bm, "Work"); o.matrix_world = M
    return o


def box(name, M, w, h0, h1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * w, (v.co.z + .5) * (h1 - h0) + h0))
    o = mesh_obj(name, bm, "Work"); o.matrix_world = M
    return o


def bool_apply(o, cutter, op):
    m = o.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


def islands(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen = set(); out = []
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        st = [v0]; seen.add(v0.index); ids = []
        while st:
            v = st.pop(); ids.append(v.index)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index); st.append(w)
        out.append(ids)
    bm.free(); out.sort(key=len, reverse=True)
    return out


def extract(o, ids, name):
    # move vert islands ids from o to new object
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    ivs = {bm.verts[i] for i in ids}
    fs = {f for v in ivs for f in v.link_faces}
    nb = bmesh.new(); mp = {v: nb.verts.new(v.co) for v in ivs}
    for f in fs:
        try:
            nb.faces.new([mp[v] for v in f.verts])
        except ValueError:      # duplicate face from boolean crumbs
            pass
    bmesh.ops.delete(bm, geom=list(ivs), context='VERTS')
    bm.to_mesh(o.data); o.data.update(); bm.free()
    return mesh_obj(name, nb, "Work")
