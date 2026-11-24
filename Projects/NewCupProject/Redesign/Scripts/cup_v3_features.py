"""Cup_v3 side lugs, pin holes, spigot socket (Blender).

Each feature is a profile (rho, dl) revolved around a radial axis at angle
`ang` (0 = front -Y, 90 = +X) and height zc. dl = height above the wall.
Near the wall the shape is bent onto the cylinder (weight w), so fillets sit
on the curved wall; fillets leave the wall at 10 deg for a clean boolean.
All holes round (accepted: their tops overhang).
The front spigot recess is a heightfield (recess_field.py -> grip_build).
"""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector
from cup_v3_body import fillet_polyline, OD, CAV_D, FLOOR_Z

R = OD / 2
EXIT = math.radians(10.0)
N = 96

# ---- spec -------------------------------------------------------------
LUG_ANGLES = (90, 270)
LUG_Z = 110.0
LUG_D = 12.0
LUG_PROUD = 3.0
LUG_FILLET = 1.5        # into the wall
LUG_FACE_R = 0.8        # face edge round
PIN_D = 5.0
PIN_DEPTH = 8.0         # from lug face
PIN_CH = 0.5
SOCKET_Z = 10.5         # through-hole into the cavity; bottom z 5.5, just above the floor (z 4 + R1)
SOCKET_D = 10.0         # snap lip bore (v2 concept: thin lip, the spigot's solid plug pops past it)
SOCKET_CS_D, SOCKET_CS_DEPTH = 10.1, 0.95   # 45 deg countersink: Spigot_v3 collar sits in it; lip starts at this depth
SOCKET_LIP = 0.8                            # lip thickness
SOCKET_CB_D = 11.6      # behind the lip, open to the cavity: the plug bead (Ø10.3) clicks in, plug back stays inside the wall


def lathe(name, ang, zc, prof, weight, n=N):
    """prof: [(rho, dl)] from axis to axis. Point -> a*d + t*u + z*(zc+v),
    u, v = rho cos/sin phi, d = R + dl - weight(dl) * (R - sqrt(R^2 - u^2))."""
    t = math.radians(ang)
    a = Vector((math.sin(t), -math.cos(t), 0))
    tu = Vector((math.cos(t), math.sin(t), 0))
    bm = bmesh.new()

    def pos(rho, dl, phi):
        u, v = rho * math.cos(phi), rho * math.sin(phi)
        d = R + dl - weight(dl) * (R - math.sqrt(R * R - u * u))
        return a * d + tu * u + Vector((0, 0, zc + v))

    rings = []
    for rho, dl in prof:
        if rho < 1e-9:
            rings.append([bm.verts.new(pos(0, dl, 0))])
        else:
            rings.append([bm.verts.new(pos(rho, dl, math.tau * k / n)) for k in range(n)])
    return _lathe_obj(name, bm, rings, n)


def _lathe_obj(name, bm, rings, n):
    for r0, r1 in zip(rings, rings[1:]):
        if len(r0) == 1 and len(r1) == 1:
            continue
        for k in range(n):
            j = (k + 1) % n
            if len(r0) == 1:
                bm.faces.new((r0[0], r1[k], r1[j]))
            elif len(r1) == 1:
                bm.faces.new((r0[k], r1[0], r0[j]))
            else:
                bm.faces.new((r0[k], r1[k], r1[j], r0[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _exit_corner(p_in, d_in, r, dl_end, sign):
    """Corner on the line (p_in, dir d_in) whose fillet r ends tangent to a
    line at `sign*EXIT` with its end point at dl_end. Returns corner, exit dir."""
    d_in = Vector(d_in).normalized()
    d_out = Vector((math.cos(EXIT), sign * math.sin(EXIT)))
    t = r * math.tan(d_in.angle(d_out) / 2)
    # corner c = p_in + k*d_in with c.dl + t*d_out.dl = dl_end
    k = (dl_end - t * d_out.y - p_in[1]) / d_in.y
    return Vector(p_in) + d_in * k, d_out


def lug_solid(ang):
    rf = LUG_D / 2
    c, out = _exit_corner((rf, LUG_PROUD), (0, -1), LUG_FILLET, 0.02, -1)
    # just past the wall crossing, then straight in: keeps the buried skirt
    # narrow (rho ~7.6) so it can't poke out of the cap rebate above
    far = c + out * ((c.y + 0.05) / math.sin(EXIT))
    prof = fillet_polyline([(0.0, LUG_PROUD, 0), (rf, LUG_PROUD, LUG_FACE_R),
                            (c.x, c.y, LUG_FILLET), (far.x, far.y, 0),
                            (far.x, -3.0, 0), (0.0, -3.0, 0)])
    return lug_solid_obj(ang, prof)


def lug_solid_obj(ang, prof):
    w = lambda dl: min(1.0, max(0.0, 1.0 - dl / LUG_PROUD))
    return lathe(f"_lug{ang}", ang, LUG_Z, prof, w)


def pin_hole(ang):
    face, r, c = LUG_PROUD, PIN_D / 2, PIN_CH
    prof = [(0.0, face - PIN_DEPTH), (r, face - PIN_DEPTH), (r, face - c),
            (r + c, face), (r + c + 1.0, face + 1.0), (0.0, face + 1.0)]
    return lathe(f"_pin{ang}", ang, LUG_Z, prof, lambda dl: 0.0)


class Field:
    """Bilinear lookup of the front face depth (s = arc mm at R, z): min over
    the heightfields given (recess cut, socket boss)."""

    def __init__(self, *npz):
        self.f = [(d["s"], d["z"], d["depth"]) for d in map(np.load, npz)]

    def __call__(self, s, z):
        out = []
        for ss, zz, h in self.f:
            fs = np.interp(s, ss, np.arange(len(ss)))
            fz = np.interp(z, zz, np.arange(len(zz)))
            i, j = min(int(fs), len(ss) - 2), min(int(fz), len(zz) - 2)
            a, b = fs - i, fz - j
            out.append(float((h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b)
                             + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b))
        return min(out)


def socket(field, n=N):
    """Round through-hole on a radial axis at the front (0 deg), SOCKET_Z,
    from the recess back face into the cavity: 45 deg countersink, thin snap
    lip, counterbore behind it open to the cavity. The cap above follows the
    local back face."""
    a = Vector((0, -1, 0))
    tu = Vector((1, 0, 0))
    d0 = R - field(0.0, SOCKET_Z)
    r = SOCKET_D / 2
    bm = bmesh.new()

    def face_d(u, v):
        d = d0
        for _ in range(3):                        # face radius at this (u, v)
            rf = R - field(R * math.atan2(u, d), SOCKET_Z + v)
            d = math.sqrt(max(rf * rf - u * u, 1.0))
        return d

    def ring(rho, rel=None, absd=None):
        if rho < 1e-9:
            d = absd if absd is not None else face_d(0, 0) + rel
            return [bm.verts.new(a * d + Vector((0, 0, SOCKET_Z)))]
        out = []
        for k in range(n):
            ph = math.tau * k / n
            u, v = rho * math.cos(ph), rho * math.sin(ph)
            d = absd if absd is not None else face_d(u, v) + rel
            out.append(bm.verts.new(a * d + tu * u + Vector((0, 0, SOCKET_Z + v))))
        return out

    bot = CAV_D / 2 - 1.5                        # past the cavity wall
    top = d0 - SOCKET_CS_DEPTH                   # lip front (countersink bottom)
    cb = top - SOCKET_LIP                        # lip back (bead catch)
    # the 45 deg countersink runs on past the face (no ring ON the face: a
    # ring lying on the heightfield makes boolean slivers)
    rc = SOCKET_CS_D / 2
    rings = [ring(0, absd=bot), ring(SOCKET_CB_D / 2, absd=bot), ring(SOCKET_CB_D / 2, absd=cb),
             ring(r, absd=cb), ring(r, absd=top), ring(rc, absd=top),
             ring(rc + SOCKET_CS_DEPTH + 1.5, absd=d0 + 1.5), ring(0, rel=1.5)]
    return _lathe_obj("_socket", bm, rings, n)


def info(field):
    rc = CAV_D / 2
    d0 = R - field(0.0, SOCKET_Z)
    return dict(
        lugs=dict(angles_deg=LUG_ANGLES, axis_z=LUG_Z, dia=LUG_D, proud=LUG_PROUD,
                  face_r=R + LUG_PROUD, fillet=LUG_FILLET, face_round=LUG_FACE_R,
                  z_span=(LUG_Z - LUG_D / 2, LUG_Z + LUG_D / 2)),
        pin_hole=dict(dia=PIN_D, depth=PIN_DEPTH, chamfer=PIN_CH,
                      bottom_r=R + LUG_PROUD - PIN_DEPTH,
                      wall_to_cavity=R + LUG_PROUD - PIN_DEPTH - rc),
        socket=dict(dia=SOCKET_D, through=True, axis_z=SOCKET_Z, lip=SOCKET_LIP,
                    countersink=(SOCKET_CS_D, SOCKET_CS_DEPTH), counterbore_d=SOCKET_CB_D,
                    face_r=round(d0, 3), length=round(d0 - rc, 3),
                    z_span=(SOCKET_Z - SOCKET_D / 2, SOCKET_Z + SOCKET_D / 2),
                    above_floor=SOCKET_Z - SOCKET_D / 2 - FLOOR_Z),
    )
