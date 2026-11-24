"""Flare the open end of extPipe into a larger rounded-rect opening.

Extrudes the existing outer + inner boundary loops along -Z with a smooth
S-curve (smoothstep) so the flare is tangent to the pipe at the start and
straight at the mouth. Wall thickness is kept constant; the end is capped,
with an optional flat lip (flange) around the mouth for adhesive. The bottom
on the +X side is optionally raised (stepped) to sit on a higher surface.

Run on the un-flared file (Exhaust_pre_flare.blend), not an already flared one.

Run in Blender's Text Editor with Exhaust.blend open, or headless:
  blender -b Exhaust.blend --python flare_opening.py -- --save
"""
import math
import sys

import bmesh
import bpy

# ---- parameters (mm) ----
OBJ_NAME = "extPipe"
INCH = 25.4
CENTER = (8.2, 32.2)              # XY center of current opening
WALL = 2.2
SRC_INNER = (12.0, 60.0, 3.0)     # current inner opening: width, length, corner R
DST_INNER_W = 1.5 * INCH          # target inner opening width
DST_INNER_L = 5.0 * INCH          # target inner opening length
DST_INNER_R = SRC_INNER[2] * DST_INNER_W / SRC_INNER[0]  # scale R proportionally
FLARE_LEN = 75.0                  # extrusion length along -Z
RINGS = 48                        # rings along the flare
END_Z_MAX = 45.0                  # boundary loops below this Z are the target end
FLANGE_W = 0.5 * INCH             # flat adhesive lip width out from outer wall (0 = none)
STEP_H = 0.125 * INCH             # +X side bottom raised this much (higher housing profile)
STEP_X = 25.0                     # step line: bottom at x >= STEP_X is raised (0 height = none)
FLANGE_T = WALL + STEP_H          # lip thickness on low side; top is one flat plane


def smoothstep(t):
    return t * t * (3.0 - 2.0 * t)


def shape(inner_w, inner_l, inner_r, outer):
    """Return (half_w, half_l, r) of the inner or outer rounded rect."""
    off = WALL if outer else 0.0
    return inner_w / 2 + off, inner_l / 2 + off, inner_r + off


def param_of(dx, dy, hw, hh, r):
    """Locate a point on a rounded rect: ('x', t, sign) / ('y', t, sign) / ('c', angle, sx, sy)."""
    sx = 1.0 if dx >= 0 else -1.0
    sy = 1.0 if dy >= 0 else -1.0
    ax, ay = hw - r, hh - r
    if abs(dx) <= ax:
        return ("x", dx / ax, sy)
    if abs(dy) <= ay:
        return ("y", dy / ay, sx)
    return ("c", math.atan2(dy - sy * ay, dx - sx * ax), sx, sy)


def eval_param(p, hw, hh, r):
    ax, ay = hw - r, hh - r
    if p[0] == "x":
        return p[1] * ax, p[2] * hh
    if p[0] == "y":
        return p[2] * hw, p[1] * ay
    _, a, sx, sy = p
    return sx * ax + r * math.cos(a), sy * ay + r * math.sin(a)


def boundary_loops(bm):
    bnd = {e for e in bm.edges if e.is_boundary}
    seen, loops = set(), []
    for e in bnd:
        for v in e.verts:
            if v in seen:
                continue
            comp, stack = [], [v]
            while stack:
                x = stack.pop()
                if x in seen:
                    continue
                seen.add(x)
                comp.append(x)
                stack.extend(le.other_vert(x) for le in x.link_edges if le in bnd)
            loops.append(comp)
    return loops


def angle_sorted(verts):
    cx, cy = CENTER
    return sorted(verts, key=lambda v: math.atan2(v.co.y - cy, v.co.x - cx))


def zipper_cap(bm, outer, inner):
    """Triangulate the ring between two angle-sorted closed loops."""
    cx, cy = CENTER
    ang = lambda v: math.atan2(v.co.y - cy, v.co.x - cx)
    no, ni = len(outer), len(inner)
    i = j = 0
    while i < no or j < ni:
        o0, o1 = outer[i % no], outer[(i + 1) % no]
        n0, n1 = inner[j % ni], inner[(j + 1) % ni]
        ao = ang(o1) + (2 * math.pi if i + 1 >= no else 0)
        an = ang(n1) + (2 * math.pi if j + 1 >= ni else 0)
        if j >= ni or (i < no and ao <= an):
            bm.faces.new((o0, o1, n0))
            i += 1
        else:
            bm.faces.new((o0, n1, n0))
            j += 1


def cut_step(obj, z_end):
    """Boolean away the bottom STEP_H on the x >= STEP_X side."""
    big = 1000.0
    cm = bpy.data.meshes.new("step_cutter")
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    lo, hi = (STEP_X, -big, z_end - 10.0), (big, big, z_end + STEP_H)
    for v in cbm.verts:
        v.co = [l if c < 0 else h for c, l, h in zip(v.co, lo, hi)]
    cbm.to_mesh(cm)
    cbm.free()
    cutter = bpy.data.objects.new("step_cutter", cm)
    bpy.context.scene.collection.objects.link(cutter)

    mod = obj.modifiers.new("step", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    dg = bpy.context.evaluated_depsgraph_get()
    new_me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.remove(mod)
    old_me = obj.data
    name = old_me.name
    obj.data = new_me
    bpy.data.meshes.remove(old_me)
    new_me.name = name
    bpy.data.objects.remove(cutter)
    bpy.data.meshes.remove(cm)


def main():
    obj = bpy.data.objects[OBJ_NAME]
    if obj.mode == "EDIT":
        with bpy.context.temp_override(object=obj, active_object=obj):
            bpy.ops.object.mode_set(mode="OBJECT")
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)

    loops = [l for l in boundary_loops(bm) if max(v.co.z for v in l) < END_Z_MAX]
    if len(loops) != 2:
        raise RuntimeError(f"expected 2 boundary loops at end, found {len(loops)}")
    loops.sort(key=lambda l: max(v.co.x for v in l) - min(v.co.x for v in l), reverse=True)

    z_start = sum(v.co.z for l in loops for v in l) / sum(len(l) for l in loops)
    z_end = z_start - FLARE_LEN
    cx, cy = CENTER

    last_rings = []
    for li, loop in enumerate(loops):
        outer = li == 0
        src = shape(*SRC_INNER, outer)
        dst = shape(DST_INNER_W, DST_INNER_L, DST_INNER_R, outer)
        loop = angle_sorted(loop)

        # per-vertex param on source shape + residual (faded out along flare)
        info, max_res = [], 0.0
        for v in loop:
            dx, dy = v.co.x - cx, v.co.y - cy
            p = param_of(dx, dy, *src)
            ex, ey = eval_param(p, *src)
            rx, ry = dx - ex, dy - ey
            max_res = max(max_res, math.hypot(rx, ry))
            info.append((p, rx, ry, v.co.z))
        print(f"{'outer' if outer else 'inner'} loop: {len(loop)} verts, max fit residual {max_res:.3f} mm")

        def add_ring(prev, shp, fade, z_of):
            ring = []
            for p, rx, ry, z0 in info:
                x, y = eval_param(p, *shp)
                ring.append(bm.verts.new((cx + x + rx * fade, cy + y + ry * fade, z_of(z0))))
            n = len(ring)
            for a in range(n):
                b = (a + 1) % n
                bm.faces.new((prev[a], prev[b], ring[b], ring[a]))
            return ring

        # outer wall stops at top of lip; inner wall runs to the mouth
        lip = outer and FLANGE_W > 0
        wall_end = z_end + FLANGE_T if lip else z_end
        span = (wall_end - z_start) / (z_end - z_start)
        prev = loop
        for k in range(1, RINGS + 1):
            t = k / RINGS
            s = smoothstep(t * span)
            shp = tuple(a + (b - a) * s for a, b in zip(src, dst))
            prev = add_ring(prev, shp, 1 - s, lambda z0: z0 + (wall_end - z0) * t)
        if lip:
            # flat lip: out along top face, then down to the mouth plane
            lip_shp = tuple(d + FLANGE_W for d in dst)
            prev = add_ring(prev, lip_shp, 0, lambda z0: wall_end)
            prev = add_ring(prev, lip_shp, 0, lambda z0: z_end)
        last_rings.append(prev)

    zipper_cap(bm, last_rings[0], last_rings[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    bm.to_mesh(me)
    bm.free()
    me.update()

    if FLANGE_W > 0 and STEP_H > 0:
        cut_step(obj, z_end)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()

    print(f"flare done: inner {DST_INNER_W:.2f} x {DST_INNER_L:.2f} mm (R{DST_INNER_R:.2f}), "
          f"outer {DST_INNER_W + 2 * WALL:.2f} x {DST_INNER_L + 2 * WALL:.2f} mm, "
          f"length {FLARE_LEN} mm, z {z_start:.2f} -> {z_end:.2f}, "
          f"lip {FLANGE_W:.1f} x {FLANGE_T:.1f} mm (step {STEP_H:.2f} at x>={STEP_X}), non-manifold edges: {nonman}")


main()

if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile()
