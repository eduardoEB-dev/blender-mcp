# stageA.py — cut UV sphere at Z=3mm, validate, save blend + JSON report
import bpy, bmesh, math, json, sys, os
from mathutils import Vector

CUT_Z = 3.0
TOL = 0.01
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND = os.path.join(OUT_DIR, "stageA.blend")
REPORT = os.path.join(OUT_DIR, "stageA_report.json")

def log(msg):
    print(msg)

def components(mesh):
    """Count connected components via vertex link graph."""
    seen = set()
    comps = 0
    for v in mesh.vertices:
        if v.index in seen:
            continue
        comps += 1
        stack = [v.index]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            for e in mesh.vertices[i].edge_links:
                j = mesh.edges[e].vertices
                a, b = j[0], j[1]
                other = b if a == i else a
                if other not in seen:
                    stack.append(other)
    return comps

def measure(ob, label):
    me = ob.data
    me.calc_loop_triangles()  # ensure triangles computed for volume
    nverts = len(me.vertices)
    nedges = len(me.edges)
    nfaces = len(me.polygons)
    # boundary edges: edges with exactly 1 linked face
    boundary = sum(1 for e in me.edges if len(e.link_faces) == 1)
    nonmanifold = sum(1 for e in me.edges if len(e.link_faces) != 2)
    all_two = all(len(e.link_faces) == 2 for e in me.edges)
    ncomp = components(me)
    zmin = min(v.co.z for v in me.vertices)
    zmax = max(v.co.z for v in me.vertices)
    # signed volume via divergence theorem on polygons
    signed = 0.0
    for p in me.polygons:
        n = p.calculate_normal()
        v0 = me.vertices[p.vertices[0]].co
        for i in range(1, len(p.vertices) - 1):
            v1 = me.vertices[p.vertices[i]].co
            v2 = me.vertices[p.vertices[i + 1]].co
            signed += n.dot((v0 + v1 + v2)) / 6.0
    volume = abs(signed)
    return {
        "name": label,
        "vertex_count": nverts,
        "edge_count": nedges,
        "face_count": nfaces,
        "boundary_edges": boundary,
        "non_manifold_edges": nonmanifold,
        "all_edges_two_faces": all_two,
        "connected_components": ncomp,
        "signed_volume_mm3": signed,
        "abs_volume_mm3": volume,
        "signed_volume_positive": signed > 0,
        "z_min": zmin,
        "z_max": zmax,
    }

# ---- clean scene ----
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    bpy.data.meshes.remove(me)

# ---- create UV sphere: radius 20, segments 48, rings 24 ----
bpy.ops.mesh.primitive_uv_sphere_add(radius=20.0, segments=48, ring_count=24, location=(0, 0, 0))
sphere = bpy.context.active_object
sphere.name = "SphereSource"
me_s = sphere.data
orig_signed = 0.0
for p in me_s.polygons:
    n = p.calculate_normal()
    v0 = me_s.vertices[p.vertices[0]].co
    for i in range(1, len(p.vertices) - 1):
        v1 = me_s.vertices[p.vertices[i]].co
        v2 = me_s.vertices[p.vertices[i + 1]].co
        orig_signed += n.dot((v0 + v1 + v2)) / 6.0
orig_volume = abs(orig_signed)

# ---- bmesh cut ----
bm = bmesh.new()
bm.from_mesh(me_s)

# cut by plane Z = CUT_Z, keep both sides
res = bmesh.ops.bisect_plane(
    bm,
    geom=bm.verts[:], bm.edges[:], bm.faces[:],
    plane_co=(0, 0, CUT_Z),
    plane_no=(0, 0, 1),
    clear_inner=True,
    clear_outer=False,
)
# after bisect with clear_inner=True: upper part (z >= 3) remains
# fill new holes on the lower boundary
edges_to_fill = [e for e in bm.edges if e.is_boundary]
if edges_to_fill:
    bmesh.ops.holes_fill(bm, edges=edges_to_fill)
# recalc normals outward
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

# collect upper vertices (z >= CUT_Z - tiny eps)
UPPER_EPS = 1e-6
upper_verts = [v for v in bm.verts if v.co.z >= CUT_Z - UPPER_EPS]
upper_me = bpy.data.meshes.new("Cut_Upper")
bmesh.new()
bm_u = bmesh.new()
bm_u.from_mesh(me_s)  # not used, placeholder
bm_u.free()
# write upper mesh: use a fresh bmesh from the cut result
bm2 = bmesh.new()
bm2.from_mesh(me_s)
bmesh.ops.bisect_plane(
    bm2,
    geom=bm2.verts[:], bm2.edges[:], bm2.faces[:],
    plane_co=(0, 0, CUT_Z),
    plane_no=(0, 0, 1),
    clear_inner=True,
    clear_outer=True,
)
# both sides cut out — now we need to separate.
# Simpler: do two independent cuts from the original mesh.

# ---- Rebuild cleanly: two independent bmesh cuts ----
bm_u = bmesh.new()
bm_u.from_mesh(me_s)
bmesh.ops.bisect_plane(
    bm_u,
    geom=bm_u.verts[:], bm_u.edges[:], bm_u.faces[:],
    plane_co=(0, 0, CUT_Z),
    plane_no=(0, 0, 1),
    clear_inner=False,   # clear below plane
    clear_outer=True,    # keep above
)
bmesh.ops.holes_fill(bm_u, edges=[e for e in bm_u.edges if e.is_boundary])
bmesh.ops.recalc_face_normals(bm_u, faces=bm_u.faces[:])

bm_l = bmesh.new()
bm_l.from_mesh(me_s)
bmesh.ops.bisect_plane(
    bm_l,
    geom=bm_l.verts[:], bm_l.edges[:], bm_l.faces[:],
    plane_co=(0, 0, CUT_Z),
    plane_no=(0, 0, 1),
    clear_inner=True,    # keep below
    clear_outer=False,
)
bmesh.ops.holes_fill(bm_l, edges=[e for e in bm_l.edges if e.is_boundary])
bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces[:])

def bm_to_mesh(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

upper = bm_to_mesh(bm_u, "Cut_Upper")
lower = bm_to_mesh(bm_l, "Cut_Lower")

# remove source sphere
bpy.data.objects.remove(sphere, do_unlink=True)

# ---- validation ----
m_upper = measure(upper, "Cut_Upper")
m_lower = measure(lower, "Cut_Lower")

checks = {
    "exactly_two_mesh_objects": (len([o for o in bpy.data.objects if o.type == "MESH"]) == 2),
    "all_edges_two_faces_upper": m_upper["all_edges_two_faces"],
    "all_edges_two_faces_lower": m_lower["all_edges_two_faces"],
    "one_component_upper": m_upper["connected_components"] == 1,
    "one_component_lower": m_lower["connected_components"] == 1,
    "positive_volume_upper": m_upper["signed_volume_positive"],
    "positive_volume_lower": m_lower["signed_volume_positive"],
    "upper_zmin_near_cut": abs(m_upper["z_min"] - CUT_Z) < TOL,
    "lower_zmax_near_cut": abs(m_lower["z_max"] - CUT_Z) < TOL,
}
combined = m_upper["signed_volume_mm3"] + m_lower["signed_volume_mm3"]
vol_diff_pct = abs(combined - orig_signed) / abs(orig_signed) * 100.0
checks["volume_sum_within_1pct"] = vol_diff_pct < 1.0

# unfilled cut-plane boundary edges
def unfilled_boundary_edges(ob):
    me = ob.data
    return sum(
        1 for e in me.edges
        if len(e.link_faces) == 1
        and abs((me.vertices[e.vertices[0]].co.z + me.vertices[e.vertices[1]].co.z) / 2 - CUT_Z) < 1e-4
    )

m_upper["unfilled_cut_plane_edges"] = unfilled_boundary_edges(upper)
m_lower["unfilled_cut_plane_edges"] = unfilled_boundary_edges(lower)

overall_pass = all(checks.values())

report = {
    "stage": "A",
    "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
    "parameters": {"sphere_radius_mm": 20.0, "segments": 48, "rings": 24, "cut_z_mm": CUT_Z},
    "original_sphere": {"signed_volume_mm3": orig_signed, "abs_volume_mm3": orig_volume,
                          "vertices": len(me_s.vertices), "edges": len(me_s.edges), "faces": len(me_s.polygons)},
    "Cut_Upper": m_upper,
    "Cut_Lower": m_lower,
    "checks": checks,
    "combined_signed_volume_mm3": combined,
    "volume_diff_pct": vol_diff_pct,
    "overall_pass": overall_pass,
}
with open(REPORT, "w") as f:
    json.dump(report, f, indent=2)

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
log(json.dumps(report, indent=2))
sys.exit(0 if overall_pass else 1)
