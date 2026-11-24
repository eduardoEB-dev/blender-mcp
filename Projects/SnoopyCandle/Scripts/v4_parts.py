# V4 (user 2026-11-04): black swaps on the head plate mark the white even at 900 flush -> eyes + mouth become separate black
# prints, head plate = white only. Head orientation + cut unchanged. From hidden RemixHead_precolor: eyes = flat-back plugs
# (straight prism along best-fit ring normal, flat pocket floor, print dome up); mouth groove = same 1.2 radial cut as V3,
# part = flat strip from svgparts/mouth_flat.json (mouth_develop.py) that bends in + glues, 1.0 proud = V3 bead. head_hole rerun.
# Exports STL/V4/. Run headless on SnoopyCandle_V4.blend. Never raise SystemExit.
import bpy, bmesh, json, os
import numpy as np
from mathutils import Vector, Matrix

SCR = bpy.path.abspath("//../Scripts")
OUTDIR = bpy.path.abspath("//../STL/V4")
CLR = 0.12          # part inset per side
EYE_DEPTH = 1.2     # pocket floor below lowest skin point of ring
EYE_OUT = 8.0
M_DEPTH, M_OUT = 1.2, 3.0
M_T = 2.2           # strip thickness = groove 1.2 + bead 1.0
M_ROWS = [(0.0, CLR + 0.12), (0.3, CLR), (1.8, CLR), (M_T, CLR + 0.4)]   # (z, inset): bed-side relief, walls, top chamfer ~ bead
J = json.load(open(os.path.join(SCR, "svgparts", "outlines.json")))
col_parts = None


def link(name, b):
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    ob = bpy.data.objects.new(name, me); col_parts.objects.link(ob)
    return ob


def boolean(ob, cutter, op):
    m = ob.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'MANIFOLD'
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier=m.name)


def stats(ob):
    b = bmesh.new(); b.from_mesh(ob.data)
    r = len(b.verts), b.calc_volume(), sum(not e.is_manifold for e in b.edges); b.free()
    return f"verts {r[0]} vol {r[1]:.1f} nonmanifold {r[2]}"


def cap(uv):                                    # triangle index list for a closed 2D ring
    t = bmesh.new(); tv = [t.verts.new((u, v, 0)) for u, v in uv]
    for i in range(len(tv)):
        t.edges.new((tv[i], tv[(i + 1) % len(tv)]))
    t.verts.index_update()
    tri = bmesh.ops.triangle_fill(t, use_beauty=True, use_dissolve=False, edges=t.edges[:])["geom"]
    out = [tuple(v.index for v in f.verts) for f in tri if isinstance(f, bmesh.types.BMFace)]
    t.free(); return out


def skin(rows, caps):                           # rows = list of equal-length 3D rings -> closed bmesh
    n = len(rows[0]); b = bmesh.new()
    V = [[b.verts.new(tuple(p)) for p in r] for r in rows]
    for a, c in zip(V[:-1], V[1:]):
        for i in range(n):
            j = (i + 1) % n; b.faces.new((a[i], a[j], c[j], c[i]))
    for c in caps[0]:
        b.faces.new([V[0][k] for k in c])
    for c in caps[1]:
        b.faces.new([V[-1][k] for k in reversed(c)])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    return b


def inset2(q, d):                               # offset closed 2D ring inward by d; reports folded edges
    s = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.c_[-t[:, 1], t[:, 0]] * np.sign(s)
    r = q + n * d
    e0 = np.roll(q, -1, 0) - q; e1 = np.roll(r, -1, 0) - r
    return r, int((np.sum(e0 * e1, 1) <= 0).sum())


def eye(key, nm, head, bk):
    R = J[key][0]; P = np.array(R["p"]); D = np.array(R["dir"])[0]
    c = P.mean(0); N = np.linalg.svd(P - c)[2][2]; N *= np.sign(N @ D)
    e1 = np.cross(N, (0, 0, 1.0)); e1 /= np.linalg.norm(e1); e2 = np.cross(N, e1)
    q = np.c_[(P - c) @ e1, (P - c) @ e2]
    s = P @ N; floor = s.min() - EYE_DEPTH
    caps = cap(q)

    def prism(name, q2):
        base = c + np.outer(q2[:, 0], e1) + np.outer(q2[:, 1], e2)
        return link(name, skin([base + np.outer(s.max() + EYE_OUT - base @ N, N), base + np.outer(floor - base @ N, N)], (caps, caps)))
    cut = prism("_cut_" + key, q)
    ins, fold = inset2(q, CLR)
    pc = prism("_pc_" + key, ins)
    part = bpy.data.objects.new(nm, bk.data.copy()); part.data.name = nm; col_parts.objects.link(part)
    part.matrix_world = head.matrix_world.copy(); part.color = (0.03, 0.03, 0.03, 1)
    boolean(part, pc, 'INTERSECT')
    boolean(head, cut, 'DIFFERENCE')
    part["print_up"] = tuple(N); part["floor"] = float(floor)
    print(f"{nm}: N {N.round(3)} angle to svg dir {np.degrees(np.arccos(np.clip(N @ D, -1, 1))):.1f} ring spread {np.ptp(s):.2f} "
          f"pocket depth at ring {EYE_DEPTH:.1f}-{s.max() - floor:.2f} folds {fold} | {stats(part)}")
    for o in (cut, pc):
        me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)


def mouth_groove(head):
    R = J["Smile"][0]; P = np.array(R["p"]); D = np.array(R["dir"]); uv = np.array(R["uv"])
    caps = cap(uv)
    b = skin([P + D * M_OUT, P - D * M_DEPTH], (caps, caps))
    cut = link("_cut_mouth", b)
    boolean(head, cut, 'DIFFERENCE')
    me = cut.data; bpy.data.objects.remove(cut); bpy.data.meshes.remove(me)


def mouth_strip():
    q = np.array(json.load(open(os.path.join(SCR, "svgparts", "mouth_flat.json")))["p"])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]            # uniform 0.25 ring, light smooth
    n = int(L[-1] / 0.25); t = np.linspace(0, L[-1], n, endpoint=False)
    qc = np.vstack([q, q[:1]]); q = np.c_[np.interp(t, L, qc[:, 0]), np.interp(t, L, qc[:, 1])]
    k = np.exp(-.5 * (np.arange(-12, 13) / 4.0) ** 2); k /= k.sum()
    q = np.c_[[np.convolve(np.r_[q[-12:, i], q[:, i], q[:12, i]], k, "valid") for i in range(2)]].T
    rows, caps, folds = [], [], 0
    for z, d in M_ROWS:
        r, f = inset2(q, d); folds += f
        rows.append(np.c_[r, np.full(n, z)])
    caps = (cap(rows[0][:, :2]), cap(rows[-1][:, :2]))
    ob = link("Mouth_p", skin(rows, caps)); ob.color = (0.03, 0.03, 0.03, 1)
    ob.location = (0, -130, 0)
    print(f"Mouth_p: ring {n} folds {folds} size {np.ptp(rows[1][:, :2], axis=0).round(1)} | {stats(ob)}")


head = bpy.data.objects["RemixHead"]
bk = bpy.data.objects["RemixHead_precolor"]
col_parts = head.users_collection[0]
if bpy.context.object and bpy.context.object.mode == 'EDIT':
    bpy.ops.object.mode_set(mode='OBJECT')
old = head.data; head.data = bk.data.copy(); head.data.name = "RemixHead"; bpy.data.meshes.remove(old)
if "dowel_hole" in head:
    del head["dowel_hole"]
for nm in ("EyeL_c", "EyeR_c", "EyeL_p", "EyeR_p", "Mouth_p"):
    o = bpy.data.objects.get(nm)
    if o:
        me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
sm = bpy.data.objects.get("Smile_c")
if sm:
    sm.name = "Mouth_bent_preview"                     # V3 solid: shows strip once bent in, not exported
eye("EyeL", "EyeL_p", head, bk)
eye("EyeR", "EyeR_p", head, bk)
mouth_groove(head)
mouth_strip()

exec(open(os.path.join(SCR, "snoopy_lib.py"), encoding="utf-8").read().split("def ")[0], globals())
exec(open(os.path.join(SCR, "head_hole.py"), encoding="utf-8").read(), globals())
print(result)
print("RemixHead", stats(head))

exec(open(os.path.join(SCR, "safe_tri.py"), encoding="utf-8").read(), globals())
os.makedirs(OUTDIR, exist_ok=True)


def export(src, fn, up=None):
    ob = src.copy(); ob.data = src.data.copy(); ob.name = "_exp"; bpy.context.scene.collection.objects.link(ob)
    ob.data.transform(src.matrix_world); ob.matrix_world = Matrix.Identity(4)
    if up is not None:
        me = ob.data; me.transform(Vector(up).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4())
        me.transform(Matrix.Translation((0, 0, -min(v.co.z for v in me.vertices))))
    b = bmesh.new(); b.from_mesh(ob.data); safe_tri(b); b.to_mesh(ob.data); b.free()
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=os.path.join(OUTDIR, fn), export_selected_objects=True, apply_modifiers=True)
    me = ob.data; bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)


export(head, "Head.stl")
export(bpy.data.objects["EyeL_p"], "EyeL.stl", bpy.data.objects["EyeL_p"]["print_up"])
export(bpy.data.objects["EyeR_p"], "EyeR.stl", bpy.data.objects["EyeR_p"]["print_up"])
export(bpy.data.objects["Mouth_p"], "Mouth.stl")
bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
