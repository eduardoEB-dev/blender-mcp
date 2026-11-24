"""
Approach B: bmesh spatial region selection to separate ear.
Uses the ear region as defined by x > threshold at each z level.

The ear boundary in the source is an interior crease - the mesh has
open/non-manifold edges there. We use a spatial threshold to split:
- Ear region: vertices/edges/faces in the x > 0.18 AND z > 0.65 area
- Head region: everything else

Strategy:
1. Select all vertices in the ear region (x > 0.18, z > 0.65)
2. Use bmesh to separate by selection (bpy.ops.mesh.separate)
3. Repair open edges on the newly created boundary on both pieces
4. Validate manifoldness and report

This avoids the Boolean solver entirely - we're just splitting the mesh
by vertex selection and welding/rebuilding the boundary.
"""
import bpy, bmesh, json, math, sys, os, time
from mathutils import Vector

t0 = time.time()
scratch = os.path.dirname(os.path.abspath(sys.argv[-1]))
out_dir = os.path.join(scratch, "..", "out")
os.makedirs(out_dir, exist_ok=True)

STL = os.path.join(scratch, "..", "inputs", "TeddyFull_orig.stl")
out_ear = os.path.join(out_dir, "earL_separated.stl")
out_head = os.path.join(out_dir, "headL_separated.stl")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=STL)

# comp0 = head+body (largest)
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
comp0 = max(mesh_objs, key=lambda o: len(o.data.vertices))
me = comp0.data
n_verts = len(me.vertices)
n_faces = len(me.polygons)
print(f"comp0: {n_verts} verts, {n_faces} faces")

# --- Define ear region: vertices with x > 0.18 AND z > 0.65 ---
# The ear's inner boundary is at x ~ 0.18 (head surface).
# Vertices at x > 0.18 in z > 0.65 are part of the ear.
# But the head surface at the ear's base is ALSO at x > 0.18.
# We need to be smarter: use the crease position.
#
# From profile_ear2.json: at each z level, the ear's inner x is:
#   z 0.76-0.85: x_inn ~ 0.184-0.190
#   z 0.86-0.93: x_inn ~ 0.291-0.302
#
# So the ear region is x > x_inn(z) where x_inn varies with z.
#
# Simpler approach: use a threshold based on the head's surface x at each z.
# The head surface at the ear's base is at x ~ 0.18 (head_outer_x from profile).
# Any vertex with x > 0.18 + margin is "ear".
#
# But at z 0.86-0.93, the head surface is at x ~ 0.18 (head_outer_x=0.180 at z=0.91)
# and the ear extends from x~0.29 to x~0.36.
#
# So: ear vertex = (z > 0.70) AND (x > 0.18)
# head vertex = everything else
#
# This will cut through the mesh at the crease. The cut will create
# open edges on both pieces. We then weld the boundary.

EAR_X_THRESH = 0.18
EAR_Z_THRESH = 0.65

# --- Mark ear vertices ---
ear_vtx = set()
for v in me.vertices:
    if v.co.x > EAR_X_THRESH and v.co.z > EAR_Z_THRESH:
        ear_vtx.add(v.index)

print(f"Ear vertices: {len(ear_vtx)} / {n_verts}")

# --- Separate by selection ---
bpy.ops.object.select_all(action='DESELECT')
comp0.select_set(True)
bpy.context.view_layer.objects.active = comp0
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.context.view_layer.update()

# Select ear vertices
for v in me.vertices:
    v.select = (v.index in ear_vtx)

bpy.ops.mesh.separate(type='SELECTED')
bpy.ops.object.mode_set(mode='OBJECT')

# Now we have two objects: the ear and the head
all_objs = [o for o in bpy.data.objects if o.type == "MESH"]
# The separated ear will have fewer vertices
ear_obj = min(all_objs, key=lambda o: len(o.data.vertices))
head_obj = max(all_objs, key=lambda o: len(o.data.vertices))

print(f"Ear: {len(ear_obj.data.vertices)} verts, {len(ear_obj.data.polygons)} faces")
print(f"Head: {len(head_obj.data.vertices)} verts, {len(head_obj.data.polygons)} faces")

# --- Analyze open edges on both pieces ---
def count_open_edges(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 0)
    nm_edges = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    bm.free()
    return open_edges, nm_edges

ear_open, ear_nm = count_open_edges(ear_obj.data)
head_open, head_nm = count_open_edges(head_obj.data)
print(f"Ear: {ear_open} open, {ear_nm} NM edges")
print(f"Head: {head_open} open, {head_nm} NM edges")

# --- Report ---
report = {
    "approach": "bmesh spatial region selection",
    "ear_x_thresh": EAR_X_THRESH,
    "ear_z_thresh": EAR_Z_THRESH,
    "ear_verts": len(ear_obj.data.vertices),
    "head_verts": len(head_obj.data.vertices),
    "ear_open_edges": ear_open,
    "ear_nm_edges": ear_nm,
    "head_open_edges": head_open,
    "head_nm_edges": head_nm,
    "elapsed_ms": round((time.time()-t0)*1000, 1),
    "notes": "Separation by vertex selection. Open edges at cut boundary expected - need welding to make manifold. No Boolean used."
}
with open(os.path.join(scratch, "build_earL.json"), "w") as f:
    json.dump(report, f, indent=2)

print("DONE")
