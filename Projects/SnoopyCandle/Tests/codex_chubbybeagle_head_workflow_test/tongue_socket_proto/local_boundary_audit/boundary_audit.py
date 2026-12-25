"""
local_boundary_audit — READ-ONLY diagnostic (Blender 5.x, one headless call)

Pipeline:
  1. Open ChubbyBeagleTongueSocket_proto.blend (already verified in session)
  2. Extract S0_Core_original face/edge connectivity → local npz cache
  3. Load stage1 zone (53,055 face indices)
  4. Build face adjacency via shared edges
  5. Find connected components within zone
  6. For each component: boundary edges, bbox, proximity to tongue
  7. Simulate deletion (edge-count only): new boundary, cross-component edges
  8. Write boundary_audit.json
"""
import bpy, json, sys, os, time
import numpy as np

t0 = time.time()
report = {}

# ── 1. Verify correct blend ──────────────────────────────────────────
blend_path = bpy.data.filepath
report["blend_path"] = blend_path
if "ChubbyBeagleTongueSocket_proto" not in blend_path:
    report["fatal"] = f"Wrong blend open: {blend_path}"
    print(json.dumps(report, indent=2)); sys.exit(1)

# ── 2. Locate S0_Core_original ───────────────────────────────────────
obj = bpy.data.objects.get("S0_Core_original")
if obj is None:
    for o in bpy.data.objects:
        if o.name.lower().replace(" ","_").replace(".","_") == "s0_core_original":
            obj = o; break
if obj is None:
    report["fatal"] = "S0_Core_original not found"
    report["objects"] = [o.name for o in bpy.data.objects]
    print(json.dumps(report, indent=2)); sys.exit(1)

mesh = obj.data
n_f = len(mesh.polygons)
n_v = len(mesh.vertices)
n_e = len(mesh.edges)
report.update(s0_name=obj.name, s0_faces=n_f, s0_verts=n_v, s0_edges=n_e)

# ── 3. Extract face-vertex arrays ────────────────────────────────────
# mesh.loops[loop_index].vertex_index
loop_vi = np.array([mesh.loops[i].vertex_index for i in range(len(mesh.loops))], dtype=np.int32)
poly_ls = np.array([p.loop_start for p in mesh.polygons], dtype=np.int32)
poly_lt = np.array([p.loop_total  for p in mesh.polygons], dtype=np.int32)

# Per-face vertex list (sorted for canonical edge key)
face_verts = []
for ps, pt in zip(poly_ls, poly_lt):
    vs = sorted(loop_vi[ps:ps+pt].tolist())
    face_verts.append(vs)

# ── 4. Build edge → face map (canonical key) ─────────────────────────
# For each face, edges are (v[i], v[i+1]) in original loop order
edge_to_faces = {}   # (vmin, vmax) → list of face indices
for fi in range(n_f):
    ps, pt = poly_ls[fi], poly_lt[fi]
    vi = loop_vi[ps:ps+pt].tolist()
    for i in range(pt):
        a, b = vi[i], vi[(i+1) % pt]
        key = (min(a,b), max(a,b))
        edge_to_faces.setdefault(key, []).append(fi)

# Count edge types
boundary_edges = []    # edges with 1 face
non_manifold   = []    # edges with >2 faces
for key, faces in edge_to_faces.items():
    if len(faces) == 1:
        boundary_edges.append(key)
    elif len(faces) > 2:
        non_manifold.append(key)

report.update(
    original_boundary_edges=len(boundary_edges),
    original_non_manifold_edges=len(non_manifold),
)

# ── 5. Load stage1 zone ──────────────────────────────────────────────
npz_path = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stage1_faces.npz"))
d = np.load(npz_path, allow_pickle=True)
zone_mask = d["zone"].astype(bool)
zone_faces = d["poly"].astype(np.int32)[zone_mask].tolist()
report["npz_path"] = npz_path
report["zone_face_count"] = len(zone_faces)

# ── 6. Zone adjacency via shared edges ───────────────────────────────
# Two zone faces are adjacent if they share ≥1 edge
zone_set = set(zone_faces)
adj = {fi: set() for fi in zone_faces}
for key, faces in edge_to_faces.items():
    # faces sharing this edge
    zf = [f for f in faces if f in zone_set]
    for i in range(len(zf)):
        for j in range(i+1, len(zf)):
            adj[zf[i]].add(zf[j])
            adj[zf[j]].add(zf[i])

# ── 7. Connected components ──────────────────────────────────────────
visited = set()
components = []
for start in zone_faces:
    if start in visited: continue
    comp = set()
    stack = [start]
    while stack:
        f = stack.pop()
        if f in comp: continue
        comp.add(f); visited.add(f)
        for nb in adj.get(f, ()):
            if nb not in comp: stack.append(nb)
    components.append(comp)

report["zone_components"] = len(components)
report["zone_component_sizes"] = sorted([len(c) for c in components], reverse=True)

# ── 8. Per-component analysis ────────────────────────────────────────
# Vertex coords
vert_co = np.array([mesh.vertices[v].co[:] for v in range(n_v)], dtype=np.float64)

# Tongue position (from stage0: tongue object location)
tongue = bpy.data.objects.get("S0_Tongue") or bpy.data.objects.get("Tongue")
tongue_loc = np.array(tongue.location[:]) if tongue else None
if tongue is None:
    # try any object with "tongue" in name
    for o in bpy.data.objects:
        if "tongue" in o.name.lower():
            tongue = o; tongue_loc = np.array(o.location[:]); break
report["tongue_object"] = tongue.name if tongue else None
if tongue_loc is not None:
    report["tongue_location"] = tongue_loc.tolist()

comp_details = []
for ci, comp in enumerate(components):
    # boundary edges of comp: edges where one face in comp, other not
    bnd = 0
    for f in comp:
        ps, pt = poly_ls[f], poly_lt[f]
        vi = loop_vi[ps:ps+pt].tolist()
        for i in range(pt):
            a, b = vi[i], vi[(i+1)%pt]
            key = (min(a,b), max(a,b))
            faces = edge_to_faces.get(key, [])
            others = [x for x in faces if x != f]
            if not any(x in comp for x in others):
                bnd += 1
    # verts in comp
    cverts = set()
    for f in comp:
        for v in face_verts[f]: cverts.add(v)
    cverts = sorted(cverts)
    if cverts:
        vc = vert_co[cverts]
        bb_min = vc.min(axis=0).tolist(); bb_max = vc.max(axis=0).tolist()
        centroid = vc.mean(axis=0)
    else:
        bb_min = bb_max = [0,0,0]; centroid = np.zeros(3)
    td = float(np.linalg.norm(centroid - tongue_loc)) if tongue_loc is not None else None
    comp_details.append({
        "id": ci,
        "faces": len(comp),
        "boundary_edges": bnd,
        "bb_min": [round(x,3) for x in bb_min],
        "bb_max": [round(x,3) for x in bb_max],
        "bb_size": [round(x,3) for x in (bb_max[i]-bb_min[i] for i in range(3))],
        "tongue_dist": round(td,3) if td is not None else None,
    })
report["component_details"] = comp_details

# ── 9. Deletion simulation: edge counts ──────────────────────────────
# For largest comp: internal edges (both faces in comp) become exposed
# after deletion → new boundary = original boundary edges of comp
# (edges with exactly one face in comp)
largest = max(components, key=len)
largest_id = components.index(largest)
ld = comp_details[largest_id]
report["largest_comp"] = {
    "id": largest_id,
    "faces_deleted": ld["faces"],
    "new_boundary_edges": ld["boundary_edges"],
    "tongue_dist": ld["tongue_dist"],
    "bb_size": ld["bb_size"],
}

# Cross-component edges (internal to zone but between components)
cross = 0
other_set = set()
for c in components:
    if c is not largest: other_set |= set(c)
for f in largest:
    ps, pt = poly_ls[f], poly_lt[f]
    vi = loop_vi[ps:ps+pt].tolist()
    for i in range(pt):
        a,b = vi[i], vi[(i+1)%pt]
        key = (min(a,b), max(a,b))
        for x in edge_to_faces.get(key, []):
            if x != f and x in other_set: cross += 1
report["cross_component_edges"] = cross

# ── 10. Summary ──────────────────────────────────────────────────────
report["elapsed_s"] = round(time.time()-t0, 2)
report["verdict"] = "OK"

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "boundary_audit.json")
with open(out, "w") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
print(f"\n[done] {out}  {report['elapsed_s']}s")
