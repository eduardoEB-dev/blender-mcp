# Shared constants + helpers for Crown scripts (exec'd inside Blender; units mm, 1 BU = 1 mm).
# Layout: head center at origin, front = -Y, back = +Y (opening), bed = z0, printed upright (band edge on bed).
import bpy, bmesh, math
from mathutils import Vector

HEAD_A, HEAD_B = 71.0, 90.0      # inner oval semi-axes (X half-width, Y half-depth) -> ~508 mm perimeter (20")
OPEN = 51.0                      # back opening: gap between pin loops (2")
BAND_T = 3.0                     # radial thickness (rigid)
BAND_H = 15.0                    # band height (base band)
EDGE_R = 0.8                     # top/side edge round
BED_R = 0.4                      # bottom edge round (keep bed contact)
LOOP_RI, LOOP_RO = 2.25, 5.0     # bobby pin loop, vertical hole (pin slides down thru, parallel to scalp)
LOOP_OVL = 2.0                   # loop overlap into band end

# gold band (glued over base outer face; radial r measured from inner oval path)
CLR = 0.1                        # glue gap to base
WALL = 2.0                       # gold band wall (radial)
LIP = 1.2                        # lip thickness over base top edge
R0 = BAND_T + CLR; R1 = R0 + WALL  # gold band inner / outer face
ZL = BAND_H + CLR; ZT = ZL + LIP   # lip underside / top of base band cap
ZTOP = 22.0                      # gold band top (flat; leaf branch glue face)
TOP_R = 1.3                      # gold band quarter-round top rail (proud of R1)
END_GAP = 4.0                    # gold band stops this far (arc) from base band end (clears pin loops)

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

def wipe(name):
    o = bpy.data.objects.get(name)
    if o:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d and d.users == 0: bpy.data.meshes.remove(d)

def mesh_obj(name, bm, c):
    wipe(name)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o

# ---- head oval path, phi = 0 front (-Y), +phi toward +X, pi = back ----
def oval(phi):
    return Vector((HEAD_A * math.sin(phi), -HEAD_B * math.cos(phi), 0))

def oval_n(phi):                 # outward unit normal
    p = oval(phi)
    return Vector((p.x / HEAD_A ** 2, p.y / HEAD_B ** 2, 0)).normalized()

def oval_t(phi):                 # unit tangent, +phi direction
    return Vector((HEAD_A * math.cos(phi), HEAD_B * math.sin(phi), 0)).normalized()

def oval_ds(phi):                # arc length per radian
    return math.hypot(HEAD_A * math.cos(phi), HEAD_B * math.sin(phi))

def loop_center(pe):
    """Right-side pin loop center for band end phi pe: inner face flush w/ band inner face, overlaps end."""
    return oval(pe) + oval_n(pe) * LOOP_RO + oval_t(pe) * (LOOP_RO - LOOP_OVL)

def band_end():
    """Band end phi so gap between loops (inner-most x) = OPEN."""
    lo, hi = math.pi * 0.6, math.pi
    for _ in range(60):
        pe = (lo + hi) / 2
        lo, hi = (pe, hi) if 2 * (loop_center(pe).x - LOOP_RO) > OPEN else (lo, pe)
    return pe

def umap():
    """Build u <-> phi lookup; u = arc mm along gold band outer face (R1) from front center. Sets PHI_G."""
    global _ph, _cu, PHI_G
    pe = band_end(); PHI_G = pe - END_GAP / oval_ds(pe)
    _ph = [PHI_G * i / 2000 for i in range(2001)]
    _cu = [0.0]
    for a, b in zip(_ph, _ph[1:]):
        _cu.append(_cu[-1] + ((oval(b) + oval_n(b) * R1) - (oval(a) + oval_n(a) * R1)).length)

def uphi(u):
    import bisect
    s, au = (1 if u >= 0 else -1), abs(u)
    j = min(max(bisect.bisect_left(_cu, au), 1), len(_cu) - 1)
    f = (au - _cu[j - 1]) / max(_cu[j] - _cu[j - 1], 1e-9)
    return s * (_ph[j - 1] + (_ph[j] - _ph[j - 1]) * f)

def surf(u, v, r):
    """(u arc on gold band face, z, radial r from inner oval) -> 3D."""
    p = uphi(u); return oval(p) + oval_n(p) * r + Vector((0, 0, v))

def perimeter(n=4000):
    return sum((oval(2 * math.pi * (i + 1) / n) - oval(2 * math.pi * i / n)).length for i in range(n))

def arc_phis(p0, p1, n):
    """n+1 phis from p0..p1 spaced evenly by arc length."""
    m = 4000
    ph = [p0 + (p1 - p0) * i / m for i in range(m + 1)]
    cum = [0.0]
    for i in range(m): cum.append(cum[-1] + (oval(ph[i + 1]) - oval(ph[i])).length)
    out, j = [], 0
    for k in range(n + 1):
        s = cum[-1] * k / n
        while j < m - 1 and cum[j + 1] < s: j += 1
        f = (s - cum[j]) / max(cum[j + 1] - cum[j], 1e-9)
        out.append(ph[j] + (ph[j + 1] - ph[j]) * f)
    return out, cum[-1]

def rrect(t, h, r_top, r_bot, seg=4):
    """Rounded-rect cross-section (radial r in 0..t, z in 0..h), CCW, list of (r, z)."""
    pts = []
    for (cr, cz, rad, a0) in ((t - r_bot, r_bot, r_bot, -90), (t - r_top, h - r_top, r_top, 0),
                              (r_top, h - r_top, r_top, 90), (r_bot, r_bot, r_bot, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cr + rad * math.cos(a), cz + rad * math.sin(a)))
    return pts

def sweep(bm, frames, prof, cap=True):
    """frames: list of (origin, radial_dir); prof: [(r, z)] or one per frame (same vert count).
    Bridges profile rings, caps ends."""
    profs = prof if isinstance(prof[0][0], (list, tuple)) else [prof] * len(frames)
    rings = []
    for (o, n), pf in zip(frames, profs):
        rings.append([bm.verts.new(o + n * r + Vector((0, 0, z))) for r, z in pf])
    k = len(profs[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(k):
            bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    if cap:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return rings

def ring_tube(bm, c, ri, ro, h, r_top, r_bot, seg=48):
    """Vertical-axis rounded annulus at c (z 0..h): revolve rrect profile."""
    prof = [(ri + r, z) for r, z in rrect(ro - ri, h, r_top, r_bot)]
    frames = [(c, Vector((math.cos(2 * math.pi * i / seg), math.sin(2 * math.pi * i / seg), 0))) for i in range(seg)]
    rings = []
    for o, n in frames:
        rings.append([bm.verts.new(o + n * r + Vector((0, 0, z))) for r, z in prof])
    k = len(prof)
    for j in range(seg):
        a, b = rings[j], rings[(j + 1) % seg]
        for i in range(k):
            bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def tube(bm, pts, n_of, rad, k=12):
    """Tube along 3D pts; n_of(i) = surface normal for frame; rad(i) = radius, or (half-width, half-depth)
    for a flattened ribbon (width in surface, depth along normal). Capped ends."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = n_of(i); n = (n - t * n.dot(t)).normalized(); b = t.cross(n)
        r = rad(i); w, d = r if isinstance(r, tuple) else (r, r)
        rings.append([bm.verts.new(p + n * (d * math.cos(2 * math.pi * j / k)) + b * (w * math.sin(2 * math.pi * j / k)))
                      for j in range(k)])
    for a, c in zip(rings, rings[1:]):
        for j in range(k):
            bm.faces.new((a[j], a[(j + 1) % k], c[(j + 1) % k], c[j]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])

def svg_polys(path, steps=8):
    """Flatten first <path d> (M/L/C/Q/Z, absolute) of an SVG into polygons [(x, y)] (SVG coords, y down)."""
    import re
    d = re.search(r'<path[^>]* d="([^"]+)"', open(path, encoding="utf-8").read()).group(1)
    toks = re.findall(r'[MLCQZ]|-?\d*\.?\d+(?:e-?\d+)?', d)
    polys, cur, i, cmd, pos = [], [], 0, None, (0.0, 0.0)
    def num():
        nonlocal i; i += 1; return float(toks[i - 1])
    while i < len(toks):
        if toks[i].isalpha(): cmd = toks[i]; i += 1
        if cmd == 'M':
            if cur: polys.append(cur)
            pos = (num(), num()); cur = [pos]; cmd = 'L'
        elif cmd == 'L':
            pos = (num(), num()); cur.append(pos)
        elif cmd in 'CQ':
            pts = [pos] + [(num(), num()) for _ in range(3 if cmd == 'C' else 2)]
            for k in range(1, steps + 1):
                t = k / steps
                if cmd == 'C':
                    cur.append(tuple((1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*cc + t**3*e for a, b, cc, e in zip(*pts)))
                else:
                    cur.append(tuple((1-t)**2*a + 2*t*(1-t)*b + t*t*cc for a, b, cc in zip(*pts)))
            pos = pts[-1]
        elif cmd == 'Z':
            if cur: polys.append(cur); cur = []
            cmd = None
    if cur: polys.append(cur)
    return polys

def union(target, other, self_isect=False):
    m = target.modifiers.new("U", 'BOOLEAN'); m.operation = 'UNION'; m.object = other; m.solver = 'EXACT'
    m.use_self = self_isect
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    wipe(other.name)
