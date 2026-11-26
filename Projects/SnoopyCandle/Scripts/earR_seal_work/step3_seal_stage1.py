# Seal stage 1 — WIP_Head_EarR:
#   Delete faces in slot interior z range (floor strip + wall faces above 256.5),
#   PRESERVING back-corner exterior faces (h ~560.4, y 21.5-24, z 260.5-263.8).
#   Report boundary loops left for stage 2 (fill/bridge).
import bpy, bmesh, math, sys, time

def v(o):
    c = o.matrix_world @ o.bound_box[0]
    return c.co

def dist(c, p):
    return math.sqrt((c.x-p[0])**2+(c.y-p[1])**2+(c.z-p[2])**2)

# --- geometry constants (from _preJunction analysis; head is identity-matrix object) ---
H_MIN, H_MAX = 558.0, 564.0
Y_BC_MIN, Y_BC_MAX = 21.5, 25.0   # back-corner exterior band (preserve)
Z_TOP = 264.98                     # brim underside
Z_DEL_MIN = 256.5                  # seal floor

obj = bpy.data.objects['WIP_Head_EarR']
assert obj.parent is None
me = obj.data
n_v0, n_f0 = len(me.vertices), len(me.polygons)

bm = bmesh.new(); bm.from_mesh(me)
bm.faces.ensure_lookup_table()

def is_back_corner(f):
    c = f.calc_center_median()
    h = math.hypot(c.x, c.y)
    return (H_MIN <= h <= H_MAX and Y_BC_MIN <= c.y <= Y_BC_MAX and Z_DEL_MIN <= c.z <= Z_TOP+0.5)

def is_slot_interior(f):
    c = f.calc_center_median()
    h = math.hypot(c.x, c.y)
    return (Z_DEL_MIN <= c.z <= Z_TOP and -17.0 <= c.y <= 19.0 and h < 560.4)

back = [f for f in bm.faces if is_back_corner(f)]
slot = [f for f in bm.faces if is_slot_interior(f)]
overlap = set(back) & set(slot)
print(f"back-corner faces: {len(back)}, slot-interior faces: {len(slot)}, overlap: {len(overlap)}")

if overlap:
    # report a few overlap faces for inspection instead of blindly deleting
    for f in list(overlap)[:6]:
        c = f.calc_center_median()
        print(f"  OVERLAP face id={f.index} c=({c.x:.2f},{c.y:.2f},{c.z:.2f}) h={math.hypot(c.x,c.y):.2f} area={f.calc_area():.2f}")
    bm.free(); sys.exit(0)

# Delete slot-interior faces (back-corner set is disjoint by assertion)
bmesh.ops.delete(bm, geom=slot, context='FACES')
bm.normal_update()

# Boundary loops: edges with exactly one face
bound_edges = [e for e in bm.edges if len(e.link_faces) == 1]
print(f"after delete: faces {len(bm.faces)}, boundary edges {len(bound_edges)}")

# Walk loops
adj = {}
for e in bound_edges:
    for vrt in e.verts:
        adj.setdefault(vrt.index, []).append(e.index)
used = set(); loops = []
for e0 in bound_edges:
    if e0.index in used: continue
    loop = [e0.index]; used.add(e0.index)
    # extend both directions
    for direction in (1, -1):
        cur = loop[0] if direction == 1 else loop[0]
        cur_v = loop[0]
        while True:
            e_cur = next(e for e in bound_edges if e.index == cur)
            # find next edge sharing a vert with e_cur (not the start edge unless closing)
            nxt = None
            for vv in e_cur.verts:
                for e_cand in adj.get(vv.index, []):
                    if e_cand == cur: continue
                    if e_cand == loop[0] and len(loop) > 2:
                        nxt = e_cand; break
                    if e_cand in used and e_cand not in (cur, loop[0]):
                        continue
                    if e_cand not in used:
                        nxt = e_cand; break
                    if e_cand == loop[0] and len(loop) > 2:
                        nxt = e_cand; break
                if nxt: break
            if nxt is None:
                break
            if nxt == loop[0]:
                break
            loop.append(nxt); used.add(nxt)
    loops.append(loop)
print(f"boundary loops: {len(loops)}")
for i, lp in enumerate(loops):
    if len(lp) > 8:
        print(f"  loop {i}: {len(lp)} edges  (truncated preview)")
        continue
    vlist = []
    for ei in lp:
        e = next(e for e in bound_edges if e.index == ei)
        vlist.append((round(e.verts[0].co.x,1), round(e.verts[0].co.y,1), round(e.verts[0].co.z,1)))
    print(f"  loop {i}: {len(lp)} edges, verts: {vlist}")

# Commit to mesh (stage 2 will run on committed mesh, like _preJunction flow)
bm.to_mesh(me); bm.free()
me.update()
print(f"STAGE1_COMMITTED: {len(me.vertices)} v / {len(me.polygons)} f  (was {n_v0} v / {n_f0} f)")
