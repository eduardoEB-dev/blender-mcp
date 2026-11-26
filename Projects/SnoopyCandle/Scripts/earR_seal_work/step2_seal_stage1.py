"""Full-slot seal on WIP_Head_EarR.

Strategy (from handoff):
  A) Fill the floor strip: ear-side faces (h<=562, z 256.5..264.98, y -17..18)
     are replaced by new sealing faces that connect the ear rim (h~560.4) to
     the kept back-corner exterior faces (h~560.4, y 21.5..24).
  B) Seal both slot walls (y~ -17 / y~ +18) from z=256.5 up to slot rim h~560.4.

Preserve:
  - back-corner exterior faces (h~560.4, y 21.5..24, z 260.5..263.8)
  - the entire brim + everything above the slot (z>264.98)
  - everything below the slot floor (z<256.5)
"""
import bpy, bmesh, math, time
from mathutils import Vector

T0 = time.time()
obj = bpy.data.objects['WIP_Head_EarR']
me  = obj.data
orig_v = len(me.vertices); orig_f = len(me.polygons)
print(f'start: verts={orig_v} faces={orig_f}')

bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()

def hlen(p): return (p[0]**2 + p[1]**2)**0.5

# ---------------------------------------------------------------- regions
# Slot interior region (what we must seal / replace)
Z_LO, Z_HI   = 256.5, 264.98      # z band of the slot
H_RIM        = 560.4              # slot rim radius
Y_LO, Y_HI   = -17.0,  18.0       # slot wall band (interior)
Y_BACK       = 21.5               # start of back-corner exterior (preserved)

# Back-corner exterior faces to preserve: h in [558, 564], y in [Y_BACK, 25], z in [260, 265]
def is_back_corner(f):
    c = f.calc_center_median()
    h = hlen(c)
    if not (558.0 <= h <= 564.0): return False
    if not (Y_BACK <= c[1] <= 25.0): return False
    if not (259.0 <= c[2] <= 265.0): return False
    return True

# Faces inside the slot interior band (candidates to delete / re-stitch)
# Ear-side faces: h < H_RIM and z in band and y in wall band (excluding back corner)
def is_slot_interior(f):
    c = f.calc_center_median()
    h = hlen(c)
    if not (Z_LO <= c[2] <= Z_HI): return False
    if not (Y_LO <= c[1] <= Y_HI + 1.0): return False
    if is_back_corner(f): return False
    if h >= H_RIM - 0.5:   # outside slot rim -> keep (brim, top)
        return False
    # Only the low-h faces (inside the plug / slot walls)
    if h < H_RIM:
        return True
    return False

# Count candidates
slot_faces = [f for f in bm.faces if is_slot_interior(f)]
back_faces = [f for f in bm.faces if is_back_corner(f)]
print(f'candidates: slot_interior={len(slot_faces)}  back_corner(preserve)={len(back_faces)}')

# Safety: ensure the two sets don't overlap
overlap = set(f.index for f in slot_faces) & set(f.index for f in back_faces)
if overlap:
    print(f'WARNING: {len(overlap)} faces in both sets - backing out to avoid destruction')
    bm.free(); raise SystemExit(1)

# ---------------------------------------------------------------- delete + fill
# Delete slot-interior faces. This will leave boundary edges around the hole.
# We then fill the hole with a new surface that:
#   - is bounded by the rim (h~560.4, y in [-17,18]) at the front/top of the slot
#   - is bounded by the back-corner exterior rim at the back
# The simplest robust fill: bridge the rim loop with a vertical wall + horizontal cap.
# But the slot is an irregular cavity. Instead, we do a multi-step:
#   1) delete slot faces
#   2) find the boundary edges of the resulting hole(s)
#   3) bridge boundary edges to the back-corner rim loop
#   4) fill any remaining open edges with a planar or fan cap

def boundary_edges_of(bm):
    out = []
    for e in bm.edges:
        if len(e.link_faces) == 1:
            out.append(e)
    return out

# Step 1: delete
bmesh.ops.delete(bm, geom=slot_faces, context='FACES_ONLY')
print(f'after delete: faces={len(bm.faces)}  (delta -{orig_f - len(bm.faces)})')

# Step 2: boundary loops of the new hole
# We expect: (a) the slot rim loop at h~560.4 around the opening, and
#            (b) the back-corner rim (where we preserved faces) - but since we
#            did NOT delete back-corner faces, the hole should be a single loop
#            that goes around the preserved back-corner region.
loops_raw = boundary_edges_of(bm)
print(f'boundary edges after delete: {len(loops_raw)}')

# Collect all boundary verts and sort into loops by connectivity
verts_b = sorted({v.index for e in loops_raw for v in e.verts})
print(f'boundary verts: {len(verts_b)}')

# Group into loops using edge adjacency on the boundary set
from collections import defaultdict
adj = defaultdict(set)
for e in loops_raw:
    a, b = e.verts[0].index, e.verts[1].index
    adj[a].add(b); adj[b].add(a)

# find connected components among boundary verts (each should be a closed loop)
seen = set(); loops = []
for s in verts_b:
    if s in seen: continue
    stack = [s]; comp = set()
    while stack:
        v = stack.pop()
        if v in comp: continue
        comp.add(v)
        for nb in adj[v]:
            if nb not in comp: stack.append(nb)
    seen |= comp
    loops.append(comp)
print(f'boundary loops: {len(loops)} sizes: {[len(L) for L in loops]}')

# The hole should have 1-2 loops. For now, report and stop - the actual
# sealing fill will be done in the next script after we inspect the topology.
print(f'elapsed {time.time()-T0:.1f}s')
print('stage1 (delete + boundary analysis) done. NOT yet filling.')

# Do NOT write back yet - keep the mesh in memory for next stage.
# But bpy can't hold bmesh across scripts, so we commit to mesh here and
# the next script will do the fill on the committed mesh.
bm.to_mesh(me); bm.free()
bpy.context.view_layer.update()
print(f'committed: verts={len(me.vertices)} faces={len(me.polygons)}')
print('STAGE1_COMPLETE')
