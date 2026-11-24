# Ears + nose split off RemixHead (user 2026-11-01: print ears + nose separately in black, eyes/mouth stay on head).
# Ears (Snoopy1 remix) hang free below z~133 and around their rim (1-4 mm gap skull <-> ear inner face); fused to skull only in
# a central patch (~y 5..55, z 136..190). Per side: ray map (y, z grid, rays from x 20 outward) -> cell = air / skull / gap / fused;
# cut surface C(y,z) = mid-gap where a gap exists, harmonic fill across the fused patch, just above skull elsewhere ->
# cutter solid (C .. x 100) -> ear = head ∩ cutter, head -= cutter. Glue face = C (hidden under ear, curved, exact fit both parts).
# Nose: flat cut y = NOSE_Y (muzzle around nose base sits at y -96..-97) -> flat back, prints face-up without supports.
# Keys: 6 x 6 pockets 3.2 deep each side along local glue-face normal + GlueKey 5.7 x 5.7 x 6.2 (collar pattern), 2 per joint.
# Rerun-safe: always starts from hidden RemixHead_presplit. DRY=1 -> print classification map only.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

DRY = globals().get("DRY", 0)
H = globals().get("GRID", 0.5)
Y0, Y1, Z0, Z1 = -14.0, 74.0, 96.0, 192.0
X_START = 20.0
FUSE_T = globals().get("FUSE_T", 2.5)       # single hit this far beyond skull estimate = ear fused on skull
SKULL_AIR = 1.0                             # cutter starts this far above exposed skull
NOSE_Y = globals().get("NOSE_Y", -97.0)
POCKET, POCKET_D, KEY_CLR = 6.0, 3.2, 0.15
E_MIN = globals().get("E_MIN", 4)           # 2-hit cells with < E_MIN 2-hit cells in 3x3 = sliver artefact

src = bpy.data.objects["RemixHead"]; assert src.mode == 'OBJECT'
bak = bpy.data.objects.get("RemixHead_presplit")
if not bak:
    bak = src.copy(); bak.data = src.data.copy(); bak.name = bak.data.name = "RemixHead_presplit"
    for c in src.users_collection: c.objects.link(bak)
    bak.hide_set(True); bak.hide_render = True
else:
    old = src.data; src.data = bak.data.copy(); bpy.data.meshes.remove(old)
src.data.name = "RemixHead"
for n in ("EarR_s", "EarL_s", "Nose") + tuple(f"GlueKey{i}" for i in range(5, 11)):
    clear_obj(n)
bvh = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get())

ys = np.arange(Y0, Y1 + 1e-6, H); zs = np.arange(Z0, Z1 + 1e-6, H); ny, nz = len(ys), len(zs)


def side_field(s):
    """returns C (ny, nz) cut level |x|, cls map"""
    HITS = [[None] * nz for _ in range(ny)]
    for i, y in enumerate(ys):
        for j, z in enumerate(zs):
            p = Vector((s * X_START, y, z)); d = Vector((s, 0, 0)); h = []
            for _ in range(10):
                r = bvh.ray_cast(p, d)
                if r[0] is None: break
                xv = abs(r[0][0])
                if not h or xv - h[-1] > 0.05: h.append(xv)
                p = r[0] + d * 0.02
            HITS[i][j] = h
    nh = np.array([[len(h) for h in row] for row in HITS])
    h0 = np.array([[h[0] if h else np.nan for h in row] for row in HITS])
    h1 = np.array([[h[1] if len(h) > 1 else np.nan for h in row] for row in HITS])
    h2 = np.array([[h[2] if len(h) > 2 else np.nan for h in row] for row in HITS])
    odd = nh % 2 == 1
    gap = odd & (nh >= 3)                        # skull exit, ear in, ...
    single = nh == 1
    ear_out = (~odd) & (nh >= 2)                 # starts in air: [ear in, ear out] or [head in, head out, ear in, ...]
    air = nh == 0

    def fill(val, known, iters=4000):
        v = np.where(known, val, np.nanmean(val[known])); k = known
        for _ in range(iters):
            p = np.pad(v, 1, mode="edge"); avg = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
            v = np.where(k, val, avg)
        return v

    known_s = gap.copy(); Sv = np.where(gap, h0, np.nan)
    for _ in range(3):
        S = fill(np.nan_to_num(Sv), known_s)
        sk = single & (h0 < S + FUSE_T)
        known_s = gap | sk; Sv = np.where(gap, h0, np.where(sk, h0, np.nan))
    S = fill(np.nan_to_num(Sv), known_s)
    region = (ys[:, None] > -10) & (ys[:, None] < 70) & (zs[None, :] > 100)
    fused = single & (h0 >= S + FUSE_T) & region
    skull = single & ~fused

    Ck = np.full((ny, nz), np.nan)
    Ck[gap] = (h0[gap] + h1[gap]) / 2
    two = ear_out & (nh == 2); Ck[two] = (X_START + h0[two]) / 2
    four = ear_out & (nh >= 4); Ck[four] = (h1[four] + h2[four]) / 2
    Ck[skull] = h0[skull] + SKULL_AIR
    Ck[air] = X_START + 10
    known = ~(fused | air)                    # air free too: fixed air value dragged cut down at ear top
    # isolated 2-hit cells (ray through a thin sliver next to gap/fused) got (X_START + h0)/2 ~ x 34 as a FIXED value ->
    # dragged harmonic fill of fused cells around them -> 5-12 mm glue-face spikes (user 2026-11-01, Bambu). Free them.
    p = np.pad(two, 1); n2 = sum(p[1 + a:ny + 1 + a, 1 + b:nz + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1))
    iso = two & (n2 < E_MIN); known &= ~iso
    if iso.any(): print(f"   side {s:+d}: {iso.sum()} isolated 2-hit cells freed")
    C = fill(np.nan_to_num(Ck), known, 6000)
    cls = np.full((ny, nz), "?", dtype="<U1")
    cls[air] = "."; cls[skull] = "s"; cls[gap] = "g"; cls[fused] = "F"; cls[two] = "e"; cls[four] = "4"
    return C, cls, fused, h0


def cutter(C, s, name):
    bm = bmesh.new(); V = {}
    for i in range(ny):
        for j in range(nz):
            V[0, i, j] = bm.verts.new((s * C[i, j], ys[i], zs[j])); V[1, i, j] = bm.verts.new((s * 100.0, ys[i], zs[j]))
    for L in (0, 1):
        for i in range(ny - 1):
            for j in range(nz - 1):
                bm.faces.new([V[L, i, j], V[L, i + 1, j], V[L, i + 1, j + 1], V[L, i, j + 1]])
    ring = [(i, 0) for i in range(ny)] + [(ny - 1, j) for j in range(1, nz)] + [(i, nz - 1) for i in range(ny - 2, -1, -1)] + [(0, j) for j in range(nz - 2, 0, -1)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        bm.faces.new([V[0, a[0], a[1]], V[0, b[0], b[1]], V[1, b[0], b[1]], V[1, a[0], a[1]]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if me.polygons[0].normal.x * s > 0 and False: pass
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    b = bmesh.new(); b.from_mesh(me)
    if b.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(b, faces=b.faces[:]); b.to_mesh(me)
    b.free(); return ob


def boolean(target, cut, op):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)


def dup(ob, name):
    d = ob.copy(); d.data = ob.data.copy(); d.name = d.data.name = name
    for c in ob.users_collection: c.objects.link(d)
    d.modifiers.clear(); return d


def stats(ob):
    b = bmesh.new(); b.from_mesh(ob.data)
    nm = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(signed=True)
    # components
    seen = set(); comps = []
    for f0 in b.verts:
        if f0.index in seen: continue
        st = [f0]; seen.add(f0.index); k = 0
        while st:
            q = st.pop(); k += 1
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
        comps.append(k)
    b.free(); return dict(vol=round(v), nonman=nm, comps=sorted(comps, reverse=True)[:5])


fields = {}
for s in (1, -1):
    C, cls, fused, h0 = side_field(s)
    fields[s] = (C, fused, h0)
    print(f"side {s:+d}: fused {fused.sum()} cells, gap {(cls == 'g').sum()}, C fused range {C[fused].min():.1f}..{C[fused].max():.1f}, pad (outer-C) min {(h0 - C)[fused].min():.1f} mean {(h0 - C)[fused].mean():.1f}")
    if s == 1 or DRY:
        st = int(round(4 / H))
        print("   z\\y " + "".join(f"{y:<4.0f}"[:2] for y in ys[::st]))
        for j in range(nz - 1, -1, -st):
            print(f"  {zs[j]:5.0f} " + "".join(cls[i, j] + " " for i in range(0, ny, st)))
if not DRY:  # never raise SystemExit: it quits Blender

    # ---- ears ----
    ears = {}
    for s, nm in ((1, "EarR_s"), (-1, "EarL_s")):
        cut = cutter(fields[s][0], s, "_cut" + nm)
        e = dup(src, nm); boolean(e, cut, 'INTERSECT'); boolean(src, cut, 'DIFFERENCE')
        bpy.data.objects.remove(cut, do_unlink=True); ears[s] = e
    # ---- nose ----
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (NOSE_Y - 140) / 2, 148)); nc = bpy.context.active_object
    nc.name = "_cutNose"; nc.scale = (50, 140 + NOSE_Y, 40); bpy.ops.object.transform_apply(scale=True)
    nose = dup(src, "Nose"); boolean(nose, nc, 'INTERSECT'); boolean(src, nc, 'DIFFERENCE'); bpy.data.objects.remove(nc, do_unlink=True)


    # ---- glue keys ----
    def key_frames():
        out = []
        for s in (1, -1):
            C, fused, _ = fields[s]
            I, J = np.nonzero(fused); P = np.stack([ys[I], zs[J]], 1); c = P.mean(0)
            w, U = np.linalg.eigh(np.cov((P - c).T)); ax = U[:, 1]
            for t in (-1, 1):
                q = c + t * KEY_SPREAD * ax
                i = int(round((q[0] - Y0) / H)); j = int(round((q[1] - Z0) / H))
                dCy = (C[i + 1, j] - C[i - 1, j]) / (2 * H); dCz = (C[i, j + 1] - C[i, j - 1]) / (2 * H)
                n = Vector((s, -s * dCy, -s * dCz)).normalized()       # outward (toward ear) normal of x = s*C(y,z)
                out.append((Vector((s * C[i, j], ys[i], zs[j])), n, (s, t)))
        for t in (-1, 1):
            out.append((Vector((t * NOSE_KEY_X, NOSE_Y, 148.0)), Vector((0, -1, 0)), ("nose", t)))
        return out


    KEY_SPREAD = globals().get("KEY_SPREAD", 11.0); NOSE_KEY_X = globals().get("NOSE_KEY_X", 6.5)
    kf = key_frames(); targets = {1: ears[1], -1: ears[-1], "nose": nose}
    kc = bpy.data.collections.get("Parts") or src.users_collection[0]
    for k, (p, n, (who, t)) in enumerate(kf):
        rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for ob in (src, targets[who]):
            bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.active_object
            c.matrix_world = Matrix.Translation(p) @ rot @ Matrix.Diagonal((POCKET, POCKET, 2 * POCKET_D, 1))
            boolean(ob, c, 'DIFFERENCE'); bpy.data.objects.remove(c, do_unlink=True)
        bpy.ops.mesh.primitive_cube_add(size=1); g = bpy.context.active_object
        g.matrix_world = Matrix.Translation(p) @ rot @ Matrix.Diagonal((POCKET - 2 * KEY_CLR, POCKET - 2 * KEY_CLR, 2 * POCKET_D - 0.2, 1))
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        g.name = g.data.name = f"GlueKey{5 + k}"; link(g, kc.name, "black"); g.hide_set(True)
        print(g.name, "at", tuple(round(v, 1) for v in p), "n", tuple(round(v, 2) for v in n))

    for ob in (ears[1], ears[-1], nose):
        link(ob, kc.name, "black")
        ob.data.materials.clear()
        blk = bpy.data.objects["Collar"].active_material
        if blk: ob.data.materials.append(blk)
    for ob in (src, ears[1], ears[-1], nose):    # drop boolean slivers (loose bits < 500 verts)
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
        bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(ob.data); b.free()
        print(ob.name, "slivers removed", len(kill), "verts")
    for ob in (src, ears[1], ears[-1], nose):
        P =np.array([v.co[:] for v in ob.data.vertices]) if ob.data.vertices else np.zeros((1, 3))
        print(ob.name, stats(ob), "bbox", P.min(0).round(1), P.max(0).round(1))
