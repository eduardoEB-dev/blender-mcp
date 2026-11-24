"""Cup_v3 master build (headless Blender).

python Scripts/grip_field.py Work/grip_v3_params.json Work/grip_v3.npz   (system python first)
python Scripts/recess_field.py Work/recess.npz
blender -b --python Scripts/cup_v3_build.py -- <Redesign dir>
"""
import sys, os, json, math, time
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cup_v3_body as B
import cup_v3_features as F
import grip_build

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(HERE, "..")
REN = os.path.join(OUT, "Renders")
WORK = os.path.join(OUT, "Work")
R = B.OD / 2


def setup_scene():
    bpy.ops.wm.read_homefile(use_empty=True)
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("World")
    sc.world.color = (0.32, 0.34, 0.37)
    us = sc.unit_settings
    us.system, us.scale_length, us.length_unit = "METRIC", 0.001, "MILLIMETERS"
    return sc


def mesh_report(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=True)
    bm.free()
    return dict(verts=len(ob.data.vertices), faces=len(ob.data.polygons),
                nonmanifold_edges=nm, volume_mm3=round(vol, 1))


def toolbox(ob):
    """3D-Print Toolbox 'Check All'; returns its report rows."""
    from bl_ext.blender_org.print3d_toolbox import report
    tb = bpy.context.scene.print3d_toolbox
    tb.thickness_min = 1.0                       # scene units = mm
    tb.angle_overhang = math.radians(45.0)
    for o in bpy.context.scene.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.mesh.print3d_check_all()
    rows = []
    for it in report.get():
        row = dict(name=it.name, value=it.value)
        if it.indices is not None and it.select_mode == "FACE" and len(it.indices):
            zs = [ob.data.polygons[i].center.z for i in it.indices]
            row["on_bed"] = sum(1 for z in zs if z < 0.01)
            row["z_range"] = (round(min(zs), 2), round(max(zs), 2))
        if it.name.startswith("Overhang") and it.indices:
            row["regions"] = overhang_regions(ob, it.indices)
        rows.append(row)
    return rows


def overhang_regions(ob, idx):
    """Group flagged overhang faces by feature; max angle from vertical each."""
    out = {}
    for i in idx:
        f = ob.data.polygons[i]
        c, nz = f.center, f.normal.z
        ang = math.degrees(math.asin(min(1.0, -nz))) if nz < 0 else 0.0
        a = math.degrees(math.atan2(c.x, -c.y)) % 360
        if c.z < 0.01:
            k = "bed (z=0)"
        elif c.z > 100 and min(abs(a - 90), abs(a - 270)) < 20:
            k = "lug bosses + Ø5 pin holes"
        elif c.x**2 + (c.z - F.SOCKET_Z)**2 < 6.5**2 and math.hypot(c.x, c.y) < 43:
            k = "Ø10 socket + mouth"
        elif c.z < 45 and min(a, 360 - a) < 55:
            k = "spigot recess"
        elif 100 < c.z < 120 and math.hypot(c.x, c.y) < B.CAV_D / 2 + 0.1:
            k = "can detents"
        else:
            k = "other"
        n, mx = out.get(k, (0, 0.0))
        out[k] = (n + 1, round(max(mx, ang), 2))
    return out


def recess_wall(ob):
    """Min radial wall between cavity and outside across the recess (z >= floor)."""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    best = (1e9, None)
    for zi in range(int(B.FLOOR_Z * 2) + 1, 45 * 2):
        z = zi / 2
        for ai in range(-55, 56):
            t = math.radians(ai)
            d = Vector((math.sin(t), -math.cos(t), 0))
            hit = bvh.ray_cast(Vector((0, 0, z)), d)          # cavity wall
            if hit[0] is None or hit[3] > B.CAV_D / 2 + 0.5:
                continue
            out = bvh.ray_cast(hit[0] + d * 1e-3, d)
            if out[0] is not None and out[3] + 1e-3 < best[0]:
                best = (out[3] + 1e-3, (z, ai))
    return dict(min_wall=round(best[0], 3), at_z_deg=best[1])


def render_views(sc, ob, tag, views, scale=150):
    """views: name -> dir, or name -> (dir, target, ortho_scale)."""
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.show_cavity, sh.show_object_outline = "STUDIO", True, True
    sc.render.resolution_x = sc.render.resolution_y = 1200
    camd = bpy.data.cameras.new("_cam")
    camd.type, camd.ortho_scale = "ORTHO", scale
    cam = bpy.data.objects.new("_cam", camd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for name, d in views.items():
        d, tgt, camd.ortho_scale = (d if len(d) == 3 and not isinstance(d[0], (int, float))
                                    else (d, (0, 0, B.H / 2), scale))
        tgt = Vector(tgt)
        dv = Vector(d).normalized()
        cam.location = tgt + dv * 400
        cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(REN, f"{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def _weld_ok(m, a):
    """Moving m onto a keeps every surviving face un-flipped and non-degenerate."""
    from mathutils.geometry import normal, area_tri
    for f in m.link_faces:
        if a in f.verts:
            continue
        co = [a.co if v == m else v.co for v in f.verts]
        if area_tri(*co) < 1e-4 or normal(co).dot(f.normal) < 0.95:
            return False
    return True


def cleanup(ob):
    """Weld boolean slivers, drop zero-area faces, triangulate for STL."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.01)   # 10 um
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=12)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    # needle triangles (vertex M lying on the long edge AB): weld M onto the
    # nearer of A/B; M is already on the line so the shape doesn't change
    for _ in range(12):
        bad = [f for f in bm.faces if f.calc_area() < 1e-4]
        if not bad:
            break
        used, tmap = set(), {}
        for f in bad:
            ab = max(f.edges, key=lambda e: e.calc_length())
            m = next(v for v in f.verts if v not in ab.verts)
            ends = sorted(ab.verts, key=lambda v: (v.co - m.co).length)
            a = next((v for v in ends if v not in used and _weld_ok(m, v)), None)
            if a is None or m in used:
                continue
            used.update((m, a))
            tmap[m] = a
        if not tmap:
            break
        bmesh.ops.weld_verts(bm, targetmap=tmap)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def cut(target, obs, op):
    for o in obs:
        B.boolean(target, o, op)
        bpy.data.objects.remove(o)


if __name__ == "__main__":
    os.makedirs(REN, exist_ok=True)
    t0 = time.time()
    sc = setup_scene()
    body, pts, binfo = B.build_body()
    cut(body, [F.lug_solid(a) for a in F.LUG_ANGLES], "UNION")
    # grips (same arc angles, cut edge z 20.0..99.5), spigot recess
    npz = os.path.join(WORK, "grip_v3.npz")
    rnpz = os.path.join(WORK, "recess.npz")
    field = F.Field(rnpz)
    cut(body, [grip_build.build_cutter(npz, "_gripA"),
               grip_build.build_cutter(npz, "_gripB", mirror_x=True),
               grip_build.build_cutter(rnpz, "_recess")], "DIFFERENCE")
    # holes last so nothing refills them
    cut(body, [F.pin_hole(a) for a in F.LUG_ANGLES] + [F.socket(field)], "DIFFERENCE")
    cleanup(body)
    body.name = body.data.name = "Cup_v3"
    print("BUILD s", round(time.time() - t0, 1))
    if os.environ.get("CUP_PREVIEW"):           # look-only: front/side renders, nothing saved
        render_views(sc, body, "Cup_v3", {
            "front": (0, -1, 0), "side": (1, 0, 0),
            "close_recess": ((0.9, -1, 0.3), (0, -R, 20), 64),
            "q_side": ((-1, -0.35, 0.08), (-R * 0.5, -R * 0.8, 24), 62)})
        sys.exit(0)

    rep = mesh_report(body)
    rep.update(binfo)
    rep["recess_wall"] = recess_wall(body)
    tb = toolbox(body)
    dims = body.dimensions
    json.dump(dict(profile=pts, report=rep, toolbox=tb, features=F.info(field),
                   recess=json.load(open(os.path.join(WORK, "recess.json"))),
                   bbox=[round(v, 3) for v in dims],
                   grip=json.load(open(os.path.join(WORK, "grip_v3.json")))),
              open(os.path.join(WORK, "cup_v3_report.json"), "w"), indent=1)
    print("REPORT", rep)
    for row in tb:
        print("TB", row)

    ap = math.radians(99.0)                      # grip panel A centre
    radial = (math.sin(ap), -math.cos(ap), 0)
    render_views(sc, body, "Cup_v3", {
        "front": (0, -1, 0), "side": (1, 0, 0), "top": (0, 0.0001, 1),
        "q_above": (-1, -1, 0.6), "q_below": (1, -1, -0.6),
        "front_recess": ((0, -1, 0), (0, -R, 21), 84),
        "close_recess": ((0.9, -1, 0.3), (0, -R, 20), 80),
        "top_cavity": ((0, 0.0001, 1), (0, 0, B.H), 76),
        "cavity_angle": ((0.35, -0.35, 1), (0, 0, B.DET_Z), 76),
        "close_lug": ((1, -0.7, 0.35), (R, 0, F.LUG_Z), 34),
        "panel_straight": (radial, (R * radial[0], R * radial[1], 59.75), 92)})
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "Cup_v3.stl"),
                          export_selected_objects=True, global_scale=1.0,
                          apply_modifiers=True)
    # show the snap-on spigot installed (separate object, not in the STL)
    sp = os.path.join(HERE, "..", "Spigot_v3.blend")
    if os.path.exists(sp):
        with bpy.data.libraries.load(sp, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == "Spigot_v3"]
        col = bpy.data.collections.new("Spigot")
        sc.collection.children.link(col)
        for o in dst.objects:
            col.objects.link(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Cup_v3.blend"))
    print("DONE s", round(time.time() - t0, 1))
