# Ear top-back crease fix (user 2026-11-01): earnose.py cut stayed at x~45 near ear top-back (z 177..190) while outer skin
# curved in -> ear feathered to zero, head kept an ear wedge back to the real crease. User picked crease line (CREASE, right
# ear, head verts). New cut Cn = blend of earnose C toward crease x along y (smoothstep from yc-BLEND to crease line yc(z)),
# faded in over z 177..181, Cn <= C. Ear rebuilt = presplit ∩ cutter(Cn) + same key pockets; head -= slab (Cn .. x100) in window.
# Left = mirror. Rerun-safe from hidden *_precrease backups. Never raise SystemExit.
import bpy, bmesh, ast, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

CREASE = [(39.41, 54.68, 183.77), (39.40, 54.46, 184.08), (39.0, 55.26, 182.90), (39.0, 55.13, 183.10), (39.01, 54.92, 183.43),
          (39.40, 51.92, 187.12), (38.96, 48.96, 189.90), (39.07, 48.67, 190.0), (39.40, 50.50, 188.49), (39.40, 51.32, 187.72),
          (39.40, 50.07, 188.87), (39.0, 49.30, 189.68), (39.40, 53.25, 185.66), (39.40, 53.97, 184.76), (39.40, 52.51, 186.51)]
BLEND = globals().get("BLEND", 16.0)
ZF0, ZF1 = 177.0, 181.0
EN = open(bpy.path.abspath("//../Scripts/earnose.py")).read()
H = 0.5; Y0, Y1, Z0, Z1 = -14.0, 74.0, 96.0, 192.0; X_START = 20.0; FUSE_T = 2.5; SKULL_AIR = 1.0
POCKET, POCKET_D, KEY_CLR = 6.0, 3.2, 0.15

head = bpy.data.objects["RemixHead"]; pre = bpy.data.objects["RemixHead_presplit"]
assert head.mode == 'OBJECT'
for nm in ("RemixHead", "EarR_s", "EarL_s"):
    ob = bpy.data.objects[nm]; bk = bpy.data.objects.get(nm + "_precrease")
    if bk is None:
        bk = bpy.data.objects.new(nm + "_precrease", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
        bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
    else:
        old = ob.data; ob.data = bk.data.copy(); ob.data.name = nm; bpy.data.meshes.remove(old)

# side_field / cutter from earnose.py (same grid -> same C as the split used)
ns = dict(bpy=bpy, bmesh=bmesh, np=np, Vector=Vector, H=H, X_START=X_START, FUSE_T=FUSE_T, SKULL_AIR=SKULL_AIR, E_MIN=4)
for node in ast.parse(EN).body:
    if isinstance(node, ast.FunctionDef) and node.name in ("side_field", "cutter", "boolean", "dup"):
        exec(compile(ast.Module([node], []), "earnose", "exec"), ns)
ys = np.arange(Y0, Y1 + 1e-6, H); zs = np.arange(Z0, Z1 + 1e-6, H); ny, nz = len(ys), len(zs)
ns.update(ys=ys, zs=zs, ny=ny, nz=nz, bvh=BVHTree.FromObject(pre, bpy.context.evaluated_depsgraph_get()))
side_field, cutter, boolean, dup = ns["side_field"], ns["cutter"], ns["boolean"], ns["dup"]

P = np.array(CREASE); A = np.stack([np.ones(len(P)), P[:, 2]], 1)
cy = np.linalg.lstsq(A, P[:, 1], rcond=None)[0]; PC = P[:, 0].mean()       # yc(z) = cy0 + cy1 z, crease x
print("crease yc(z) =", cy.round(3), "x", round(PC, 2))


def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def new_cut(C):
    Z = zs[None, :]; Y = ys[:, None]; yc = cy[0] + cy[1] * Z
    w = ss((Y - (yc - BLEND)) / BLEND) * ss((Z - ZF0) / (ZF1 - ZF0))
    return np.minimum(C, (1 - w) * C + w * PC)


def sub_cutter(L, s, name, i0, j0):
    global_ys, global_zs = ns["ys"], ns["zs"]
    ns.update(ys=global_ys[i0:], zs=global_zs[j0:], ny=len(global_ys) - i0, nz=len(global_zs) - j0)
    ob = cutter(L, s, name); ns.update(ys=global_ys, zs=global_zs, ny=ny, nz=nz); return ob


def drop_slivers(ob):
    b = bmesh.new(); b.from_mesh(ob.data); seen = set(); kill = []
    for v0 in b.verts:
        if v0.index in seen: continue
        st = [v0]; seen.add(v0.index); cmp = []
        while st:
            q = st.pop(); cmp.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
        if len(cmp) < 500: kill += cmp
    bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(ob.data); b.free(); return len(kill)


def pocket_cube(key):
    """pocket cutter = glue key box grown back to pocket size about its own axes"""
    me = key.data; mw = key.matrix_world; V = [mw @ v.co for v in me.vertices]; c = sum(V, Vector()) / len(V)
    v0 = me.vertices[0]; axes = []
    for e in me.edges:
        if v0.index in e.vertices:
            o = e.vertices[1] if e.vertices[0] == v0.index else e.vertices[0]; axes.append(mw @ me.vertices[o].co - mw @ v0.co)
    axes.sort(key=lambda a: a.length)                  # 2 short (pocket - clr), 1 long (depth)
    if axes[0].cross(axes[1]).dot(axes[2]) < 0: axes[0] = -axes[0]     # mirrored keys: keep det > 0 (else cube inside out)
    sc = [POCKET / (POCKET - 2 * KEY_CLR)] * 2 + [2 * POCKET_D / (2 * POCKET_D - 0.2)]
    M = Matrix.Identity(4)
    for k in range(3): M.col[k][:3] = axes[k] * sc[k]
    M.col[3][:3] = c
    bpy.ops.mesh.primitive_cube_add(size=1); cb = bpy.context.active_object; cb.matrix_world = M; return cb


i0 = int(round((30 - Y0) / H)); j0 = int(round((176 - Z0) / H))
for s, nm, keys in ((1, "EarR_s", ("GlueKey5", "GlueKey6")), (-1, "EarL_s", ("GlueKey7", "GlueKey8"))):
    C, cls, fused, h0 = side_field(s)
    Cn = new_cut(C); d = C - Cn
    print(f"side {s:+d}: cut lowered max {d.max():.1f} mm over {(d > 0.01).sum()} cells")
    # ear: presplit ∩ cutter(Cn), key pockets
    ear = bpy.data.objects[nm]; cut = cutter(Cn, s, "_cutE")
    e = dup(pre, "_ear"); e.hide_set(False); boolean(e, cut, 'INTERSECT'); bpy.data.objects.remove(cut, do_unlink=True)
    for k in keys:
        cb = pocket_cube(bpy.data.objects[k]); boolean(e, cb, 'DIFFERENCE'); bpy.data.objects.remove(cb, do_unlink=True)
    print(nm, "slivers", drop_slivers(e))
    mats = list(ear.data.materials); old = ear.data; ear.data = e.data; ear.data.name = nm
    ear.data.materials.clear()
    for m in mats: ear.data.materials.append(m)
    bpy.data.objects.remove(e, do_unlink=True); bpy.data.meshes.remove(old)
    # head: remove slab above Cn where lowered (slab floor jumps above old cut elsewhere -> no coincident faces)
    L = np.where(d > 0.01, Cn, C + 0.3)[i0:, j0:]
    sl = sub_cutter(L, s, "_slab", i0, j0); boolean(head, sl, 'DIFFERENCE'); bpy.data.objects.remove(sl, do_unlink=True)
print("RemixHead slivers", drop_slivers(head))
for ob in (head, bpy.data.objects["EarR_s"], bpy.data.objects["EarL_s"]):
    b = bmesh.new(); b.from_mesh(ob.data)
    print(ob.name, "verts", len(b.verts), "nonmanifold", sum(1 for x in b.edges if not x.is_manifold), "vol", round(b.calc_volume(signed=True)))
    b.free()
