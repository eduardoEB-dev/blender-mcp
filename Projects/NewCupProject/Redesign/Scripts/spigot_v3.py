"""Spigot_v3: snap-on push-button spigot for Cup_v3 (headless Blender).

Concept from the v2 BLU spigot + the jug photo (not a copy): D-shaped housing
with a macaroon front and a pop-out button, round neck, front 6.5 past the
cup wall (v2 BLU: 6.63), spout angled forward underneath. Pops on like v2:
solid plug with a flat back, 45 deg collar into the cup's countersink, groove
round the cup's thin lip, bead clicks in behind it (cup_v3_features.socket);
the back stays inside the wall, nothing pokes into the can space.

Local frame: u = out from the recess face (along -Y), x = sideways, zp = up
from the hole axis. Built in the assembled position on Cup_v3; the STL is
exported in print orientation (flat back on the bed, face up, no supports:
everything widens at 45 deg or less going up).

blender -b Cup_v3.blend --python Scripts/spigot_v3.py -- <Redesign dir>
"""
import sys, os, math
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cup_v3_features as F

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(HERE, "..")
R0 = 41.0 - 4.25                # recess back face radius at the hole
Z0 = F.SOCKET_Z                 # hole axis
N = 96

# ---- spec -------------------------------------------------------------
BODY_R = 5.0                    # neck Ø10 from the collar to the housing
FLARE_R, FLARE_U = 5.4, 4.25    # neck flares to r FLARE_R from FLARE_U to the housing back
D_R, D_H, D_RC = 8.0, 5.5, 1.5  # D housing: top radius, bottom below axis, corner R
D_CH = 0.4                      # front edge chamfer
# macaroon front (user): face edge at FACE_E, pillow domes up by insets, the
# button pops out of it 0.3 (user, pressable look): straight side BTN_LIFT, then a dome
D_U1 = 10.75                                                  # button apex (r 47.5: 6.5 past the cup wall, user)
BTN_LIFT, BTN_DOME = 0.1, 0.2
PILLOW = ((0.9, 0.35), (1.6, 0.6), (2.5, 0.8), (3.5, 0.9))   # (inset, rise above FACE_E)
BTN_TOP = D_U1 - BTN_LIFT - BTN_DOME                          # pillow top (face pushed back for the button)
FACE_E = BTN_TOP - PILLOW[-1][1]
D_RIM = 1.2                     # full-size front rim; behind it the housing tapers back at 45 deg
D_TAPER = D_R - FLARE_R          # inset at the housing back (top arc meets the flare)
D_U0 = FACE_E - D_RIM - D_TAPER  # housing back
BTN_R, BTN_W, BTN_D = 3.6, 0.6, 0.4  # button ring groove on the face
# outlet: smaller cylinder off the underside of the main tube at 45 deg,
# forward-down; end cut vertical (opening faces forward, jug photo)
SP_R, SP_BORE, SP_ANG = 2.0, 0.9, 45.0
SP_Z0, SP_Z = -1.0, -9.5        # axis starts inside the tube / lowest point (cup z 1.0)
# plug (u < 0, in the cup wall), against cup_v3_features socket
COL_R = F.SOCKET_CS_D / 2 + F.SOCKET_CS_DEPTH - 0.1   # collar r at the face (0.1 in the countersink)
GROOVE_R = F.SOCKET_D / 2 - 0.08    # round the lip
LIP_U0 = -F.SOCKET_CS_DEPTH          # lip front / back
LIP_U1 = LIP_U0 - F.SOCKET_LIP - 0.05
BEAD_R, BEAD_L = 5.15, 0.25          # Ø10.3 bead: 0.15 past the Ø10 lip (v2 ~0.14), flat catch
BACK_U = LIP_U1 - BEAD_L - (BEAD_R - 4.75)   # 45 deg lead-in to r 4.75, flat back (cavity at u -3.0)
CORE_R = 3.0                        # hollow core from the back (lets the plug flex), 45 deg roof


def P(x, u, zp):
    return Vector((x, -(R0 + u), Z0 + zp))


def obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lathe(name, prof, n=N):
    """prof [(r, u)] revolved about the hole axis; from axis to axis, or a
    closed ring profile (last point joins the first)."""
    bm = bmesh.new()
    rings = []
    for r, u in prof:
        if r < 1e-9:
            rings.append([bm.verts.new(P(0, u, 0))])
        else:
            rings.append([bm.verts.new(P(r * math.cos(t), u, r * math.sin(t)))
                          for t in (math.tau * (k + 0.5) / n for k in range(n))])   # half step: no vertex on the slot faces
    pairs = list(zip(rings, rings[1:]))
    if prof[0][0] > 1e-9 and prof[-1][0] > 1e-9:
        pairs.append((rings[-1], rings[0]))
    for a, b in pairs:
        for k in range(n):
            j = (k + 1) % n
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[k], b[0], a[j]))
            else:
                bm.faces.new((a[k], b[k], b[j], a[j]))
    return obj(name, bm)


def loft(name, rings_pts):
    """rings_pts: list of closed point lists (same count) -> capped solid."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in ring] for ring in rings_pts]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], b[k], b[j], a[j]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return obj(name, bm)


def d_outline(i=0.0, na=32):
    """D shape (x, zp): semicircle top, flat bottom with rounded corners."""
    r, h, rc = D_R - i, D_H - i, max(D_RC - i, 0.3)
    pts = [(r * math.cos(t), r * math.sin(t)) for t in (math.pi * k / na for k in range(na + 1))]
    pts += [(-r, -h + rc)]
    pts += [(-r + rc + rc * math.cos(t), -h + rc + rc * math.sin(t))
            for t in (math.pi + 0.5 * math.pi * k / 8 for k in range(1, 9))]
    pts += [(r - rc + rc * math.cos(t), -h + rc + rc * math.sin(t))
            for t in (1.5 * math.pi + 0.5 * math.pi * k / 8 for k in range(0, 8))]
    pts += [(r, -h + rc)]
    return pts


def housing():
    t, a, b = d_outline(D_TAPER), d_outline(), d_outline(D_CH)
    return loft("_housing", [[P(x, D_U0, z) for x, z in t],
                             [P(x, FACE_E - D_RIM, z) for x, z in a],
                             [P(x, FACE_E - D_CH, z) for x, z in a],
                             [P(x, FACE_E, z) for x, z in b]] +
                [[P(x, FACE_E + du, z) for x, z in d_outline(i)] for i, du in PILLOW])


def button():
    """Button inside the ring groove: straight side, then quarter-ellipse dome to D_U1."""
    b, r = BTN_TOP + BTN_LIFT, BTN_R + 0.2     # 0.2 wider: the groove trims the side (no coincident faces)
    prof = [(0, BTN_TOP - 1.0), (r, BTN_TOP - 1.0)]
    prof += [(r * math.cos(t), b + BTN_DOME * math.sin(t))
             for t in (0.5 * math.pi * k / 12 for k in range(12))]
    return lathe("_button", prof + [(0, D_U1)])


def outlet(r=SP_R, name="_outlet", n=64, extra=0.0):
    """Cylinder radius r, axis SP_ANG from vertical going forward-down; the
    end is cut VERTICAL on the housing face plane (opening faces forward,
    prints on the bed), lowest point at zp SP_Z. Lofted between vertical
    ellipses from the end back to where the axis is at zp SP_Z0."""
    a = math.radians(SP_ANG)
    rz = r / math.sin(a)                                  # vertical section: ellipse
    zc_end = SP_Z + SP_R / math.sin(a)                    # axis height at the end plane
    u_end = FACE_E + extra
    L = (SP_Z0 - zc_end) * math.tan(a)                    # back to the start height
    rings = []
    for f in (0.0, 0.5, 1.0):
        u = u_end - (L + extra) * f
        zc = zc_end + (u_end - extra - u) / math.tan(a)
        rings.append([P(r * math.cos(math.tau * k / n), u, zc + rz * math.sin(math.tau * k / n))
                      for k in range(n)])
    return loft(name, rings)


def box(name, x0, x1, u0, u1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        x = x0 if v.co.x < 0 else x1
        u = u0 if v.co.y < 0 else u1
        z = z0 if v.co.z < 0 else z1
        v.co = P(x, u, z)
    return obj(name, bm)


def boolean(target, cutter, op):
    m = target.modifiers.new("b", "BOOLEAN")
    m.operation, m.solver, m.object = op, "EXACT", cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter)


def build():
    # plug + collar + neck in one lathe, back (flat) to the housing
    c = COL_R - GROOVE_R                                  # 45 deg collar height
    body = lathe("Spigot_v3", [(0, BACK_U), (4.75, BACK_U), (BEAD_R, LIP_U1 - BEAD_L),
                               (BEAD_R, LIP_U1), (GROOVE_R, LIP_U1), (GROOVE_R, -c),
                               (COL_R, 0.0), (COL_R, 0.15), (BODY_R, 0.15 + COL_R - BODY_R),
                               (BODY_R, FLARE_U), (FLARE_R, FLARE_U + (FLARE_R - BODY_R)),
                               (FLARE_R, FACE_E - 0.5), (0, FACE_E - 0.5)])
    boolean(body, housing(), "UNION")
    boolean(body, button(), "UNION")
    boolean(body, outlet(), "UNION")
    boolean(body, lathe("_core", [(0, BACK_U - 1), (CORE_R, BACK_U - 1), (CORE_R, 0.0),
                                  (0, CORE_R)]), "DIFFERENCE")
    g = FACE_E + 0.15                                     # groove floor (face sits 0.35-0.9 above it)
    boolean(body, lathe("_btn", [(BTN_R, g), (BTN_R + BTN_W, g),
                                 (BTN_R + BTN_W, D_U1 + 1), (BTN_R, D_U1 + 1)]), "DIFFERENCE")
    # outlet bore along its axis, open at the tip
    boolean(body, outlet(SP_BORE, "_spbore", 48, extra=0.5), "DIFFERENCE")
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=4)   # boolean drop-outs
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=True)
    bm.to_mesh(body.data)
    bm.free()
    return body, dict(nonmanifold=nm, volume_mm3=round(vol, 1),
                      bottom_z=round(min((body.matrix_world @ v.co).z for v in body.data.vertices), 3))


if __name__ == "__main__":
    for o in [o for o in bpy.data.objects if o.name.startswith("Spigot_v3")]:
        bpy.data.objects.remove(o)                       # old copy shown in Cup_v3.blend
    body, rep = build()
    print("SPIGOT", rep)
    if rep["nonmanifold"]:
        sys.exit(1)
    sc = bpy.context.scene
    cup = bpy.data.objects.get("Cup_v3")
    # renders (assembly + part)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.show_cavity, sh.show_object_outline = "STUDIO", True, True
    sc.render.resolution_x = sc.render.resolution_y = 1000
    camd = bpy.data.cameras.new("_cam"); camd.type = "ORTHO"
    cam = bpy.data.objects.new("_cam", camd); sc.collection.objects.link(cam); sc.camera = cam
    ren = os.path.join(OUT, "Renders")
    tgt = P(0, 2, -2)
    for name, d, s, show_cup in (("asm_front", (0, -1, 0), 50, True), ("asm_q", (0.9, -1, 0.35), 50, True),
                                 ("asm_side", (1, 0, 0), 50, True), ("part_q", (0.8, -1, 0.5), 26, False),
                                 ("part_back", (0.7, 1, -0.4), 26, False), ("part_side", (1, 0, 0), 26, False)):
        if cup:
            cup.hide_render = not show_cup
        camd.ortho_scale = s
        dv = Vector(d).normalized()
        cam.location = tgt + dv * 300
        cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(ren, f"Spigot_v3_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    if cup:
        bpy.data.objects.remove(cup)
    # print orientation: flat back on the bed, face up
    pr = body.copy(); pr.data = body.data.copy(); sc.collection.objects.link(pr)
    for v in pr.data.vertices:
        w = v.co
        x, u, zp = w.x, -w.y - R0, w.z - Z0
        v.co = (x, zp, u - BACK_U)            # rotation (not a mirror: keeps normals out)
    for o in sc.objects:
        o.select_set(o == pr)
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "Spigot_v3.stl"), export_selected_objects=True)
    bpy.data.objects.remove(pr)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Spigot_v3.blend"))
    print("DONE")
