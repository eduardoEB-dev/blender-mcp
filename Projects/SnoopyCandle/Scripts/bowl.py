# Step 2: red dog bowl (candle stand) + white paw inlay. Objects "Bowl", "Paw" in collection "Parts".
# Bowl prints bottom-down (wide base on bed); peg hole has 45° cone ceiling (no bridge).
import bpy, bmesh, math
from mathutils import Vector, Matrix

P = "Parts"
H, RB, RT = BOWL_H, BOWL_BOT_R, BOWL_TOP_R
SEG = 192


BULGE_A = globals().get("BOWL_BULGE_A", 0.0)   # >0: convex wall, bump t^a (1-t)^b over 0..rim (0 at bottom edge + rim)
BULGE_PA, BULGE_PB = globals().get("BOWL_BULGE_P", (1.5, 2.25))   # peak t = a/(a+b) = 0.4
RIM_Z = H - BOWL_RIM_R


def R(z):  # outer wall radius at height z (rel. bowl bottom): cone + optional bulge
    r = RB + (RT - RB) * z / H
    t = z / RIM_Z
    if BULGE_A and 0 < t < 1:
        pk = BULGE_PA / (BULGE_PA + BULGE_PB)
        r += BULGE_A * (t ** BULGE_PA * (1 - t) ** BULGE_PB) / (pk ** BULGE_PA * (1 - pk) ** BULGE_PB)
    return r


def wall(off, z0, z1, n=60):  # sampled (R + off, z) points
    return [(R(z0 + (z1 - z0) * k / n) + off, z0 + (z1 - z0) * k / n) for k in range(n + 1)]


def lathe(name, prof, seg=SEG):
    """Revolve closed (r, z) profile around Z (z rel. bowl bottom); profile r=0 points land on the axis."""
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for i in range(seg):
        A, B = rings[i], rings[(i + 1) % seg]
        for j in range(n - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def arc_pts(c, r, a0, a1, n=8):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def cutter_cyl(name, r, depth, loc, rot):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    return o


def boolean(target, cutter, op):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


for n in ("Bowl", "Paw"):
    clear_obj(n)

# ---- bowl body (lathe): bottom chamfer -> taper wall -> rounded rim -> flat top -> pocket ----
rim_z = RIM_Z
prof = [(0, 0), (RB - BOWL_CHAMF, 0)] + wall(0, BOWL_CHAMF, rim_z)
prof += arc_pts((R(rim_z) - BOWL_RIM_R, rim_z), BOWL_RIM_R, 0, 90)[1:]
prof += [(POCKET_R + POCKET_CHAMF, H), (POCKET_R, H - POCKET_CHAMF), (POCKET_R, H - POCKET_DEPTH), (0, H - POCKET_DEPTH)]
bowl = lathe("Bowl", prof)

# ---- side slot grooves: 3 per side (+X, -X), arc segments w/ round ends ----
for side in (0, 180):
    for k in range(SLOT_N):
        zc = H / 2 + (k - (SLOT_N - 1) / 2) * SLOT_PITCH
        # stadium outline (s = arc length, z) w/ round ends, mapped onto cone; prism from (R - depth) to outside
        rc = R(zc); L = math.radians(SLOT_ARC) * rc; hr_ = SLOT_H / 2; Ls = L / 2 - hr_
        outline = [(Ls + hr_ * math.cos(t), zc + hr_ * math.sin(t)) for t in [math.pi * (i / 16 - 0.5) for i in range(17)]]
        outline += [(-Ls + hr_ * math.cos(t), zc + hr_ * math.sin(t)) for t in [math.pi * (i / 16 + 0.5) for i in range(17)]]
        bm = bmesh.new()
        inn, out = [], []
        for sv, z in outline:
            a = math.radians(side) + sv / rc
            ca, sa = math.cos(a), math.sin(a)
            inn.append(bm.verts.new(((R(z) - SLOT_DEPTH) * ca, (R(z) - SLOT_DEPTH) * sa, z)))
            out.append(bm.verts.new(((RB + 5 + BULGE_A) * ca, (RB + 5 + BULGE_A) * sa, z)))
        n = len(outline)
        for i in range(n):
            bm.faces.new((inn[i], inn[(i + 1) % n], out[(i + 1) % n], out[i]))
        caps = [bm.faces.new(inn[::-1]), bm.faces.new(out)]
        bmesh.ops.triangulate(bm, faces=caps)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("slot"); bm.to_mesh(me); bm.free()
        cut = bpy.data.objects.new("slot", me); bpy.context.scene.collection.objects.link(cut)
        boolean(bowl, cut, 'DIFFERENCE')

# ---- keyed peg hole (bottom): Ø(peg+clr) x peg h, 45° cone ceiling, key notch toward -Y ----
hr = BOWL_PEG_R + PEG_CLR
hh = BOWL_PEG_H + 0.5   # 0.5 glue/squeeze room
tip = globals().get("HOLE_TIP_R", 0.0)   # >0: cone truncated -> small flat bridge (shallow bowl keeps pocket floor)
hole = lathe("hole", [(0, -1), (hr, -1), (hr, hh), (tip, hh + hr - tip), (0, hh + hr - tip)], seg=96)
boolean(bowl, hole, 'DIFFERENCE')
kw, kd = PEG_KEY_W / 2 + PEG_CLR, PEG_KEY_D + PEG_CLR
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -(2 * hr - 1 + kd) / 2, (hh - 1) / 2))
key = bpy.context.active_object; key.scale = (2 * kw, kd + 1, hh + 1)   # y: hr-1 .. hr+kd, z: -1 .. hh
boolean(bowl, key, 'DIFFERENCE')

# ---- paw print: 2D outline (main pad + 4 toes) in local (u=x, v=z), extruded along -Y ----
# pad: rounded trapezoid-ish (3 lobes bottom feel) approximated w/ ellipses
PAW = [("pad", 0.0, -4.0, 9.5, 7.5),           # (name, u, v, half-w, half-h)
       ("t1", -10.5, 4.0, 3.3, 4.2), ("t2", -4.0, 9.0, 3.4, 4.4),
       ("t3", 4.0, 9.0, 3.4, 4.4), ("t4", 10.5, 4.0, 3.3, 4.2)]
TILT = [0, 25, 8, -8, -25]  # toe tilt (deg)


def svg_polys(path, width, smooth=3):
    """Closed M/c/l/z paths (potrace SVG) -> list of CCW (u, v) polygons, scaled to width, centered on 0."""
    import re
    src = open(path, encoding="utf-8").read()
    polys = []
    for d in re.findall(r'<path d="([^"]+)"', src):
        tok = re.findall(r'[MmCcLlZz]|-?\d+\.?\d*', d)
        pts, cur, cmd, i = [], (0.0, 0.0), None, 0
        while i < len(tok):
            if tok[i] in "MmCcLlZz":
                cmd = tok[i]; i += 1
                if cmd in "Zz": continue
            nums = lambda k: [float(x) for x in tok[i:i + k]]
            if cmd in "Mm":
                x, y = nums(2); cur = (x, y) if cmd == "M" else (cur[0] + x, cur[1] + y); pts.append(cur); i += 2
            elif cmd in "Ll":
                x, y = nums(2); cur = (x, y) if cmd == "L" else (cur[0] + x, cur[1] + y); pts.append(cur); i += 2
            elif cmd in "Cc":
                a = nums(6); o = cur if cmd == "c" else (0, 0)
                p1, p2, p3 = [(o[0] + a[k], o[1] + a[k + 1]) for k in (0, 2, 4)]
                for s in range(1, 7):
                    t = s / 6; m = 1 - t
                    pts.append(tuple(m**3 * cur[j] + 3 * m * m * t * p1[j] + 3 * m * t * t * p2[j] + t**3 * p3[j] for j in (0, 1)))
                cur = p3; i += 6
        # drop dup closing point, even spacing, light Laplacian smoothing (potrace bumps)
        if math.dist(pts[0], pts[-1]) < 1e-6: pts.pop()
        cum = [0.0]
        for a, b in zip(pts, pts[1:] + pts[:1]): cum.append(cum[-1] + math.dist(a, b))
        L = cum[-1]; n = max(48, int(L / 15)); res, k = [], 0
        for j in range(n):
            s = L * j / n
            while cum[k + 1] < s: k += 1
            a, b = pts[k], pts[(k + 1) % len(pts)]; f = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-9)
            res.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        for _ in range(smooth):
            res = [((res[j - 1][0] + 2 * res[j][0] + res[(j + 1) % n][0]) / 4,
                    (res[j - 1][1] + 2 * res[j][1] + res[(j + 1) % n][1]) / 4) for j in range(n)]
        polys.append(res)
    xs = [p[0] for q in polys for p in q]; ys = [p[1] for q in polys for p in q]
    sc = width / (max(xs) - min(xs)); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    out = []
    for q in polys:   # path y already up (potrace scale(.1,-.1)): v = +y
        q = [((x - cx) * sc, (y - cy) * sc) for x, y in q]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0: q.reverse()
        out.append(q)
    return out


PAW_SVG = globals().get("PAW_SVG")
PAW_POLYS = svg_polys(PAW_SVG, globals().get("PAW_W", 28.0)) if PAW_SVG else None


def poly_prism(poly, grow, y_in, y_out):
    """Prism of CCW (u, v) outline offset by grow, along -Y between radial depths y_in..y_out."""
    n = len(poly); q = []
    for j in range(n):
        a, b = poly[j - 1], poly[(j + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty)
        q.append((poly[j][0] + grow * ty / L, poly[j][1] - grow * tx / L))   # CCW -> right normal = outward
    bm = bmesh.new()
    lo = [bm.verts.new((u, -y_in, PAW_Z + v)) for u, v in q]
    hi = [bm.verts.new((u, -y_out, PAW_Z + v)) for u, v in q]
    for j in range(n):
        bm.faces.new((lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j]))
    caps = [bm.faces.new(lo), bm.faces.new(hi[::-1])]
    bmesh.ops.triangulate(bm, faces=caps)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("pp"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pp", me); bpy.context.scene.collection.objects.link(o)
    return o


def paw_solid(name, grow, y_in, y_out):
    """Union of elliptic prisms (or SVG pad prisms) between radial depths; grow = outline offset (mm)."""
    if PAW_POLYS:
        parts = [poly_prism(q, grow, y_in, y_out) for q in PAW_POLYS]
        base = parts[0]; base.name = name
        for o in parts[1:]:
            boolean(base, o, 'UNION')
        return base
    parts = []
    for (nm, u, v, a, b), t in zip(PAW, TILT):
        L = y_out - y_in
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=L, location=(u, -(y_in + y_out) / 2, PAW_Z + v),
                                            rotation=(math.pi / 2, math.radians(t), 0))
        o = bpy.context.active_object; o.scale = (a + grow, b + grow, 1)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        parts.append(o)
    base = parts[0]; base.name = name
    for o in parts[1:]:
        boolean(base, o, 'UNION')
    return base


yb = R(PAW_Z)   # bowl surface |y| at emblem center
# flat back (user 2026-11-01, like Spot): paw back + recess floor = one plane parallel to the wall tangent at the emblem
# center (normal NP, outward -y tilted by taper), placed so the recess is >= PAW_RECESS deep at its shallowest edge.
dR = (R(PAW_Z + 0.5) - R(PAW_Z - 0.5))
NP = Vector((0, -1, -dR)).normalized(); CP = Vector((0, -yb, PAW_Z))
pts = [(u, v) for q in (PAW_POLYS or [[(u + a * math.cos(t), v + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)]
                                      for _, u, v, a, b in PAW]) for u, v in q]
sd = min((Vector((u, -math.sqrt(R(PAW_Z + v) ** 2 - u * u), PAW_Z + v)) - CP).dot(NP) for u, v in pts)
FLOOR = sd - PAW_RECESS - PAW_CLR          # plane offset along NP from CP (recess floor)


def half_space(name, off):
    """box covering the emblem on the outer side of plane (CP + NP * off)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    w = NP.cross(Vector((1, 0, 0))).normalized(); M = Matrix((Vector((1, 0, 0)), w, NP)).transposed()
    for v in bm.verts:
        v.co = CP + NP * (off + 20 + v.co.z * 40) + M @ Vector((v.co.x * 80, v.co.y * 80, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# recess: outline + clr, flat floor at FLOOR
rec = paw_solid("rec", PAW_CLR, yb - 30, yb + 10)
boolean(rec, half_space("hs", FLOOR), 'INTERSECT')
boolean(bowl, rec, 'DIFFERENCE')

# paw inlay: outline exact, flat back at FLOOR + clr, top = wall + proud
paw = paw_solid("Paw", 0, yb - 30, yb + 10)
c = lathe("c", [(0, -1)] + wall(PAW_PROUD, -1, H + 1) + [(0, H + 1)])
boolean(paw, c, 'INTERSECT')
boolean(paw, half_space("hs", FLOOR + PAW_CLR), 'INTERSECT')
print(f"paw flat back: tilt {math.degrees(math.atan(dR)):.1f} deg, recess depth {-FLOOR:.2f}..{sd - FLOOR:.2f} (center..edge), paw thick {PAW_PROUD - FLOOR - PAW_CLR:.2f} max")

# ---- place bowl, collect, colors ----
bowl.location = paw.location = (0, BOWL_Y, BOWL_Z)   # all above built at origin, z rel. bowl bottom
link(bowl, P, "red"); link(paw, P, "white")
for n in ("L_Bowl",):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True); o.hide_render = True
jar = bpy.data.objects.get("L_Jar")
if jar:
    jar.location.z = OVERALL_H - POCKET_DEPTH + JAR_H / 2

for o in (bowl, paw):
    bm = bmesh.new(); bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    d = o.dimensions
    print(o.name, "dims", tuple(round(x, 1) for x in d), "non-manifold edges", nm, "vol", round(bm.calc_volume(), 0))
    bm.free()
