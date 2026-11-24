"""Shared params + helpers for 13Chime build scripts.
Units: mm (scene scale 0.001). X = width, Y = depth (−Y = front), Z = up.
"""
import math

import bpy
import bmesh

# --- base (mm) ---
SLAB_W, SLAB_D, SLAB_H = 114.0, 38.0, 6.0     # bottom step
STEP2_INSET = 4.0                             # mid step inset per side (X and Y)
STEP2_H = 5.0                                 # mid step height
STEP3_W, STEP3_D, STEP3_H = 98.0, 20.0, 24.0  # top step; front face holds "THE THIRTEENTH CHIME"
STEP3_Y = 0.0                                 # top step center offset in Y (+ = toward back)
CLOCK_T = 10.0                                # clock thickness (front+back)
CLEAR = 0.2                                   # clearance per side
SLOT_L = 76.0                                 # slot length (X)
SLOT_DEPTH = 10.0                             # slot depth from block top
SLOT_Y = 0.0                                  # slot offset in Y from top step center
EDGE_BEVEL = 0.6                              # outer edge chamfer, 0 = none

BASE_TOP = SLAB_H + STEP2_H + STEP3_H         # z of top step surface
SLOT_CY = STEP3_Y + SLOT_Y                    # slot center Y

# --- clock (mm) ---
CLOCK_R = 42.5                                # disc radius (85 mm dia)
CLOCK_GAP = 3.0                               # disc bottom height above base top
CLOCK_CZ = BASE_TOP + CLOCK_GAP + CLOCK_R     # disc center z
CLOCK_BACK_Y = SLOT_CY + CLOCK_T / 2          # clock back face y


def reset_collection(name):
    """Delete collection + its objects if present, create fresh, make active."""
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    bpy.context.view_layer.active_layer_collection = \
        bpy.context.view_layer.layer_collection.children[name]
    return coll


def box(name, w, d, h, x=0.0, y=0.0, z=0.0):
    """Box w/ bottom face at z."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, d, h)
    bpy.ops.object.transform_apply(scale=True)
    return o


def prism_xz(name, pts, y0, y1):
    """Extrude 2D outline (x, z) pts along Y from y0 to y1. pts CCW seen from front (−Y)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    front = [bm.verts.new((x, y0, z)) for x, z in pts]
    back = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[j], front[i], back[i], back[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def boolean(target, cutter, op):
    m = target.modifiers.new(op, "BOOLEAN")
    m.operation = op
    m.solver = "EXACT"
    m.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def bevel(o, width):
    if width <= 0:
        return
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = 1
    m.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


def cleanup(o):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.001)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def prism_xy(name, pts, z0, z1):
    """Extrude 2D outline (x, y) pts along Z from z0 to z1 (concave ok)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]
    hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(lo)
    bm.faces.new(hi)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def inset_polygon(pts, d):
    """Mitred offset of a CCW simple polygon; d > 0 shrinks. Valid while no edge collapses."""
    n = len(pts)
    out = []
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        lines = []
        for (px, py), (qx, qy) in (((ax, ay), (bx, by)), ((bx, by), (cx, cy))):
            ex, ey = qx - px, qy - py
            ln = (ex * ex + ey * ey) ** 0.5
            nx, ny = -ey / ln, ex / ln  # left normal = inward for CCW
            lines.append(((px + nx * d, py + ny * d), (ex, ey)))
        (p1, e1), (p2, e2) = lines
        den = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(den) < 1e-12:  # collinear
            out.append(p2)
            continue
        t = ((p2[0] - p1[0]) * e2[1] - (p2[1] - p1[1]) * e2[0]) / den
        out.append((p1[0] + e1[0] * t, p1[1] + e1[1] * t))
    return out


# --- name plate (mm) ---
NAMEPLATE_W, NAMEPLATE_H = 86.0, 18.0         # stands on table in front of base

# --- moon (mm) ---
MOON_R = 30.0                                 # 60 mm dia
MOON_DX, MOON_DZ = 38.0, 17.0                 # center offset from clock center (right, up)
MOON_CX, MOON_CZ = MOON_DX, CLOCK_CZ + MOON_DZ
MOON_T = 4.0                                  # thickness
POCKET_D = 0.2                                # glue pocket depth
POCKET_CLEAR = 0.2                            # pocket radius = clock radius + this
MOON_FRONT_Y = CLOCK_BACK_Y - POCKET_D        # moon front face; pocket floor = clock back
CRATER_D = 0.8                                # crater depth
CRATER_GAP = 0.8                              # min spacing to edges / pocket / each other / bat

# --- bat (mm) ---
BAT_SPAN = 44.0                               # wingtip to wingtip
BAT_T = 3.0                                   # thickness (sits on moon front)
BAT_TILT = -15.0                              # preferred tilt, deg (neg = clockwise, right wing down)
BAT_PEG_R = 1.6                               # crater radius under each peg
PEG_CLEAR = 0.15                              # peg sphere smaller than crater sphere by this
BAT_TARGET = (MOON_CX + 9.0, MOON_CZ + 10.0)  # preferred bat center (upper right of moon)
BAT_CLOCK_GAP = 1.0                           # min distance bat outline -> clock edge


def _quad(a, c, b, n=6):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in (i / n for i in range(n))]


def bat_outline_local():
    """CCW bat silhouette, centered on body, span BAT_SPAN. Wings swept up in a V w/ S-curved
    leading edge; trailing edge scalloped between finger tips."""
    head = [(0.0, 0.09), (0.02, 0.09), (0.04, 0.17), (0.055, 0.07), (0.08, 0.06)]
    tips = [(0.50, 0.33), (0.44, 0.15), (0.33, 0.05), (0.21, -0.03), (0.10, -0.06)]
    # leading edge S-curve: concave dip off the head, then convex hump out to the tip
    # (shared control direction at the join keeps it smooth)
    shoulder, join = head[-1], (0.26, 0.17)
    right = head + _quad(shoulder, (0.20, 0.08), join)[1:] + _quad(join, (0.35, 0.305), tips[0], n=10)
    for a, b in zip(tips, tips[1:]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(ex, ey)
        c = ((a[0] + b[0]) / 2 + 0.35 * ey, (a[1] + b[1]) / 2 - 0.35 * ex)  # bulge into wing
        right += _quad(a, c, b)
    right += [tips[-1], (0.05, -0.10), (0.0, -0.13)]
    left = [(-x, y) for x, y in reversed(right[1:-1])]
    return [(x * BAT_SPAN, y * BAT_SPAN) for x, y in reversed(right + left)]


def bat_pegs_local(outline):
    """Peg per wing at the thickest point of the mid wing (max distance to outline), mirrored."""
    best = max(((x * 0.25, y * 0.25) for x in range(int(BAT_SPAN * 0.6), int(BAT_SPAN * 1.8))
                for y in range(-40, 80)
                if point_in_poly((x * 0.25, y * 0.25), outline)),
               key=lambda p: dist_to_poly(p, outline))
    return [(-best[0], best[1]), best]


def _rot(pts, ang, cx, cz):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cz + x * s + y * c) for x, y in pts]


def point_in_poly(p, poly):
    x, y, inside = p[0], p[1], False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def dist_to_poly(p, poly):
    best = float("inf")
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = bx - ax, by - ay
        t = max(0.0, min(1.0, ((p[0] - ax) * ex + (p[1] - ay) * ey) / (ex * ex + ey * ey)))
        best = min(best, math.hypot(p[0] - ax - t * ex, p[1] - ay - t * ey))
    return best


def bat_placement():
    """Deterministic search near BAT_TARGET / BAT_TILT: pegs inside moon + outside glue pocket,
    bat clear of clock, pegs fully under bat. Returns (outline_xz, pegs_xz, cx, cz, ang)."""
    local = bat_outline_local()
    pegs_local = bat_pegs_local(local)
    assert all(dist_to_poly(p, local) >= BAT_PEG_R + 0.8 for p in pegs_local),         f"wing too thin for pegs ({dist_to_poly(pegs_local[1], local):.2f}); lower BAT_PEG_R or raise BAT_SPAN"
    pocket_r = CLOCK_R + POCKET_CLEAR
    best = None
    for dx in [i * 0.5 for i in range(-20, 21)]:
        for dz in [i * 0.5 for i in range(-20, 21)]:
            for deg in range(int(BAT_TILT) - 15, int(BAT_TILT) + 16, 3):
                cx, cz, ang = BAT_TARGET[0] + dx, BAT_TARGET[1] + dz, math.radians(deg)
                cost = dx * dx + dz * dz + ((deg - BAT_TILT) / 3) ** 2
                if best and cost >= best[0]:
                    continue
                pegs = _rot(pegs_local, ang, cx, cz)
                if any(math.hypot(px - MOON_CX, pz - MOON_CZ) > MOON_R - BAT_PEG_R - CRATER_GAP
                       or math.hypot(px, pz - CLOCK_CZ) < pocket_r + BAT_PEG_R + CRATER_GAP for px, pz in pegs):
                    continue
                outline = _rot(local, ang, cx, cz)
                if any(math.hypot(x, z - CLOCK_CZ) < CLOCK_R + BAT_CLOCK_GAP for x, z in outline):
                    continue
                best = (cost, outline, pegs, cx, cz, ang)
    assert best, "no valid bat placement; adjust BAT_TARGET / BAT_SPAN / BAT_TILT"
    return best[1:]


def prism_polys(name, polys, z0, z1):
    """Mesh object from shapely-side polys ({rings, tris}; see offset_13.to_polys) extruded z0..z1."""
    bm = bmesh.new()
    lo, hi = {}, {}

    def vert(cache, x, y, z):
        k = (round(x, 6), round(y, 6))
        if k not in cache:
            cache[k] = bm.verts.new((x, y, z))
        return cache[k]

    for p in polys:
        for t in p["tris"]:
            bm.faces.new([vert(lo, x, y, z0) for x, y in reversed(t)])
            bm.faces.new([vert(hi, x, y, z1) for x, y in t])
        for r in p["rings"]:
            n = len(r)
            for i in range(n):
                (xa, ya), (xb, yb) = r[i], r[(i + 1) % n]
                bm.faces.new((vert(lo, xa, ya, z0), vert(lo, xb, yb, z0),
                              vert(hi, xb, yb, z1), vert(hi, xa, ya, z1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o
