"""Cup_v3 body: revolved profile + can detents (Blender).

All mm. Axis = Z, bottom on bed at z=0. Angles: 0 = front (-Y, spigot), 90 = +X.
Profile corners carry fillet radii; nothing sharp except the bed edge.
"""
import math
import bpy, bmesh
from mathutils import Vector

# ---- spec -------------------------------------------------------------
OD = 82.0
H = 124.5
CAV_D = 67.5               # can 66.2 + 1.3
FLOOR_Z = 4.0              # thin base like the old Cup.stl (3.8)
CAV_DEPTH = H - FLOOR_Z    # 120.5
FLOOR_FILLET = 1.0
RIM_R = 1.0                # cavity mouth edge
REBATE_IN = 2.0            # outer cap rebate
REBATE_H = 6.0
REBATE_R = 0.8
FOOT_R = 4.0               # bottom outer round, runs to 45 deg
FOOT_D = 78.0              # dia at bed
GROOVE_Z = 101.0           # colour-change 90 deg V
GROOVE_W = 1.2             # -> 0.6 deep
GROOVE_R = 0.3
DET_ANGLES = (45, 135, 225, 315)
DET_Z = H - 15.0           # 109.5
DET_PROUD = 0.6            # holds the can when tipped (0.05 radial left to a D66.2 can)
DET_R = 2.0                # rib section radius
DET_LEN = 10.0             # visible length
DET_CAP = 1.5              # end caps stretched in z: lower end meets the wall at
                           # ~34 deg from vertical (a round R2 end would overhang)
SEGS = 720


def fillet_polyline(pts, n_arc=12):
    """pts: [(r, z, radius)], open polyline; round each interior corner."""
    out = [pts[0][:2]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = (Vector(pts[k][:2]) for k in (i - 1, i, i + 1))
        rad = pts[i][2]
        if rad <= 0:
            out.append(tuple(p1))
            continue
        a, b = (p0 - p1).normalized(), (p2 - p1).normalized()
        ang = a.angle(b)
        t = rad / math.tan(ang / 2)
        ta, tb = p1 + a * t, p1 + b * t
        c = p1 + (a + b).normalized() * (rad / math.sin(ang / 2))
        a0 = math.atan2(ta.y - c.y, ta.x - c.x)
        a1 = math.atan2(tb.y - c.y, tb.x - c.x)
        da = (a1 - a0 + math.pi) % math.tau - math.pi
        for k in range(n_arc + 1):
            aa = a0 + da * k / n_arc
            out.append((c.x + rad * math.cos(aa), c.y + rad * math.sin(aa)))
    out.append(pts[-1][:2])
    return out


def profile():
    """Open (r, z) outline from the bed centre round to the floor centre."""
    R, rc = OD / 2, CAV_D / 2
    rr = R - REBATE_IN
    hw = GROOVE_W / 2
    zf = H - REBATE_H
    corners = [
        (0.0, 0.0, 0),
        (FOOT_D / 2, 0.0, 0),                  # bed edge (stays on the bed)
        (R, R - FOOT_D / 2, FOOT_R),            # 45 deg line meets the wall
        (R, GROOVE_Z - hw, GROOVE_R),
        (R - hw, GROOVE_Z, GROOVE_R),
        (R, GROOVE_Z + hw, GROOVE_R),
        (R, zf, REBATE_R),                      # cap rebate shoulder
        (rr, zf, REBATE_R),
        (rr, H, REBATE_R),
        (rc, H, RIM_R),
        (rc, FLOOR_Z, FLOOR_FILLET),
        (0.0, FLOOR_Z, 0),
    ]
    foot_arc_top = (R - FOOT_D / 2) + FOOT_R * math.tan(math.radians(22.5))
    return fillet_polyline(corners), dict(foot_arc_top=round(foot_arc_top, 3),
                                          rebate_d=2 * rr, rebate_z=(zf, H),
                                          cavity_depth=CAV_DEPTH)


def revolve(name, pts, segs=SEGS):
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in pts]
    for i in range(len(vs) - 1):
        bm.edges.new((vs[i], vs[i + 1]))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1),
                   angle=math.tau, steps=segs, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)  # spin seam drift + poles
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def detent(name, ang):
    """Vertical capsule rib, DET_PROUD into the cavity."""
    straight = DET_LEN - 2 * DET_CAP * math.sqrt(DET_R**2 - (DET_R - DET_PROUD)**2)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=DET_R)
    for v in bm.verts:
        if abs(v.co.z) > 1e-6:          # equator ring stays mid-way
            v.co.z = math.copysign(straight / 2 + abs(v.co.z) * DET_CAP, v.co.z)
    rc = CAV_D / 2 - DET_PROUD + DET_R
    t = math.radians(ang)
    bmesh.ops.translate(bm, verts=bm.verts,
                        vec=(rc * math.sin(t), -rc * math.cos(t), DET_Z))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def boolean(target, cutter, op):
    m = target.modifiers.new("b", "BOOLEAN")
    m.operation, m.solver, m.object = op, "EXACT", cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)


def build_body():
    pts, info = profile()
    body = revolve("Cup_v3_Body", pts)
    for a in DET_ANGLES:
        d = detent(f"_det{a}", a)
        boolean(body, d, "UNION")
        bpy.data.objects.remove(d)
    return body, pts, info
